"""Kafka consumer for 'lmnh' topic."""

from os import environ
import json
import logging
from collections import deque
from datetime import datetime, time, timedelta

import psycopg2
from confluent_kafka import Consumer
from dotenv import load_dotenv


def init_logger() -> logging.Logger:
    """Initialise logging configuration."""
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)
    return logger


def is_valid_site(site: int) -> bool:
    """Check if site is in valid range (0 to 5)."""
    try:
        site_int = int(site)
        return 0 <= site_int <= 5
    except (ValueError, TypeError):
        logging.debug(f"Site validation failed for value: {site}")
        return False


def has_required_keys(data: dict) -> bool:
    """Check if message has all required keys."""
    required_keys = {'at', 'site', 'val'}
    return required_keys.issubset(data.keys())


def is_valid_val(val: int) -> bool:
    """Check if val is in valid range (-1 to 4)."""
    try:
        val = int(val)
        return -1 <= val <= 4
    except (ValueError, TypeError):
        logging.debug(f"Val validation failed for value: {val}")
        return False


def is_valid_type(data: dict) -> bool:
    """Check if type is valid when val is -1."""
    if data['val'] == -1:
        if 'type' not in data:
            logging.debug("Type key missing when val is -1")
            return False
        if data['type'] not in (0, 1):
            logging.debug(f"Type validation failed for value: {data['type']}")
            return False
    return True


def is_within_opening_hours(timestamp_str: str) -> bool:
    """Check if timestamp is between 8:45am and 6:15pm."""
    timestamp = datetime.fromisoformat(timestamp_str)
    message_time = timestamp.time()
    return time(8, 45) <= message_time <= time(18, 15)


def is_not_duplicate(data: dict, seen_messages: deque) -> bool:
    """Check if message is a duplicate within 800 ms difference of each other."""
    message_key = (data['at'], data['site'], data['val'], data.get('type'))
    current_timestamp = datetime.fromisoformat(data['at'])
    cutoff_time = current_timestamp - timedelta(milliseconds=800)

    while seen_messages and seen_messages[0][0] < cutoff_time:
        seen_messages.popleft()

    for timestamp, cached_key in seen_messages:
        if cached_key == message_key:
            logging.debug(
                f"Duplicate detected: {message_key} at {current_timestamp}")
            return False

    seen_messages.append((current_timestamp, message_key))
    return True


def is_valid_message(data: dict, seen_messages: deque) -> tuple[bool, str]:
    """
    Validate message against all rules.
    Returns (is_valid, reason) tuple.
    """
    if not has_required_keys(data):
        missing = {'at', 'site', 'val'} - data.keys()
        logging.debug(f"Missing keys: {missing}")
        return False, f"missing keys: {missing}"

    if not is_valid_site(data['site']):
        logging.debug(f"Site validation failed for value: {data['site']}")
        return False, f"invalid site: {data['site']}"

    if not is_valid_val(data['val']):
        logging.debug(f"Val validation failed for value: {data['val']}")
        return False, f"invalid val: {data['val']}"

    if not is_valid_type(data):
        if 'type' not in data:
            logging.debug("Type key missing when val is -1")
            return False, "val is -1 but type is missing"
        logging.debug(f"Type validation failed for value: {data['type']}")
        return False, f"invalid type: {data['type']}"

    if not is_within_opening_hours(data['at']):
        logging.debug(f"Outside opening hours: {data['at']}")
        return False, f"outside opening hours: {data['at']}"

    if not is_not_duplicate(data, seen_messages):
        logging.debug(f"Duplicate message: {data}")
        return False, "duplicate message"

    return True, "valid"


def format_message_output(data: dict) -> str:
    """Format valid message for logging."""
    if data['val'] == -1:
        button_type = "assistance" if data['type'] == 0 else "emergency"
        return f"Valid message: {button_type} at {data['at']}, site={data['site']}"
    else:
        return f"Valid message: rating {data['val']} at {data['at']}, site={data['site']}"


def get_connection() -> psycopg2.extensions.connection:
    """Establishes and returns a connection to the Postgres database."""
    load_dotenv()
    conn = psycopg2.connect(
        host=environ.get("DB_HOST"),
        database=environ.get("DB_NAME"),
        user=environ.get("DB_USER"),
        password=environ.get("DB_PASSWORD")
    )
    return conn


def load_message_to_redshift(data: dict) -> None:
    """Load Kafka message to redshift"""
    conn = get_connection()

    cur = conn.cursor()

    event_at = data['at']
    exhibition_id = data['site']

    if 'type' in data:
        request_id = int(data['type']) + 1
        with cur:
            cur.execute(
                "INSERT INTO request_interaction (exhibition_id, request_id, event_at) VALUES (%s, %s, %s)",
                (exhibition_id, request_id, event_at)
            )
        conn.commit()

    else:
        rating_id = int(data['val']) + 1
        with cur:
            cur.execute(
                "INSERT INTO rating_interaction (exhibition_id, rating_id, event_at) VALUES (%s, %s, %s)",
                (exhibition_id, rating_id, event_at)
            )
        conn.commit()


def consume_messages(consumer: Consumer) -> None:
    """Processes Kafka messages with validation."""

    seen_messages = deque()

    try:
        while True:
            msg = consumer.poll(1.0)

            if msg is None:
                continue
            if msg.error():
                print(f"Consumer error: {msg.error()}")
                continue

            try:
                message_value = msg.value().decode('utf-8')
                data = json.loads(message_value)

                is_valid, reason = is_valid_message(data, seen_messages)

                if not is_valid:
                    logging.error(f"Skipping message - {reason}")
                    continue

                logging.info(format_message_output(data))
                load_message_to_redshift(data)

            except json.JSONDecodeError:
                logging.error("Skipping message - invalid JSON")
                continue
            except (UnicodeDecodeError, TypeError, ValueError) as e:
                logging.error(f"Skipping message - error: {e}")
                continue

    except KeyboardInterrupt:
        pass
    finally:
        consumer.close()


if __name__ == "__main__":

    load_dotenv()

    consumer = Consumer({
        "bootstrap.servers": environ["BOOTSTRAP_SERVERS"],
        "group.id": environ["GROUP_ID"],
        "auto.offset.reset": environ["AUTO_OFFSET"],
        'security.protocol': environ["SECURITY_PROTOCOL"],
        'sasl.mechanisms': environ["SASL_MECHANISM"],
        'sasl.username': environ["USERNAME"],
        'sasl.password': environ["PASSWORD"]
    })

    consumer.subscribe([environ["TOPIC"]])
    logger = init_logger()
    logger.info(f"Consumer started, subscribed to topic: {environ['TOPIC']}")

    consume_messages(consumer)

# Kafka Folder

## Purpose

This folder contains the Kafka consumer that processes real-time data from the Liverpool Museum of Natural History kiosks. The kiosks collect customer feedback (ratings) and assistance/emergency requests from various exhibitions.

## How To Use

### Setup

1. Install dependencies: `pip install -r requirements.txt`
2. Run `main.tf` in the pipeline folder (`pipeline/Terraform Files`) to set up infrastructure
3. Create the `.env` file with required environment variables (see below)
4. Clone the repo to EC2 and set up the database schema by running:
   ```bash
   ./bash_script/bash_schema.sh
   ```
5. Run the pipeline first to populate initial master data in the database
6. Start the consumer in the background:
   ```bash
   nohup bash -c 'source .venv/bin/activate && python3 consumer.py' > nohup.out 2>&1 &
   ```

## Testing

Run tests with:
```bash
pytest test_consumer.py
```

## File Structure

| File/Folder | Description |
|-------------|-------------|
| `consumer.py` | Main Kafka consumer that processes and validates messages |
| `test_consumer.py` | Pytest tests for consumer functions |
| `requirements.txt` | Python dependencies |
| `bash_script/bash_script.sh` | Deletes data from `request_interaction` and `rating_interaction` tables |
| `bash_script/bash_schema.sh` | Sets up the database schema |
| `bash_script/connect.sh` | Connects to EC2 terminal |

## Environment Variables

Create a `.env` file with the following:

### Kafka Configuration
```
BOOTSTRAP_SERVERS=your_bootstrap_servers
SECURITY_PROTOCOL=SASL_SSL
SASL_MECHANISM=PLAIN
USERNAME=your_kafka_username
PASSWORD=your_kafka_password
AUTO_OFFSET=earliest
GROUP_ID=your_group_id
TOPIC=lmnh
```

### Database Configuration
```
DB_HOST=your_database_host
DB_PORT=your_database_port
DB_NAME=your_database_name
DB_USER=your_database_user
DB_PASSWORD=your_database_password
```

### Bash Script Configuration (in `bash_script/` folder)
```
REDSHIFT_HOST=your_redshift_host
REDSHIFT_PORT=your_redshift_port
REDSHIFT_DB=your_redshift_database
REDSHIFT_USER=your_redshift_user
REDSHIFT_PASSWORD=your_redshift_password
```
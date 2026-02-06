"""ETL Pipeline extracting data from excel files, then loading it into a database """

from os import environ as ENV

import psycopg2
from dotenv import load_dotenv

from extract import get_s3_client, list_objects, download_objects
from transform import (
    combine_hist_data_csv_files,
    combine_json_exhibition_files,
    read_csv_via_pandas,
    manipulate_floor_column_for_upload,
    manipulate_department_column_for_upload,
    convert_data_to_csv,
    convert_exhibition_floor_column_to_floor_id,
    convert_exhibition_department_column_to_department_id,
    create_rating_dataframe,
    create_request_dataframe,
    clean_hist_data,
    extract_rating_data,
    clean_rating_data,
    extract_request_data,
    clean_request_data
)
from load import upload_csv_to_db


def get_connection() -> psycopg2.extensions.connection:
    """Establishes and returns a connection to the Postgres database."""
    load_dotenv()
    conn = psycopg2.connect(
        host=ENV.get("DB_HOST"),
        database=ENV.get("DB_NAME"),
        user=ENV.get("DB_USER"),
        password=ENV.get("DB_PASSWORD")
    )
    return conn


def extract() -> None:
    """Extract data from S3 bucket and save to local data folder."""
    load_dotenv()

    s3 = get_s3_client(ENV)

    objects = list_objects(s3, 'sigma-resources-museum')

    download_objects(s3, 'sigma-resources-museum', objects)


def transform() -> None:
    """Transform extracted data and save to local master_data folder."""

    # Combine Files
    combine_hist_data_csv_files(
        'data/lmnh_hist_data_*.csv', 'combined_data/lmnh_hist_data_combined.csv')
    combine_json_exhibition_files(
        'data/lmnh_exhibition_*.json', 'combined_data/lmnh_exhibitions_combined.csv')

    # Transform Master Data
    exhib_df = read_csv_via_pandas(
        './combined_data/lmnh_exhibitions_combined.csv')

    floor_df = manipulate_floor_column_for_upload(exhib_df)
    dep_df = manipulate_department_column_for_upload(exhib_df)

    convert_data_to_csv(floor_df, './master_data/upload_floors.csv')
    convert_data_to_csv(
        dep_df, './master_data/upload_departments.csv')

    # Transform Exhibition Data
    edited_exhib_floor_df = convert_exhibition_floor_column_to_floor_id(
        floor_df, exhib_df)
    edited_exhib_dep_df = convert_exhibition_department_column_to_department_id(
        dep_df, exhib_df)

    convert_data_to_csv(edited_exhib_floor_df,
                        './master_data/edited_exhibitions_floor.csv')

    convert_data_to_csv(edited_exhib_dep_df,
                        './master_data/edited_exhibitions_department.csv')

    # Rating/ Request Master Data Section
    rating_df = create_rating_dataframe()
    request_df = create_request_dataframe()

    convert_data_to_csv(rating_df, 'master_data/upload_ratings.csv')
    convert_data_to_csv(request_df, 'master_data/upload_requests.csv')

    hist_dt_df = read_csv_via_pandas(
        './combined_data/lmnh_hist_data_combined.csv')

    # Clean Kiosk Data Section
    cleaned_hist_dt_df = clean_hist_data(hist_dt_df)

    # Rating Interaction Data Section

    rating_data = extract_rating_data(cleaned_hist_dt_df)

    cleaned_rating_data_reordered = clean_rating_data(rating_data)

    convert_data_to_csv(cleaned_rating_data_reordered,
                        'master_data/upload_rating_interactions.csv')

    # Request Interaction Data Section

    request_data = extract_request_data(cleaned_hist_dt_df)

    cleaned_request_data_reordered = clean_request_data(request_data)

    convert_data_to_csv(cleaned_request_data_reordered,
                        'master_data/upload_request_interactions.csv')


def load() -> None:
    """Load transformed data into database"""
    conn = get_connection()

    # Exhibition Master Data Section
    upload_csv_to_db(conn, 'master_data/upload_departments.csv',
                     'department', 'department_id, department_name')

    upload_csv_to_db(conn, 'master_data/upload_floors.csv',
                     'floor', 'floor_id, floor_name')

    # Exhibition Data Section
    upload_csv_to_db(conn, 'master_data/upload_exhibitions.csv',
                     'exhibition', 'exhibition_id, exhibition_name, exhibition_description, department_id, floor_id, exhibition_start_date')

    # Rating/ Request Master Data Section
    upload_csv_to_db(conn, 'master_data/upload_requests.csv',
                     'request', 'request_value, request_description')

    upload_csv_to_db(conn, 'master_data/upload_ratings.csv',
                     'rating', 'rating_value, rating_description')

    # Rating/ Request Interaction Master Data Section
    upload_csv_to_db(conn, 'master_data/upload_rating_interactions.csv',
                     'rating_interaction', 'exhibition_id, rating_id, event_at')

    upload_csv_to_db(conn, 'master_data/upload_request_interactions.csv',
                     'request_interaction', 'exhibition_id, request_id, event_at')

    conn.close()


if __name__ == "__main__":
    extract()
    transform()
    load()

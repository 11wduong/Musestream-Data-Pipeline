"""Module to load data into the database."""

import psycopg2


def upload_csv_to_db(conn: psycopg2.extensions.connection, open_file_path: str, table_name: str, columns: str) -> None:
    """Uploads the request dataframe to the request table in the database."""
    with conn.cursor() as cur:
        with open(open_file_path, 'r') as f:
            next(f)

            cur.copy_expert(f"""
            COPY {table_name}({columns})
            FROM STDIN 
            WITH CSV
            """, f)

    conn.commit()

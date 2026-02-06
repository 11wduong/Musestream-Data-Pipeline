# Pipeline

This folder contains all code, documentation and resources required for the ETL pipeline.

## How To Use

1. Install dependencies: `pip install -r requirements.txt`
2. Set up your `.env` file with the required environment variables (see below)
3. Run `python pipeline.py`

### Environment Variables

Create a `.env` file with:
```
AWS_ACCESS_KEY=your_access_key
AWS_SECRET_KEY=your_secret_key
DB_HOST=your_database_host
DB_NAME=your_database_name
DB_USER=your_database_user
DB_PASSWORD=your_database_password
```

## Testing

Run tests with:
```bash
pytest
```

Test files:
- `test_extract.py` - Tests for S3 extraction functions
- `test_transform.py` - Tests for data transformation functions
- `test_load.py` - Tests for database loading functions

## Folder Structure

### Data

The raw data pulled from the S3 buckets.

### Combined Data

The data had numerous data parts split into multiple files. Relevant data have been combined into singular files.

### Master Data

Data that has been processed/transformed and is ready for upload to the Postgres database.

### SQL Files

SQL files to create the schema of the Postgres database.

### Terraform Files

Infrastructure as Code (IaC) to create the required database on AWS.

### Notebooks

Jupyter notebooks for data analysis and transformation exploration.

## Main Pipeline Files

| File | Description |
|------|-------------|
| `extract.py` | Extracts data from AWS S3 buckets |
| `transform.py` | Transforms and cleans raw data |
| `load.py` | Loads processed data into Postgres database |
| `pipeline.py` | Orchestrates the full ETL process |

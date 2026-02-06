# Musestream Data Pipeline

A data pipeline for the Liverpool Museum of Natural History (LMNH), processing visitor interaction data from exhibition kiosks.

## Overview

This project consists of two main components:

- **Pipeline**: Batch ETL process that extracts data from AWS S3, transforms it, and loads it into a PostgreSQL database
- **Kafka**: Real-time streaming consumer that processes live visitor interaction data from Kafka topics

## Project Structure

```
├── kafka/           # Real-time Kafka consumer for streaming data
├── pipeline/        # Batch ETL pipeline (Extract, Transform, Load)
└── .gitignore
```

## Getting Started

### Prerequisites

- Python 3.x
- AWS account with S3 and Redshift access
- Kafka cluster access
- PostgreSQL database

### Setup

1. Clone the repository
2. Install dependencies:
   ```bash
   pip install -r kafka/requirements.txt
   pip install -r pipeline/requirements.txt
   ```
3. Configure environment variables (see individual folder READMEs for `.env` requirements)
4. Deploy infrastructure using Terraform files in `pipeline/Terraform Files/`

## Usage

- **Batch Pipeline**: Run `python pipeline/pipeline.py`
- **Kafka Consumer**: See [kafka/readme.md](kafka/readme.md) for streaming setup

## Documentation

- [Pipeline README](pipeline/README.md)
- [Kafka README](kafka/readme.md)

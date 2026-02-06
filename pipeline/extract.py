"""Module to extract data from S3 bucket and download it to data folder."""

from os import environ as ENV, _Environ
from dotenv import load_dotenv
from boto3 import client


def get_s3_client(config: _Environ) -> client:
    """Return a live S3 client. - Connection you'll won't need to close."""
    return client(service_name="s3",
                  aws_access_key_id=ENV["AWS_ACCESS_KEY"],
                  aws_secret_access_key=ENV["AWS_SECRET_KEY"])


def list_buckets(s3_client: client) -> list[str]:
    """Returns a list of bucket names."""
    return s3_client.list_buckets()["Buckets"]


def list_objects(s3_client: client, bucket_name: str) -> list[str]:
    """Specifying bucket name then returning name of contents."""
    objects = s3_client.list_objects(Bucket=bucket_name)["Contents"]
    return [o["Key"] for o in objects]


def download_objects(s3_client: client, bucket_name: str, objects: list[str]) -> None:
    """Downloads all objects within the bucket."""
    for o in objects:
        s3_client.download_file(Bucket=bucket_name,
                                Key=o,
                                Filename=f"./data/{o}")

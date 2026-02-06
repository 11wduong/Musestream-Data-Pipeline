"""Tests for extract.py module."""

import pytest
from unittest.mock import MagicMock, patch


class TestListBuckets:
    """Tests for list_buckets function."""

    def test_list_buckets_returns_list(self):
        """Test that list_buckets returns the Buckets list from response."""
        from extract import list_buckets

        mock_s3_client = MagicMock()
        mock_s3_client.list_buckets.return_value = {
            "Buckets": [{"Name": "bucket1"}, {"Name": "bucket2"}]
        }

        result = list_buckets(mock_s3_client)

        assert result == [{"Name": "bucket1"}, {"Name": "bucket2"}]
        mock_s3_client.list_buckets.assert_called_once()

    def test_list_buckets_empty(self):
        """Test that list_buckets handles empty bucket list."""
        from extract import list_buckets

        mock_s3_client = MagicMock()
        mock_s3_client.list_buckets.return_value = {"Buckets": []}

        result = list_buckets(mock_s3_client)

        assert result == []


class TestListObjects:
    """Tests for list_objects function."""

    def test_list_objects_returns_keys(self):
        """Test that list_objects returns list of object keys."""
        from extract import list_objects

        mock_s3_client = MagicMock()
        mock_s3_client.list_objects.return_value = {
            "Contents": [
                {"Key": "file1.json"},
                {"Key": "file2.csv"},
                {"Key": "file3.txt"}
            ]
        }

        result = list_objects(mock_s3_client, "test-bucket")

        assert result == ["file1.json", "file2.csv", "file3.txt"]
        mock_s3_client.list_objects.assert_called_once_with(
            Bucket="test-bucket")

    def test_list_objects_single_object(self):
        """Test list_objects with single object."""
        from extract import list_objects

        mock_s3_client = MagicMock()
        mock_s3_client.list_objects.return_value = {
            "Contents": [{"Key": "only_file.json"}]
        }

        result = list_objects(mock_s3_client, "my-bucket")

        assert result == ["only_file.json"]


class TestDownloadObjects:
    """Tests for download_objects function."""

    def test_download_objects_calls_download_file(self):
        """Test that download_objects calls download_file for each object."""
        from extract import download_objects

        mock_s3_client = MagicMock()
        objects = ["file1.json", "file2.csv"]

        download_objects(mock_s3_client, "test-bucket", objects)

        assert mock_s3_client.download_file.call_count == 2
        mock_s3_client.download_file.assert_any_call(
            Bucket="test-bucket",
            Key="file1.json",
            Filename="./data/file1.json"
        )
        mock_s3_client.download_file.assert_any_call(
            Bucket="test-bucket",
            Key="file2.csv",
            Filename="./data/file2.csv"
        )

    def test_download_objects_empty_list(self):
        """Test download_objects with empty list does nothing."""
        from extract import download_objects

        mock_s3_client = MagicMock()

        download_objects(mock_s3_client, "test-bucket", [])

        mock_s3_client.download_file.assert_not_called()


class TestGetS3Client:
    """Tests for get_s3_client function."""

    @patch("extract.client")
    def test_get_s3_client_uses_correct_credentials(self, mock_boto_client):
        """Test that get_s3_client creates client with correct credentials."""
        from extract import get_s3_client

        mock_config = {
            "AWS_ACCESS_KEY": "test_access_key",
            "AWS_SECRET_KEY": "test_secret_key"
        }

        with patch.dict("extract.ENV", mock_config):
            get_s3_client(mock_config)

        mock_boto_client.assert_called_once_with(
            service_name="s3",
            aws_access_key_id="test_access_key",
            aws_secret_access_key="test_secret_key"
        )

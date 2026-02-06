"""Tests for transform.py module."""

import pytest
import pandas as pd
from unittest.mock import patch, mock_open, MagicMock
import json


class TestReadCsvViaPandas:
    """Tests for read_csv_via_pandas function."""

    @patch("transform.pd.read_csv")
    def test_read_csv_returns_dataframe(self, mock_read_csv):
        """Test that read_csv_via_pandas returns a DataFrame."""
        from transform import read_csv_via_pandas

        mock_df = pd.DataFrame({"col1": [1, 2], "col2": [3, 4]})
        mock_read_csv.return_value = mock_df

        result = read_csv_via_pandas("test.csv")

        mock_read_csv.assert_called_once_with("test.csv")
        assert isinstance(result, pd.DataFrame)


class TestConvertDataToCsv:
    """Tests for convert_data_to_csv function."""

    def test_convert_data_to_csv_calls_to_csv(self):
        """Test that convert_data_to_csv writes DataFrame to CSV."""
        from transform import convert_data_to_csv

        mock_df = MagicMock(spec=pd.DataFrame)

        convert_data_to_csv(mock_df, "output.csv")

        mock_df.to_csv.assert_called_once_with("output.csv", index=False)


class TestManipulateFloorColumnForUpload:
    """Tests for manipulate_floor_column_for_upload function."""

    def test_creates_floor_dataframe_with_ids(self):
        """Test that floor dataframe is created with correct IDs."""
        from transform import manipulate_floor_column_for_upload

        exhib_df = pd.DataFrame(
            {"FLOOR": ["Floor 1", "Floor 2", "Floor 1", "Floor 3"]})

        result = manipulate_floor_column_for_upload(exhib_df)

        assert "floor_id" in result.columns
        assert "floor_name" in result.columns
        assert len(result) == 3  # 3 unique floors
        assert list(result["floor_id"]) == [1, 2, 3]


class TestManipulateDepartmentColumnForUpload:
    """Tests for manipulate_department_column_for_upload function."""

    def test_creates_department_dataframe_with_ids(self):
        """Test that department dataframe is created with correct IDs."""
        from transform import manipulate_department_column_for_upload

        exhib_df = pd.DataFrame(
            {"DEPARTMENT": ["Science", "History", "Science"]})

        result = manipulate_department_column_for_upload(exhib_df)

        assert "department_id" in result.columns
        assert "department_name" in result.columns
        assert len(result) == 2  # 2 unique departments


class TestCreateRatingDataframe:
    """Tests for create_rating_dataframe function."""

    def test_creates_rating_dataframe(self):
        """Test that rating dataframe has correct structure."""
        from transform import create_rating_dataframe

        result = create_rating_dataframe()

        assert "rating_value" in result.columns
        assert "rating_description" in result.columns
        assert len(result) == 5
        assert list(result["rating_value"]) == [0, 1, 2, 3, 4]
        assert list(result["rating_description"]) == [
            "Terrible", "Bad", "Neutral", "Good", "Amazing"]


class TestCreateRequestDataframe:
    """Tests for create_request_dataframe function."""

    def test_creates_request_dataframe(self):
        """Test that request dataframe has correct structure."""
        from transform import create_request_dataframe

        result = create_request_dataframe()

        assert "request_value" in result.columns
        assert "request_description" in result.columns
        assert len(result) == 2
        assert list(result["request_value"]) == [0, 1]
        assert list(result["request_description"]) == [
            "assistance", "emergency"]


class TestCleanHistData:
    """Tests for clean_hist_data function."""

    def test_converts_at_column_to_datetime(self):
        """Test that 'at' column is converted to datetime."""
        from transform import clean_hist_data

        hist_df = pd.DataFrame({
            "at": ["2024-01-15 10:30:00", "2024-01-16 14:45:00"],
            "val": [1, 2]
        })

        result = clean_hist_data(hist_df)

        assert pd.api.types.is_datetime64_any_dtype(result["at"])


class TestExtractRatingData:
    """Tests for extract_rating_data function."""

    def test_filters_out_val_minus_one(self):
        """Test that rows with val=-1 are filtered out."""
        from transform import extract_rating_data

        cleaned_df = pd.DataFrame({
            "at": pd.to_datetime(["2024-01-15", "2024-01-16", "2024-01-17"]),
            "val": [1, -1, 3],
            "type": [0, 1, 0]
        })

        result = extract_rating_data(cleaned_df)

        assert len(result) == 2
        assert -1 not in result["val"].values


class TestExtractRequestData:
    """Tests for extract_request_data function."""

    def test_filters_only_val_minus_one(self):
        """Test that only rows with val=-1 are kept."""
        from transform import extract_request_data

        cleaned_df = pd.DataFrame({
            "at": pd.to_datetime(["2024-01-15", "2024-01-16", "2024-01-17"]),
            "val": [1, -1, -1],
            "type": [0, 1, 0]
        })

        result = extract_request_data(cleaned_df)

        assert len(result) == 2
        assert all(result["val"] == -1)


class TestCleanRatingData:
    """Tests for clean_rating_data function."""

    def test_drops_type_column_and_renames(self):
        """Test that type column is dropped and columns are renamed."""
        from transform import clean_rating_data

        rating_data = pd.DataFrame({
            "at": pd.to_datetime(["2024-01-15"]),
            "site": [1],
            "val": [2],
            "type": [0]
        })

        result = clean_rating_data(rating_data)

        assert "type" not in result.columns
        assert list(result.columns) == [
            "exhibition_id", "rating_id", "event_at"]


class TestCleanRequestData:
    """Tests for clean_request_data function."""

    def test_drops_val_column_and_renames(self):
        """Test that val column is dropped and columns are renamed."""
        from transform import clean_request_data

        request_data = pd.DataFrame({
            "at": pd.to_datetime(["2024-01-15"]),
            "site": [1],
            "val": [-1],
            "type": [0.0]
        })

        result = clean_request_data(request_data)

        assert "val" not in result.columns
        assert list(result.columns) == [
            "exhibition_id", "request_id", "event_at"]

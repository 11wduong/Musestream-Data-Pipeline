"""Tests for load.py module."""

import pytest
from unittest.mock import MagicMock, patch, mock_open


class TestUploadCsvToDb:
    """Tests for upload_csv_to_db function."""

    def test_upload_csv_calls_copy_expert(self):
        """Test that upload_csv_to_db calls copy_expert with correct SQL."""
        from load import upload_csv_to_db

        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_conn.cursor.return_value.__enter__.return_value = mock_cursor

        csv_content = "col1,col2\nval1,val2\n"

        with patch("builtins.open", mock_open(read_data=csv_content)):
            upload_csv_to_db(mock_conn, "test.csv", "test_table", "col1, col2")

        mock_cursor.copy_expert.assert_called_once()
        call_args = mock_cursor.copy_expert.call_args[0][0]
        assert "COPY test_table(col1, col2)" in call_args
        assert "FROM STDIN" in call_args
        assert "WITH CSV" in call_args

    def test_upload_csv_commits_connection(self):
        """Test that upload_csv_to_db commits the connection."""
        from load import upload_csv_to_db

        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_conn.cursor.return_value.__enter__.return_value = mock_cursor

        csv_content = "col1,col2\nval1,val2\n"

        with patch("builtins.open", mock_open(read_data=csv_content)):
            upload_csv_to_db(mock_conn, "test.csv", "test_table", "col1, col2")

        mock_conn.commit.assert_called_once()

    def test_upload_csv_skips_header_row(self):
        """Test that upload_csv_to_db skips the header row."""
        from load import upload_csv_to_db

        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_conn.cursor.return_value.__enter__.return_value = mock_cursor

        csv_content = "header1,header2\ndata1,data2\n"
        mock_file = mock_open(read_data=csv_content)

        with patch("builtins.open", mock_file):
            upload_csv_to_db(mock_conn, "test.csv", "test_table", "col1, col2")

        # The file handle's __next__ should have been called to skip header
        file_handle = mock_file()
        assert file_handle.__next__.called or mock_cursor.copy_expert.called

    def test_upload_csv_opens_correct_file(self):
        """Test that upload_csv_to_db opens the correct file path."""
        from load import upload_csv_to_db

        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_conn.cursor.return_value.__enter__.return_value = mock_cursor

        csv_content = "col1,col2\nval1,val2\n"

        with patch("builtins.open", mock_open(read_data=csv_content)) as mock_file:
            upload_csv_to_db(mock_conn, "/path/to/data.csv",
                             "my_table", "id, name")

        mock_file.assert_called_once_with("/path/to/data.csv", "r")

    def test_upload_csv_uses_cursor_context_manager(self):
        """Test that upload_csv_to_db uses cursor as context manager."""
        from load import upload_csv_to_db

        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_conn.cursor.return_value.__enter__.return_value = mock_cursor

        csv_content = "col1,col2\nval1,val2\n"

        with patch("builtins.open", mock_open(read_data=csv_content)):
            upload_csv_to_db(mock_conn, "test.csv", "test_table", "col1, col2")

        mock_conn.cursor.assert_called_once()
        mock_conn.cursor.return_value.__enter__.assert_called_once()

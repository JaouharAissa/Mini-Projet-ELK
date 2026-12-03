"""Tests for validation module."""
import pytest
from pathlib import Path
import tempfile
import csv
import json

import sys
sys.path.insert(0, str(Path(__file__).parent.parent / "webapp"))

from app.services.validation import (
    validate_file,
    ValidationError,
    ALLOWED_EXTENSIONS,
    EXPECTED_COLUMNS,
)


class TestValidationBasics:
    """Test basic validation functions."""
    
    def test_allowed_extensions(self):
        """Test that allowed extensions are defined."""
        assert ".csv" in ALLOWED_EXTENSIONS
        assert ".json" in ALLOWED_EXTENSIONS
        assert ".txt" in ALLOWED_EXTENSIONS
    
    def test_expected_columns(self):
        """Test that expected CSV columns are defined."""
        assert "timestamp" in EXPECTED_COLUMNS
        assert "level" in EXPECTED_COLUMNS
        assert "service" in EXPECTED_COLUMNS
        assert "event_type" in EXPECTED_COLUMNS
        assert "src_ip" in EXPECTED_COLUMNS
        assert "username" in EXPECTED_COLUMNS
        assert "message" in EXPECTED_COLUMNS


class TestCSVValidation:
    """Test CSV file validation."""
    
    def test_valid_csv(self):
        """Test validation of a valid CSV file."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, newline='') as f:
            writer = csv.writer(f)
            writer.writerow(EXPECTED_COLUMNS)
            writer.writerow([
                "2024-12-03T10:00:00Z",
                "INFO",
                "auth",
                "login_success",
                "192.168.1.100",
                "alice",
                "Login successful"
            ])
            writer.writerow([
                "2024-12-03T10:00:01Z",
                "ERROR",
                "api",
                "request_failed",
                "192.168.1.101",
                "bob",
                "Internal server error"
            ])
            temp_path = Path(f.name)
        
        try:
            count, preview = validate_file(temp_path, ".csv")
            assert count == 2
            assert len(preview) == 2
            assert preview[0]["level"] == "INFO"
            assert preview[1]["level"] == "ERROR"
        finally:
            temp_path.unlink()
    
    def test_empty_csv(self):
        """Test validation of empty CSV file."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, newline='') as f:
            temp_path = Path(f.name)
        
        try:
            with pytest.raises(ValidationError, match="empty"):
                validate_file(temp_path, ".csv")
        finally:
            temp_path.unlink()
    
    def test_csv_wrong_header(self):
        """Test validation of CSV with wrong header."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, newline='') as f:
            writer = csv.writer(f)
            writer.writerow(["wrong", "header", "columns"])
            writer.writerow(["data1", "data2", "data3"])
            temp_path = Path(f.name)
        
        try:
            with pytest.raises(ValidationError, match="Invalid CSV header"):
                validate_file(temp_path, ".csv")
        finally:
            temp_path.unlink()
    
    def test_csv_no_data_rows(self):
        """Test validation of CSV with header but no data."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, newline='') as f:
            writer = csv.writer(f)
            writer.writerow(EXPECTED_COLUMNS)
            temp_path = Path(f.name)
        
        try:
            with pytest.raises(ValidationError, match="no data rows"):
                validate_file(temp_path, ".csv")
        finally:
            temp_path.unlink()
    
    def test_csv_inconsistent_columns(self):
        """Test validation of CSV with inconsistent column count."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, newline='') as f:
            writer = csv.writer(f)
            writer.writerow(EXPECTED_COLUMNS)
            writer.writerow(["2024-12-03T10:00:00Z", "INFO", "auth"])  # Too few columns
            temp_path = Path(f.name)
        
        try:
            with pytest.raises(ValidationError, match="columns found"):
                validate_file(temp_path, ".csv")
        finally:
            temp_path.unlink()


class TestJSONValidation:
    """Test JSON file validation."""
    
    def test_valid_json(self):
        """Test validation of valid NDJSON file."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            f.write(json.dumps({"timestamp": "2024-12-03T10:00:00Z", "level": "INFO", "service": "auth"}) + "\n")
            f.write(json.dumps({"timestamp": "2024-12-03T10:00:01Z", "level": "ERROR", "service": "api"}) + "\n")
            temp_path = Path(f.name)
        
        try:
            count, preview = validate_file(temp_path, ".json")
            assert count == 2
            assert len(preview) == 2
            assert preview[0]["level"] == "INFO"
            assert preview[1]["level"] == "ERROR"
        finally:
            temp_path.unlink()
    
    def test_empty_json(self):
        """Test validation of empty JSON file."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            temp_path = Path(f.name)
        
        try:
            with pytest.raises(ValidationError, match="no events"):
                validate_file(temp_path, ".json")
        finally:
            temp_path.unlink()
    
    def test_invalid_json_syntax(self):
        """Test validation of JSON with syntax error."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            f.write("{invalid json syntax\n")
            temp_path = Path(f.name)
        
        try:
            with pytest.raises(ValidationError, match="invalid JSON"):
                validate_file(temp_path, ".json")
        finally:
            temp_path.unlink()
    
    def test_json_not_object(self):
        """Test validation of JSON where line is not an object."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            f.write('"this is a string, not an object"\n')
            temp_path = Path(f.name)
        
        try:
            with pytest.raises(ValidationError, match="must be a JSON object"):
                validate_file(temp_path, ".json")
        finally:
            temp_path.unlink()


class TestTXTValidation:
    """Test TXT file validation."""
    
    def test_valid_txt(self):
        """Test validation of valid TXT file."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write("2024-12-03T10:00:00Z INFO auth login_success 192.168.1.100 alice Login successful\n")
            f.write("2024-12-03T10:00:01Z ERROR api request_failed 192.168.1.101 bob Internal error\n")
            temp_path = Path(f.name)
        
        try:
            count, preview = validate_file(temp_path, ".txt")
            assert count == 2
            assert len(preview) == 2
            assert preview[0]["level"] == "INFO"
            assert preview[1]["level"] == "ERROR"
        finally:
            temp_path.unlink()
    
    def test_empty_txt(self):
        """Test validation of empty TXT file."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            temp_path = Path(f.name)
        
        try:
            with pytest.raises(ValidationError, match="no events"):
                validate_file(temp_path, ".txt")
        finally:
            temp_path.unlink()
    
    def test_txt_invalid_format(self):
        """Test validation of TXT with invalid format."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write("This line does not match the expected format\n")
            temp_path = Path(f.name)
        
        try:
            with pytest.raises(ValidationError, match="expected"):
                validate_file(temp_path, ".txt")
        finally:
            temp_path.unlink()
    
    def test_txt_invalid_ip(self):
        """Test validation of TXT with invalid IP address."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write("2024-12-03T10:00:00Z INFO auth login_success not.an.ip.address alice Login\n")
            temp_path = Path(f.name)
        
        try:
            with pytest.raises(ValidationError, match="invalid IP"):
                validate_file(temp_path, ".txt")
        finally:
            temp_path.unlink()


class TestNonUTF8:
    """Test handling of non-UTF8 files."""
    
    def test_non_utf8_file(self):
        """Test validation of non-UTF8 file."""
        with tempfile.NamedTemporaryFile(mode='wb', suffix='.csv', delete=False) as f:
            # Write invalid UTF-8 bytes
            f.write(b'\xff\xfe Invalid UTF-8')
            temp_path = Path(f.name)
        
        try:
            with pytest.raises(ValidationError, match="not valid UTF-8"):
                validate_file(temp_path, ".csv")
        finally:
            temp_path.unlink()

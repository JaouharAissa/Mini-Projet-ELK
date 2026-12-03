"""Tests for upload routes."""
import pytest
from pathlib import Path
import io

import sys
sys.path.insert(0, str(Path(__file__).parent.parent / "webapp"))

from app import create_app


@pytest.fixture
def app():
    """Create test Flask app."""
    app = create_app()
    app.config['TESTING'] = True
    app.config['UPLOAD_DIR'] = '/tmp/test_uploads'
    return app


@pytest.fixture
def client(app):
    """Create test client."""
    return app.test_client()


class TestUploadPreview:
    """Test /api/v1/upload/preview endpoint."""
    
    def test_preview_valid_csv(self, client):
        """Test preview of valid CSV file."""
        csv_data = b"""timestamp,level,service,event_type,src_ip,username,message
2024-12-03T10:00:00Z,INFO,auth,login_success,192.168.1.100,alice,Login successful
2024-12-03T10:00:01Z,ERROR,api,request_failed,192.168.1.101,bob,Error occurred
"""
        response = client.post(
            '/api/v1/upload/preview',
            data={'file': (io.BytesIO(csv_data), 'test.csv')},
            content_type='multipart/form-data'
        )
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['filename'] == 'test.csv'
        assert data['log_count'] == 2
        assert len(data['preview']) == 2
        assert data['preview'][0]['level'] == 'INFO'
    
    def test_preview_no_file(self, client):
        """Test preview without file."""
        response = client.post('/api/v1/upload/preview')
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data
        assert 'No file' in data['error']
    
    def test_preview_invalid_extension(self, client):
        """Test preview with invalid file extension."""
        response = client.post(
            '/api/v1/upload/preview',
            data={'file': (io.BytesIO(b'data'), 'test.exe')},
            content_type='multipart/form-data'
        )
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'Unsupported format' in data['error']
    
    def test_preview_invalid_csv(self, client):
        """Test preview with invalid CSV content."""
        csv_data = b"""wrong,header
data1,data2
"""
        response = client.post(
            '/api/v1/upload/preview',
            data={'file': (io.BytesIO(csv_data), 'test.csv')},
            content_type='multipart/form-data'
        )
        
        assert response.status_code == 422
        data = response.get_json()
        assert 'error' in data


class TestUpload:
    """Test /upload endpoint."""
    
    def test_upload_no_file(self, client):
        """Test upload without file."""
        response = client.post('/upload')
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'No file' in data['error']
    
    def test_upload_invalid_extension(self, client):
        """Test upload with invalid extension."""
        response = client.post(
            '/upload',
            data={'file': (io.BytesIO(b'data'), 'test.pdf')},
            content_type='multipart/form-data'
        )
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'Unsupported format' in data['error']


class TestHealthEndpoint:
    """Test /health endpoint."""
    
    def test_health(self, client):
        """Test health check endpoint."""
        response = client.get('/health')
        
        # May return 200 or 503 depending on services availability
        assert response.status_code in [200, 503]
        data = response.get_json()
        assert 'status' in data
        assert 'checks' in data


class TestAPIEndpoints:
    """Test API v1 endpoints."""
    
    def test_logs_default(self, client):
        """Test GET /api/v1/logs with default parameters."""
        response = client.get('/api/v1/logs')
        
        assert response.status_code in [200, 503]  # 503 if ES not available
        if response.status_code == 200:
            data = response.get_json()
            assert 'total' in data
            assert 'logs' in data
            assert 'page' in data
            assert 'size' in data
    
    def test_logs_invalid_level(self, client):
        """Test GET /api/v1/logs with invalid level."""
        response = client.get('/api/v1/logs?level=INVALID')
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data
    
    def test_logs_invalid_page(self, client):
        """Test GET /api/v1/logs with invalid page."""
        response = client.get('/api/v1/logs?page=abc')
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data
    
    def test_stats(self, client):
        """Test GET /api/v1/stats."""
        response = client.get('/api/v1/stats')
        
        assert response.status_code in [200, 503]
        if response.status_code == 200:
            data = response.get_json()
            assert 'total_logs' in data
            assert 'error_logs' in data
            assert 'files_uploaded' in data
    
    def test_files(self, client):
        """Test GET /api/v1/files."""
        response = client.get('/api/v1/files')
        
        assert response.status_code in [200, 503]
        if response.status_code == 200:
            data = response.get_json()
            assert 'total' in data
            assert 'files' in data
    
    def test_searches(self, client):
        """Test GET /api/v1/searches."""
        response = client.get('/api/v1/searches')
        
        assert response.status_code in [200, 503]
        if response.status_code == 200:
            data = response.get_json()
            assert 'total' in data
            assert 'searches' in data

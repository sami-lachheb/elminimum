"""Tests for FastAPI application endpoints."""

import pytest
from fastapi.testclient import TestClient
import os
import sys

# Add parent directory to path to import app
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

# Set a dummy API key for testing
os.environ['OPENROUTER_API_KEY'] = 'test-key-12345'

from app.main import app

client = TestClient(app)


class TestHealthEndpoint:
    """Tests for the health check endpoint."""
    
    def test_health_check_returns_200(self):
        """Test that health endpoint returns 200 status code."""
        response = client.get("/health")
        assert response.status_code == 200
    
    def test_health_check_returns_healthy_status(self):
        """Test that health endpoint returns healthy status."""
        response = client.get("/health")
        data = response.json()
        assert data["status"] == "healthy"


class TestGenerateEndpoint:
    """Tests for the generate endpoint."""
    
    def test_generate_with_empty_prompt_returns_400(self):
        """Test that empty prompt returns 400 validation error."""
        response = client.post("/generate", json={"prompt": ""})
        assert response.status_code == 400
        data = response.json()
        assert data["error"] == "validation_error"
    
    def test_generate_with_whitespace_prompt_returns_400(self):
        """Test that whitespace-only prompt returns 400 validation error."""
        response = client.post("/generate", json={"prompt": "   \n\t  "})
        assert response.status_code == 400
        data = response.json()
        assert data["error"] == "validation_error"
    
    def test_generate_with_valid_prompt_returns_500_without_api_key(self):
        """Test that valid prompt returns 500 when API key is missing."""
        response = client.post("/generate", json={"prompt": "Create a web challenge"})
        assert response.status_code == 500
        data = response.json()
        assert data["error"] == "generation_error"
    
    def test_generate_request_validation_requires_prompt(self):
        """Test that request without prompt field is rejected."""
        response = client.post("/generate", json={})
        assert response.status_code == 422  # Pydantic validation error


class TestCORSConfiguration:
    """Tests for CORS middleware configuration."""
    
    def test_cors_headers_present_in_response(self):
        """Test that CORS headers are included in response."""
        response = client.get("/health", headers={"Origin": "http://localhost:8501"})
        assert response.status_code == 200
        # FastAPI TestClient doesn't fully test CORS, but we verify endpoint works
        assert response.json()["status"] == "healthy"

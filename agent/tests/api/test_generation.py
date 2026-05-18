"""Tests for the POST /generate endpoint."""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
import os
import sys

# Add parent directory to path to import app
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

# Set a dummy API key for testing
os.environ['OPENROUTER_API_KEY'] = 'test-key-12345'

from app.main import app
from app.models import ExtractedSpecs

client = TestClient(app)


class TestGenerateEndpointValidation:
    """Tests for request validation in the generate endpoint."""
    
    def test_empty_prompt_returns_400(self):
        """Test that empty prompt returns 400 validation error."""
        response = client.post("/generate", json={"prompt": ""})
        assert response.status_code == 400
        data = response.json()
        assert data["error"] == "validation_error"
        assert "Prompt is required" in data["details"]
    
    def test_whitespace_only_prompt_returns_400(self):
        """Test that whitespace-only prompt returns 400 validation error."""
        response = client.post("/generate", json={"prompt": "   \n\t  "})
        assert response.status_code == 400
        data = response.json()
        assert data["error"] == "validation_error"
    
    def test_missing_prompt_field_returns_422(self):
        """Test that missing prompt field returns 422 Pydantic validation error."""
        response = client.post("/generate", json={})
        assert response.status_code == 422


class TestGenerateEndpointWithMockedDependencies:
    """Tests for the generate endpoint with mocked parser and generator."""
    
    @patch('app.main.get_generator')
    @patch('app.main.get_parser')
    def test_generate_with_valid_prompt_returns_all_three_files(self, mock_get_parser, mock_get_generator):
        """Test that valid prompt returns all three files."""
        # Mock parser
        mock_parser = MagicMock()
        mock_parser.parse.return_value = ExtractedSpecs(
            challenge_name="Web Challenge",
            description="A web-based CTF challenge",
            ports=[8080, 8443],
            base_image="nginx:latest"
        )
        mock_get_parser.return_value = mock_parser
        
        # Mock generator
        mock_generator = MagicMock()
        mock_generator.generate.return_value = {
            "docker_compose": "version: '3.8'\nservices:\n  web:\n    image: nginx:latest\n    ports:\n      - '8080:8080'",
            "dockerfile": "FROM nginx:latest\nCOPY . /usr/share/nginx/html\nEXPOSE 8080\nCMD ['nginx', '-g', 'daemon off;']",
            "entrypoint": "#!/bin/bash\necho 'Starting challenge'\nnginx -g 'daemon off;'"
        }
        mock_get_generator.return_value = mock_generator
        
        response = client.post("/generate", json={"prompt": "Create a web challenge on port 8080"})
        
        assert response.status_code == 200
        data = response.json()
        assert "docker_compose" in data
        assert "dockerfile" in data
        assert "entrypoint" in data
        assert len(data["docker_compose"]) > 0
        assert len(data["dockerfile"]) > 0
        assert len(data["entrypoint"]) > 0
    
    @patch('app.main.get_generator')
    @patch('app.main.get_parser')
    def test_generate_calls_parser_with_prompt(self, mock_get_parser, mock_get_generator):
        """Test that parser is called with the user's prompt."""
        mock_parser = MagicMock()
        mock_parser.parse.return_value = ExtractedSpecs(
            challenge_name="Test",
            description="Test challenge",
            ports=[8080],
            base_image="ubuntu:22.04"
        )
        mock_get_parser.return_value = mock_parser
        
        mock_generator = MagicMock()
        mock_generator.generate.return_value = {
            "docker_compose": "version: '3.8'\nservices:\n  test:\n    image: ubuntu:22.04",
            "dockerfile": "FROM ubuntu:22.04\nCOPY . /app\nEXPOSE 8080\nCMD ['/entrypoint.sh']",
            "entrypoint": "#!/bin/bash\necho 'test'"
        }
        mock_get_generator.return_value = mock_generator
        
        prompt = "Create a test challenge"
        response = client.post("/generate", json={"prompt": prompt})
        
        assert response.status_code == 200
        mock_parser.parse.assert_called_once_with(prompt)
    
    @patch('app.main.get_generator')
    @patch('app.main.get_parser')
    def test_generate_calls_generator_with_specs(self, mock_get_parser, mock_get_generator):
        """Test that generator is called with extracted specs."""
        specs = ExtractedSpecs(
            challenge_name="Test Challenge",
            description="A test challenge",
            ports=[9000],
            base_image="python:3.11"
        )
        
        mock_parser = MagicMock()
        mock_parser.parse.return_value = specs
        mock_get_parser.return_value = mock_parser
        
        mock_generator = MagicMock()
        mock_generator.generate.return_value = {
            "docker_compose": "version: '3.8'\nservices:\n  app:\n    image: python:3.11",
            "dockerfile": "FROM python:3.11\nCOPY . /app\nEXPOSE 9000\nCMD ['/entrypoint.sh']",
            "entrypoint": "#!/bin/bash\npython /app/main.py"
        }
        mock_get_generator.return_value = mock_generator
        
        response = client.post("/generate", json={"prompt": "Create a Python challenge"})
        
        assert response.status_code == 200
        mock_generator.generate.assert_called_once_with(specs)
        assert specs.flag is not None
        assert specs.flag.startswith("FLAG{")


class TestGenerateEndpointSyntaxValidation:
    """Tests for syntax validation in the generate endpoint."""
    
    @patch('app.main.get_generator')
    @patch('app.main.get_parser')
    def test_invalid_docker_compose_returns_500(self, mock_get_parser, mock_get_generator):
        """Test that invalid docker-compose.yml returns 500 syntax error."""
        mock_parser = MagicMock()
        mock_parser.parse.return_value = ExtractedSpecs(
            challenge_name="Test",
            description="Test",
            ports=[8080],
            base_image="ubuntu:22.04"
        )
        mock_get_parser.return_value = mock_parser
        
        # Invalid YAML - unclosed bracket
        mock_generator = MagicMock()
        mock_generator.generate.return_value = {
            "docker_compose": "version: '3.8'\nservices:\n  test: [unclosed",
            "dockerfile": "FROM ubuntu:22.04\nCOPY . /app\nEXPOSE 8080\nCMD ['/entrypoint.sh']",
            "entrypoint": "#!/bin/bash\necho 'test'"
        }
        mock_get_generator.return_value = mock_generator
        
        response = client.post("/generate", json={"prompt": "Create a challenge"})
        
        assert response.status_code == 500
        data = response.json()
        assert data["error"] == "syntax_error"
        assert "docker-compose" in data["details"].lower()
    
    @patch('app.main.get_generator')
    @patch('app.main.get_parser')
    def test_invalid_dockerfile_returns_500(self, mock_get_parser, mock_get_generator):
        """Test that invalid Dockerfile returns 500 syntax error."""
        mock_parser = MagicMock()
        mock_parser.parse.return_value = ExtractedSpecs(
            challenge_name="Test",
            description="Test",
            ports=[8080],
            base_image="ubuntu:22.04"
        )
        mock_get_parser.return_value = mock_parser
        
        # Missing required instructions
        mock_generator = MagicMock()
        mock_generator.generate.return_value = {
            "docker_compose": "version: '3.8'\nservices:\n  test:\n    image: ubuntu:22.04",
            "dockerfile": "FROM ubuntu:22.04\nRUN apt-get update",  # Missing COPY, EXPOSE, CMD
            "entrypoint": "#!/bin/bash\necho 'test'"
        }
        mock_get_generator.return_value = mock_generator
        
        response = client.post("/generate", json={"prompt": "Create a challenge"})
        
        assert response.status_code == 500
        data = response.json()
        assert data["error"] == "syntax_error"
        assert "dockerfile" in data["details"].lower()
    
    @patch('app.main.get_generator')
    @patch('app.main.get_parser')
    def test_invalid_entrypoint_returns_500(self, mock_get_parser, mock_get_generator):
        """Test that invalid entrypoint.sh returns 500 syntax error."""
        mock_parser = MagicMock()
        mock_parser.parse.return_value = ExtractedSpecs(
            challenge_name="Test",
            description="Test",
            ports=[8080],
            base_image="ubuntu:22.04"
        )
        mock_get_parser.return_value = mock_parser
        
        # Missing shebang
        mock_generator = MagicMock()
        mock_generator.generate.return_value = {
            "docker_compose": "version: '3.8'\nservices:\n  test:\n    image: ubuntu:22.04",
            "dockerfile": "FROM ubuntu:22.04\nCOPY . /app\nEXPOSE 8080\nCMD ['/entrypoint.sh']",
            "entrypoint": "echo 'test'\necho 'no shebang'"
        }
        mock_get_generator.return_value = mock_generator
        
        response = client.post("/generate", json={"prompt": "Create a challenge"})
        
        assert response.status_code == 500
        data = response.json()
        assert data["error"] == "syntax_error"
        assert "entrypoint" in data["details"].lower()
    
    @patch('app.main.get_generator')
    @patch('app.main.get_parser')
    def test_all_files_valid_returns_200(self, mock_get_parser, mock_get_generator):
        """Test that all valid files return 200."""
        mock_parser = MagicMock()
        mock_parser.parse.return_value = ExtractedSpecs(
            challenge_name="Valid Challenge",
            description="A valid challenge",
            ports=[8080],
            base_image="ubuntu:22.04"
        )
        mock_get_parser.return_value = mock_parser
        
        # All valid files
        mock_generator = MagicMock()
        mock_generator.generate.return_value = {
            "docker_compose": "version: '3.8'\nservices:\n  challenge:\n    image: ubuntu:22.04\n    ports:\n      - '8080:8080'",
            "dockerfile": "FROM ubuntu:22.04\nCOPY . /app\nEXPOSE 8080\nCMD ['/entrypoint.sh']",
            "entrypoint": "#!/bin/bash\necho 'Starting challenge'\nexec \"$@\""
        }
        mock_get_generator.return_value = mock_generator
        
        response = client.post("/generate", json={"prompt": "Create a valid challenge"})
        
        assert response.status_code == 200
        data = response.json()
        assert "docker_compose" in data
        assert "dockerfile" in data
        assert "entrypoint" in data


class TestGenerateEndpointErrorHandling:
    """Tests for error handling in the generate endpoint."""
    
    @patch('app.main.get_generator')
    @patch('app.main.get_parser')
    def test_parser_exception_returns_500(self, mock_get_parser, mock_get_generator):
        """Test that parser exception returns 500 generation error."""
        mock_parser = MagicMock()
        mock_parser.parse.side_effect = ValueError("Failed to parse prompt")
        mock_get_parser.return_value = mock_parser
        
        response = client.post("/generate", json={"prompt": "Create a challenge"})
        
        assert response.status_code == 500
        data = response.json()
        assert data["error"] == "generation_error"
    
    @patch('app.main.get_generator')
    @patch('app.main.get_parser')
    def test_generator_exception_returns_500(self, mock_get_parser, mock_get_generator):
        """Test that generator exception returns 500 generation error."""
        mock_parser = MagicMock()
        mock_parser.parse.return_value = ExtractedSpecs(
            challenge_name="Test",
            description="Test",
            ports=[8080],
            base_image="ubuntu:22.04"
        )
        mock_get_parser.return_value = mock_parser
        
        mock_generator = MagicMock()
        mock_generator.generate.side_effect = ValueError("Failed to generate files")
        mock_get_generator.return_value = mock_generator
        
        response = client.post("/generate", json={"prompt": "Create a challenge"})
        
        assert response.status_code == 500
        data = response.json()
        assert data["error"] == "generation_error"

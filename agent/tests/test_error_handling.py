"""Tests for error handling and logging in the CTF Challenge Generator."""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
import os
import sys
import logging
import json
from io import StringIO

# Add parent directory to path to import app
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

# Set a dummy API key for testing
os.environ['OPENROUTER_API_KEY'] = 'test-key-12345'

from app.main import app, logger
from app.models import ExtractedSpecs

client = TestClient(app)


class TestEmptyPromptValidation:
    """Tests for empty prompt validation (HTTP 400)."""
    
    def test_empty_string_prompt_returns_400(self):
        """Test that empty string prompt returns 400 validation error."""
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
    
    def test_tab_only_prompt_returns_400(self):
        """Test that tab-only prompt returns 400 validation error."""
        response = client.post("/generate", json={"prompt": "\t\t\t"})
        assert response.status_code == 400
        data = response.json()
        assert data["error"] == "validation_error"
    
    def test_newline_only_prompt_returns_400(self):
        """Test that newline-only prompt returns 400 validation error."""
        response = client.post("/generate", json={"prompt": "\n\n\n"})
        assert response.status_code == 400
        data = response.json()
        assert data["error"] == "validation_error"


class TestLangChainFailures:
    """Tests for LangChain failures (HTTP 500)."""
    
    @patch('app.main.get_parser')
    def test_parser_exception_returns_500_generation_error(self, mock_get_parser):
        """Test that parser exception returns 500 generation error."""
        mock_parser = MagicMock()
        mock_parser.parse.side_effect = ValueError("Failed to parse prompt")
        mock_get_parser.return_value = mock_parser
        
        response = client.post("/generate", json={"prompt": "Create a challenge"})
        
        assert response.status_code == 500
        data = response.json()
        assert data["error"] == "generation_error"
        assert "details" in data
    
    @patch('app.main.get_generator')
    @patch('app.main.get_parser')
    def test_generator_exception_returns_500_generation_error(self, mock_get_parser, mock_get_generator):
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
        mock_generator.generate.side_effect = RuntimeError("OpenRouter API failure")
        mock_get_generator.return_value = mock_generator
        
        response = client.post("/generate", json={"prompt": "Create a challenge"})
        
        assert response.status_code == 500
        data = response.json()
        assert data["error"] == "generation_error"
    
    @patch('app.main.get_generator')
    @patch('app.main.get_parser')
    def test_timeout_error_returns_500(self, mock_get_parser, mock_get_generator):
        """Test that timeout error returns 500 generation error."""
        mock_parser = MagicMock()
        mock_parser.parse.side_effect = TimeoutError("Request exceeded 30 seconds")
        mock_get_parser.return_value = mock_parser
        
        response = client.post("/generate", json={"prompt": "Create a challenge"})
        
        assert response.status_code == 500
        data = response.json()
        assert data["error"] == "generation_error"
    
    @patch('app.main.get_generator')
    @patch('app.main.get_parser')
    def test_connection_error_returns_500(self, mock_get_parser, mock_get_generator):
        """Test that connection error returns 500 generation error."""
        mock_parser = MagicMock()
        mock_parser.parse.side_effect = ConnectionError("Failed to connect to OpenRouter API")
        mock_get_parser.return_value = mock_parser
        
        response = client.post("/generate", json={"prompt": "Create a challenge"})
        
        assert response.status_code == 500
        data = response.json()
        assert data["error"] == "generation_error"


class TestSyntaxValidationFailures:
    """Tests for syntax validation failures (HTTP 500)."""
    
    @patch('app.main.get_generator')
    @patch('app.main.get_parser')
    def test_invalid_docker_compose_yaml_returns_500(self, mock_get_parser, mock_get_generator):
        """Test that invalid docker-compose.yml YAML syntax returns 500 syntax error."""
        mock_parser = MagicMock()
        mock_parser.parse.return_value = ExtractedSpecs(
            challenge_name="Test",
            description="Test",
            ports=[8080],
            base_image="ubuntu:22.04"
        )
        mock_get_parser.return_value = mock_parser
        
        # Invalid YAML - tab indentation mixed with spaces (YAML error)
        mock_generator = MagicMock()
        mock_generator.generate.return_value = {
            "docker_compose": "version: '3.8'\nservices:\n\ttest: value",  # Tab indentation is invalid in YAML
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
    def test_invalid_dockerfile_missing_from_returns_500(self, mock_get_parser, mock_get_generator):
        """Test that Dockerfile missing FROM instruction returns 500 syntax error."""
        mock_parser = MagicMock()
        mock_parser.parse.return_value = ExtractedSpecs(
            challenge_name="Test",
            description="Test",
            ports=[8080],
            base_image="ubuntu:22.04"
        )
        mock_get_parser.return_value = mock_parser
        
        # Missing FROM instruction
        mock_generator = MagicMock()
        mock_generator.generate.return_value = {
            "docker_compose": "version: '3.8'\nservices:\n  test:\n    image: ubuntu:22.04",
            "dockerfile": "RUN apt-get update\nCOPY . /app\nEXPOSE 8080\nCMD ['/entrypoint.sh']",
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
    def test_invalid_dockerfile_missing_copy_returns_500(self, mock_get_parser, mock_get_generator):
        """Test that Dockerfile missing COPY instruction returns 500 syntax error."""
        mock_parser = MagicMock()
        mock_parser.parse.return_value = ExtractedSpecs(
            challenge_name="Test",
            description="Test",
            ports=[8080],
            base_image="ubuntu:22.04"
        )
        mock_get_parser.return_value = mock_parser
        
        # Missing COPY instruction
        mock_generator = MagicMock()
        mock_generator.generate.return_value = {
            "docker_compose": "version: '3.8'\nservices:\n  test:\n    image: ubuntu:22.04",
            "dockerfile": "FROM ubuntu:22.04\nRUN apt-get update\nEXPOSE 8080\nCMD ['/entrypoint.sh']",
            "entrypoint": "#!/bin/bash\necho 'test'"
        }
        mock_get_generator.return_value = mock_generator
        
        response = client.post("/generate", json={"prompt": "Create a challenge"})
        
        assert response.status_code == 500
        data = response.json()
        assert data["error"] == "syntax_error"
    
    @patch('app.main.get_generator')
    @patch('app.main.get_parser')
    def test_invalid_dockerfile_missing_expose_returns_500(self, mock_get_parser, mock_get_generator):
        """Test that Dockerfile missing EXPOSE instruction returns 500 syntax error."""
        mock_parser = MagicMock()
        mock_parser.parse.return_value = ExtractedSpecs(
            challenge_name="Test",
            description="Test",
            ports=[8080],
            base_image="ubuntu:22.04"
        )
        mock_get_parser.return_value = mock_parser
        
        # Missing EXPOSE instruction
        mock_generator = MagicMock()
        mock_generator.generate.return_value = {
            "docker_compose": "version: '3.8'\nservices:\n  test:\n    image: ubuntu:22.04",
            "dockerfile": "FROM ubuntu:22.04\nCOPY . /app\nRUN apt-get update\nCMD ['/entrypoint.sh']",
            "entrypoint": "#!/bin/bash\necho 'test'"
        }
        mock_get_generator.return_value = mock_generator
        
        response = client.post("/generate", json={"prompt": "Create a challenge"})
        
        assert response.status_code == 500
        data = response.json()
        assert data["error"] == "syntax_error"
    
    @patch('app.main.get_generator')
    @patch('app.main.get_parser')
    def test_invalid_dockerfile_missing_cmd_returns_500(self, mock_get_parser, mock_get_generator):
        """Test that Dockerfile missing CMD/ENTRYPOINT instruction returns 500 syntax error."""
        mock_parser = MagicMock()
        mock_parser.parse.return_value = ExtractedSpecs(
            challenge_name="Test",
            description="Test",
            ports=[8080],
            base_image="ubuntu:22.04"
        )
        mock_get_parser.return_value = mock_parser
        
        # Missing CMD/ENTRYPOINT instruction
        mock_generator = MagicMock()
        mock_generator.generate.return_value = {
            "docker_compose": "version: '3.8'\nservices:\n  test:\n    image: ubuntu:22.04",
            "dockerfile": "FROM ubuntu:22.04\nCOPY . /app\nEXPOSE 8080\nRUN apt-get update",
            "entrypoint": "#!/bin/bash\necho 'test'"
        }
        mock_get_generator.return_value = mock_generator
        
        response = client.post("/generate", json={"prompt": "Create a challenge"})
        
        assert response.status_code == 500
        data = response.json()
        assert data["error"] == "syntax_error"
    
    @patch('app.main.get_generator')
    @patch('app.main.get_parser')
    def test_invalid_entrypoint_missing_shebang_returns_500(self, mock_get_parser, mock_get_generator):
        """Test that entrypoint.sh missing shebang returns 500 syntax error."""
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
    def test_invalid_entrypoint_unmatched_braces_returns_500(self, mock_get_parser, mock_get_generator):
        """Test that entrypoint.sh with unmatched braces returns 500 syntax error."""
        mock_parser = MagicMock()
        mock_parser.parse.return_value = ExtractedSpecs(
            challenge_name="Test",
            description="Test",
            ports=[8080],
            base_image="ubuntu:22.04"
        )
        mock_get_parser.return_value = mock_parser
        
        # Unmatched braces
        mock_generator = MagicMock()
        mock_generator.generate.return_value = {
            "docker_compose": "version: '3.8'\nservices:\n  test:\n    image: ubuntu:22.04",
            "dockerfile": "FROM ubuntu:22.04\nCOPY . /app\nEXPOSE 8080\nCMD ['/entrypoint.sh']",
            "entrypoint": "#!/bin/bash\necho 'test' {\necho 'unmatched'"
        }
        mock_get_generator.return_value = mock_generator
        
        response = client.post("/generate", json={"prompt": "Create a challenge"})
        
        assert response.status_code == 500
        data = response.json()
        assert data["error"] == "syntax_error"


class TestTimeoutErrors:
    """Tests for timeout errors (HTTP 500)."""
    
    @patch('app.main.get_parser')
    def test_parser_timeout_returns_500(self, mock_get_parser):
        """Test that parser timeout returns 500 generation error."""
        mock_parser = MagicMock()
        mock_parser.parse.side_effect = TimeoutError("Request exceeded 30 seconds")
        mock_get_parser.return_value = mock_parser
        
        response = client.post("/generate", json={"prompt": "Create a very complex challenge"})
        
        assert response.status_code == 500
        data = response.json()
        assert data["error"] == "generation_error"
    
    @patch('app.main.get_generator')
    @patch('app.main.get_parser')
    def test_generator_timeout_returns_500(self, mock_get_parser, mock_get_generator):
        """Test that generator timeout returns 500 generation error."""
        mock_parser = MagicMock()
        mock_parser.parse.return_value = ExtractedSpecs(
            challenge_name="Test",
            description="Test",
            ports=[8080],
            base_image="ubuntu:22.04"
        )
        mock_get_parser.return_value = mock_parser
        
        mock_generator = MagicMock()
        mock_generator.generate.side_effect = TimeoutError("Generation exceeded 30 seconds")
        mock_get_generator.return_value = mock_generator
        
        response = client.post("/generate", json={"prompt": "Create a challenge"})
        
        assert response.status_code == 500
        data = response.json()
        assert data["error"] == "generation_error"


class TestErrorLogging:
    """Tests for error logging with timestamp and request details."""
    
    def test_validation_error_is_logged(self, caplog):
        """Test that validation errors are logged with WARNING level."""
        with caplog.at_level(logging.WARNING):
            response = client.post("/generate", json={"prompt": ""})
        
        assert response.status_code == 400
        # Check that a warning was logged
        assert any("Validation error" in record.message for record in caplog.records if record.levelname == "WARNING")
    
    @patch('app.main.get_parser')
    def test_generation_error_is_logged(self, mock_get_parser, caplog):
        """Test that generation errors are logged with ERROR level."""
        mock_parser = MagicMock()
        mock_parser.parse.side_effect = ValueError("Failed to parse")
        mock_get_parser.return_value = mock_parser
        
        with caplog.at_level(logging.ERROR):
            response = client.post("/generate", json={"prompt": "Create a challenge"})
        
        assert response.status_code == 500
        # Check that an error was logged
        assert any("error" in record.message.lower() for record in caplog.records if record.levelname == "ERROR")
    
    @patch('app.main.get_generator')
    @patch('app.main.get_parser')
    def test_syntax_error_is_logged(self, mock_get_parser, mock_get_generator, caplog):
        """Test that syntax errors are logged with ERROR level."""
        mock_parser = MagicMock()
        mock_parser.parse.return_value = ExtractedSpecs(
            challenge_name="Test",
            description="Test",
            ports=[8080],
            base_image="ubuntu:22.04"
        )
        mock_get_parser.return_value = mock_parser
        
        mock_generator = MagicMock()
        mock_generator.generate.return_value = {
            "docker_compose": "version: '3.8'\nservices:\n\ttest: value",  # Tab indentation is invalid in YAML
            "dockerfile": "FROM ubuntu:22.04\nCOPY . /app\nEXPOSE 8080\nCMD ['/entrypoint.sh']",
            "entrypoint": "#!/bin/bash\necho 'test'"
        }
        mock_get_generator.return_value = mock_generator
        
        with caplog.at_level(logging.ERROR):
            response = client.post("/generate", json={"prompt": "Create a challenge"})
        
        assert response.status_code == 500
        # Check that an error was logged
        assert any("validation failed" in record.message.lower() for record in caplog.records if record.levelname == "ERROR")
    
    @patch('app.main.get_generator')
    @patch('app.main.get_parser')
    def test_successful_generation_is_logged(self, mock_get_parser, mock_get_generator, caplog):
        """Test that successful generation is logged with INFO level."""
        mock_parser = MagicMock()
        mock_parser.parse.return_value = ExtractedSpecs(
            challenge_name="Test Challenge",
            description="Test",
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
        
        with caplog.at_level(logging.INFO):
            response = client.post("/generate", json={"prompt": "Create a challenge"})
        
        assert response.status_code == 200
        # Check that info logs were created
        assert any("Generation request received" in record.message for record in caplog.records if record.levelname == "INFO")
        assert any("successfully generated" in record.message.lower() for record in caplog.records if record.levelname == "INFO")
    
    @patch('app.main.get_generator')
    @patch('app.main.get_parser')
    def test_log_includes_request_id(self, mock_get_parser, mock_get_generator, caplog):
        """Test that logs include request ID for traceability."""
        mock_parser = MagicMock()
        mock_parser.parse.return_value = ExtractedSpecs(
            challenge_name="Test",
            description="Test",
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
        
        with caplog.at_level(logging.INFO):
            response = client.post("/generate", json={"prompt": "Create a challenge"})
        
        assert response.status_code == 200
        # Check that logs contain request ID (UUID format)
        log_messages = [record.message for record in caplog.records]
        assert any("[" in msg and "]" in msg for msg in log_messages)  # Request ID in brackets


class TestErrorResponseFormat:
    """Tests for error response format consistency."""
    
    def test_validation_error_response_format(self):
        """Test that validation error response has correct format."""
        response = client.post("/generate", json={"prompt": ""})
        
        assert response.status_code == 400
        data = response.json()
        assert "error" in data
        assert "details" in data
        assert data["error"] == "validation_error"
    
    @patch('app.main.get_parser')
    def test_generation_error_response_format(self, mock_get_parser):
        """Test that generation error response has correct format."""
        mock_parser = MagicMock()
        mock_parser.parse.side_effect = ValueError("Failed")
        mock_get_parser.return_value = mock_parser
        
        response = client.post("/generate", json={"prompt": "Create a challenge"})
        
        assert response.status_code == 500
        data = response.json()
        assert "error" in data
        assert "details" in data
        assert data["error"] == "generation_error"
    
    @patch('app.main.get_generator')
    @patch('app.main.get_parser')
    def test_syntax_error_response_format(self, mock_get_parser, mock_get_generator):
        """Test that syntax error response has correct format."""
        mock_parser = MagicMock()
        mock_parser.parse.return_value = ExtractedSpecs(
            challenge_name="Test",
            description="Test",
            ports=[8080],
            base_image="ubuntu:22.04"
        )
        mock_get_parser.return_value = mock_parser
        
        mock_generator = MagicMock()
        mock_generator.generate.return_value = {
            "docker_compose": "version: '3.8'\nservices:\n\ttest: value",  # Tab indentation is invalid in YAML
            "dockerfile": "FROM ubuntu:22.04\nCOPY . /app\nEXPOSE 8080\nCMD ['/entrypoint.sh']",
            "entrypoint": "#!/bin/bash\necho 'test'"
        }
        mock_get_generator.return_value = mock_generator
        
        response = client.post("/generate", json={"prompt": "Create a challenge"})
        
        assert response.status_code == 500
        data = response.json()
        assert "error" in data
        assert "details" in data
        assert data["error"] == "syntax_error"


class TestNoPartialFilesReturned:
    """Tests to ensure no partial files are returned on error."""
    
    @patch('app.main.get_generator')
    @patch('app.main.get_parser')
    def test_syntax_error_returns_no_files(self, mock_get_parser, mock_get_generator):
        """Test that syntax error response does not include any generated files."""
        mock_parser = MagicMock()
        mock_parser.parse.return_value = ExtractedSpecs(
            challenge_name="Test",
            description="Test",
            ports=[8080],
            base_image="ubuntu:22.04"
        )
        mock_get_parser.return_value = mock_parser
        
        mock_generator = MagicMock()
        mock_generator.generate.return_value = {
            "docker_compose": "version: '3.8'\nservices:\n\ttest: value",  # Tab indentation is invalid in YAML
            "dockerfile": "FROM ubuntu:22.04\nCOPY . /app\nEXPOSE 8080\nCMD ['/entrypoint.sh']",
            "entrypoint": "#!/bin/bash\necho 'test'"
        }
        mock_get_generator.return_value = mock_generator
        
        response = client.post("/generate", json={"prompt": "Create a challenge"})
        
        assert response.status_code == 500
        data = response.json()
        # Ensure no file content is in the error response
        assert "docker_compose" not in data
        assert "dockerfile" not in data
        assert "entrypoint" not in data
    
    @patch('app.main.get_generator')
    @patch('app.main.get_parser')
    def test_generation_error_returns_no_files(self, mock_get_parser, mock_get_generator):
        """Test that generation error response does not include any generated files."""
        mock_parser = MagicMock()
        mock_parser.parse.return_value = ExtractedSpecs(
            challenge_name="Test",
            description="Test",
            ports=[8080],
            base_image="ubuntu:22.04"
        )
        mock_get_parser.return_value = mock_parser
        
        mock_generator = MagicMock()
        mock_generator.generate.side_effect = RuntimeError("Generation failed")
        mock_get_generator.return_value = mock_generator
        
        response = client.post("/generate", json={"prompt": "Create a challenge"})
        
        assert response.status_code == 500
        data = response.json()
        # Ensure no file content is in the error response
        assert "docker_compose" not in data
        assert "dockerfile" not in data
        assert "entrypoint" not in data

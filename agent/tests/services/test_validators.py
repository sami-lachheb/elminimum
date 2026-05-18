"""Tests for the syntax validators module."""

import pytest
import os
import sys
from hypothesis import given, strategies as st, settings

# Add parent directory to path to import app
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app.validators import (
    validate_docker_compose,
    validate_dockerfile,
    validate_entrypoint
)
from app.models import ValidationResult


class TestValidateDockerCompose:
    """Tests for docker-compose.yml validator."""

    def test_valid_docker_compose_minimal(self):
        """Test validation of minimal valid docker-compose.yml."""
        content = """version: '3.8'
services:
  web:
    image: nginx:latest
    ports:
      - "8080:80"
"""
        result = validate_docker_compose(content)
        assert result.is_valid is True
        assert result.error_message is None
        assert result.file_type == "docker-compose"

    def test_valid_docker_compose_with_volumes(self):
        """Test validation of docker-compose with volumes."""
        content = """version: '3.8'
services:
  app:
    image: python:3.9
    volumes:
      - ./app:/app
    ports:
      - "5000:5000"
"""
        result = validate_docker_compose(content)
        assert result.is_valid is True
        assert result.error_message is None

    def test_invalid_yaml_syntax(self):
        """Test validation fails for invalid YAML syntax."""
        content = """version: '3.8'
services:
  web:
    image: nginx:latest
    ports:
      - "8080:80"
  bad indent here
"""
        result = validate_docker_compose(content)
        assert result.is_valid is False
        assert result.error_message is not None
        assert "YAML syntax error" in result.error_message
        assert result.file_type == "docker-compose"

    def test_empty_docker_compose(self):
        """Test validation fails for empty content."""
        result = validate_docker_compose("")
        assert result.is_valid is False
        assert "empty" in result.error_message.lower()

    def test_docker_compose_not_dict(self):
        """Test validation fails when YAML is not a dict."""
        content = "- item1\n- item2\n"
        result = validate_docker_compose(content)
        assert result.is_valid is False
        assert "object" in result.error_message.lower()

    def test_docker_compose_with_comments(self):
        """Test validation succeeds with YAML comments."""
        content = """# Docker Compose configuration
version: '3.8'
# Services definition
services:
  web:
    image: nginx:latest
"""
        result = validate_docker_compose(content)
        assert result.is_valid is True

    @given(st.text(min_size=1, max_size=100))
    @settings(max_examples=50)
    def test_property_docker_compose_returns_validation_result(self, text):
        """
        Property: For any input string, validate_docker_compose returns a ValidationResult
        with is_valid boolean, error_message optional string, and file_type string.
        
        **Validates: Requirements 11.1**
        """
        result = validate_docker_compose(text)
        assert isinstance(result, ValidationResult)
        assert isinstance(result.is_valid, bool)
        assert result.file_type == "docker-compose"
        if not result.is_valid:
            assert result.error_message is not None
        else:
            assert result.error_message is None


class TestValidateDockerfile:
    """Tests for Dockerfile validator."""

    def test_valid_dockerfile_minimal(self):
        """Test validation of minimal valid Dockerfile."""
        content = """FROM ubuntu:22.04
COPY app /app
EXPOSE 8080
CMD ["python", "app.py"]
"""
        result = validate_dockerfile(content)
        assert result.is_valid is True
        assert result.error_message is None
        assert result.file_type == "dockerfile"

    def test_valid_dockerfile_with_entrypoint(self):
        """Test validation of Dockerfile with ENTRYPOINT."""
        content = """FROM python:3.9
RUN pip install flask
COPY . /app
WORKDIR /app
EXPOSE 5000
ENTRYPOINT ["python", "app.py"]
"""
        result = validate_dockerfile(content)
        assert result.is_valid is True

    def test_valid_dockerfile_with_multiple_copy(self):
        """Test validation of Dockerfile with multiple COPY instructions."""
        content = """FROM node:16
COPY package.json /app/
COPY src /app/src
EXPOSE 3000
CMD ["npm", "start"]
"""
        result = validate_dockerfile(content)
        assert result.is_valid is True

    def test_dockerfile_missing_from(self):
        """Test validation fails when FROM is missing."""
        content = """COPY app /app
EXPOSE 8080
CMD ["python", "app.py"]
"""
        result = validate_dockerfile(content)
        assert result.is_valid is False
        assert "FROM" in result.error_message
        assert result.file_type == "dockerfile"

    def test_dockerfile_missing_copy(self):
        """Test validation fails when COPY is missing."""
        content = """FROM ubuntu:22.04
EXPOSE 8080
CMD ["python", "app.py"]
"""
        result = validate_dockerfile(content)
        assert result.is_valid is False
        assert "COPY" in result.error_message

    def test_dockerfile_missing_expose(self):
        """Test validation fails when EXPOSE is missing."""
        content = """FROM ubuntu:22.04
COPY app /app
CMD ["python", "app.py"]
"""
        result = validate_dockerfile(content)
        assert result.is_valid is False
        assert "EXPOSE" in result.error_message

    def test_dockerfile_missing_cmd_and_entrypoint(self):
        """Test validation fails when both CMD and ENTRYPOINT are missing."""
        content = """FROM ubuntu:22.04
COPY app /app
EXPOSE 8080
"""
        result = validate_dockerfile(content)
        assert result.is_valid is False
        assert "CMD or ENTRYPOINT" in result.error_message

    def test_dockerfile_invalid_instruction(self):
        """Test validation fails for invalid instruction."""
        content = """FROM ubuntu:22.04
COPY app /app
EXPOSE 8080
INVALID_INSTRUCTION something
CMD ["python", "app.py"]
"""
        result = validate_dockerfile(content)
        assert result.is_valid is False
        assert "Invalid Dockerfile instruction" in result.error_message

    def test_dockerfile_with_comments(self):
        """Test validation succeeds with comments."""
        content = """# Base image
FROM ubuntu:22.04
# Copy application
COPY app /app
# Expose port
EXPOSE 8080
# Run command
CMD ["python", "app.py"]
"""
        result = validate_dockerfile(content)
        assert result.is_valid is True

    def test_dockerfile_with_empty_lines(self):
        """Test validation succeeds with empty lines."""
        content = """FROM ubuntu:22.04

COPY app /app

EXPOSE 8080

CMD ["python", "app.py"]
"""
        result = validate_dockerfile(content)
        assert result.is_valid is True

    def test_empty_dockerfile(self):
        """Test validation fails for empty Dockerfile."""
        result = validate_dockerfile("")
        assert result.is_valid is False
        assert "empty" in result.error_message.lower()

    def test_dockerfile_case_insensitive(self):
        """Test validation is case-insensitive for instructions."""
        content = """from ubuntu:22.04
copy app /app
expose 8080
cmd ["python", "app.py"]
"""
        result = validate_dockerfile(content)
        assert result.is_valid is True

    @given(st.text(min_size=1, max_size=200))
    @settings(max_examples=50)
    def test_property_dockerfile_returns_validation_result(self, text):
        """
        Property: For any input string, validate_dockerfile returns a ValidationResult
        with is_valid boolean, error_message optional string, and file_type string.
        
        **Validates: Requirements 11.2**
        """
        result = validate_dockerfile(text)
        assert isinstance(result, ValidationResult)
        assert isinstance(result.is_valid, bool)
        assert result.file_type == "dockerfile"
        if not result.is_valid:
            assert result.error_message is not None
        else:
            assert result.error_message is None


class TestValidateEntrypoint:
    """Tests for entrypoint.sh validator."""

    def test_valid_entrypoint_bash(self):
        """Test validation of valid bash entrypoint."""
        content = """#!/bin/bash
echo "Starting application"
python app.py
"""
        result = validate_entrypoint(content)
        assert result.is_valid is True
        assert result.error_message is None
        assert result.file_type == "entrypoint"

    def test_valid_entrypoint_sh(self):
        """Test validation of valid sh entrypoint."""
        content = """#!/bin/sh
echo "Starting service"
exec "$@"
"""
        result = validate_entrypoint(content)
        assert result.is_valid is True

    def test_valid_entrypoint_with_complex_script(self):
        """Test validation of entrypoint with complex shell script."""
        content = """#!/bin/bash
set -e

if [ -z "$DATABASE_URL" ]; then
    echo "DATABASE_URL not set"
    exit 1
fi

echo "Starting application"
exec python app.py
"""
        result = validate_entrypoint(content)
        assert result.is_valid is True

    def test_entrypoint_missing_shebang(self):
        """Test validation fails when shebang is missing."""
        content = """echo "Starting application"
python app.py
"""
        result = validate_entrypoint(content)
        assert result.is_valid is False
        assert "shebang" in result.error_message.lower()
        assert result.file_type == "entrypoint"

    def test_entrypoint_invalid_shebang(self):
        """Test validation fails for invalid shebang."""
        content = """#! invalid shebang format
echo "Starting"
"""
        result = validate_entrypoint(content)
        assert result.is_valid is False
        assert "shebang" in result.error_message.lower()

    def test_entrypoint_unmatched_braces(self):
        """Test validation fails for unmatched braces."""
        content = """#!/bin/bash
if [ -z "$VAR" ]; then
    echo "VAR not set"
fi
func() {
    echo "test"
"""
        result = validate_entrypoint(content)
        assert result.is_valid is False
        assert "brace" in result.error_message.lower() or "unmatched" in result.error_message.lower()

    def test_entrypoint_unmatched_parentheses(self):
        """Test validation fails for unmatched parentheses."""
        content = """#!/bin/bash
result=$(echo "test"
echo $result
"""
        result = validate_entrypoint(content)
        assert result.is_valid is False
        assert "parenthes" in result.error_message.lower()

    def test_entrypoint_unmatched_brackets(self):
        """Test validation fails for unmatched brackets."""
        content = """#!/bin/bash
if [ -z "$VAR"
    echo "empty"
fi
"""
        result = validate_entrypoint(content)
        assert result.is_valid is False
        assert "bracket" in result.error_message.lower()

    def test_entrypoint_with_comments(self):
        """Test validation succeeds with comments."""
        content = """#!/bin/bash
# Start the application
echo "Starting"
# Run the service
python app.py
"""
        result = validate_entrypoint(content)
        assert result.is_valid is True

    def test_entrypoint_with_empty_lines(self):
        """Test validation succeeds with empty lines."""
        content = """#!/bin/bash

echo "Starting"

python app.py

"""
        result = validate_entrypoint(content)
        assert result.is_valid is True

    def test_entrypoint_with_strings_containing_brackets(self):
        """Test validation handles strings with brackets correctly."""
        content = """#!/bin/bash
echo "This is a [test] string"
echo 'Another [test]'
"""
        result = validate_entrypoint(content)
        assert result.is_valid is True

    def test_entrypoint_with_escaped_quotes(self):
        """Test validation handles escaped quotes."""
        content = """#!/bin/bash
echo "String with \\"escaped\\" quotes"
"""
        result = validate_entrypoint(content)
        assert result.is_valid is True

    def test_empty_entrypoint(self):
        """Test validation fails for empty entrypoint."""
        result = validate_entrypoint("")
        assert result.is_valid is False
        assert "empty" in result.error_message.lower()

    def test_entrypoint_python_shebang(self):
        """Test validation succeeds with python shebang."""
        content = """#!/usr/bin/python3
import sys
print("Starting")
"""
        result = validate_entrypoint(content)
        assert result.is_valid is True

    @given(st.text(min_size=1, max_size=200))
    @settings(max_examples=50)
    def test_property_entrypoint_returns_validation_result(self, text):
        """
        Property: For any input string, validate_entrypoint returns a ValidationResult
        with is_valid boolean, error_message optional string, and file_type string.
        
        **Validates: Requirements 11.3**
        """
        result = validate_entrypoint(text)
        assert isinstance(result, ValidationResult)
        assert isinstance(result.is_valid, bool)
        assert result.file_type == "entrypoint"
        if not result.is_valid:
            assert result.error_message is not None
        else:
            assert result.error_message is None

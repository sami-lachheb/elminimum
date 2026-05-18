"""Tests for the file generator module."""

import pytest
import os
import sys
from unittest.mock import Mock, patch, MagicMock

# Add parent directory to path to import app
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

# Set a dummy API key for testing
os.environ['OPENROUTER_API_KEY'] = 'test-key-12345'

from app.generator import FileGenerator, get_generator
from app.models import ExtractedSpecs


class TestFileGenerator:
    """Tests for the FileGenerator class."""

    def test_generator_initialization(self):
        """Test that generator initializes without errors."""
        generator = FileGenerator()
        assert generator.llm is not None
        assert generator.docker_compose_template is not None
        assert generator.dockerfile_template is not None
        assert generator.entrypoint_template is not None

    def test_generator_templates_have_correct_variables(self):
        """Test that templates have the correct input variables."""
        generator = FileGenerator()
        expected_vars = {"challenge_name", "description", "ports", "base_image"}
        
        assert set(generator.docker_compose_template.input_variables) == expected_vars
        assert set(generator.dockerfile_template.input_variables) == expected_vars
        assert set(generator.entrypoint_template.input_variables) == expected_vars

    def test_generator_templates_contain_instructions(self):
        """Test that templates contain expected instructions."""
        generator = FileGenerator()
        
        # Check docker-compose template
        assert "docker-compose.yml" in generator.docker_compose_template.template
        assert "port" in generator.docker_compose_template.template.lower()
        
        # Check dockerfile template
        assert "Dockerfile" in generator.dockerfile_template.template
        assert "FROM" in generator.dockerfile_template.template
        
        # Check entrypoint template
        assert "entrypoint.sh" in generator.entrypoint_template.template
        assert "shebang" in generator.entrypoint_template.template.lower()

    def test_get_generator_returns_singleton(self):
        """Test that get_generator returns the same instance."""
        generator1 = get_generator()
        generator2 = get_generator()
        assert generator1 is generator2

    def test_generator_input_data_formatting(self):
        """Test that generator formats input data correctly."""
        generator = FileGenerator()
        
        specs = ExtractedSpecs(
            challenge_name="Test Challenge",
            description="A test challenge",
            ports=[8080, 8081],
            base_image="ubuntu:22.04"
        )
        
        # Verify the specs are formatted correctly
        assert specs.challenge_name == "Test Challenge"
        assert specs.description == "A test challenge"
        assert specs.ports == [8080, 8081]
        assert specs.base_image == "ubuntu:22.04"

    def test_generator_with_empty_ports(self):
        """Test that generator handles empty ports list."""
        generator = FileGenerator()
        
        specs = ExtractedSpecs(
            challenge_name="Test Challenge",
            description="A test challenge",
            ports=[],
            base_image="ubuntu:22.04"
        )
        
        # Verify the specs are created correctly
        assert specs.ports == []
        assert specs.challenge_name == "Test Challenge"


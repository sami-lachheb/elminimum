"""Tests for the prompt parser module."""

import pytest
import os
import sys
from unittest.mock import Mock, patch, MagicMock, PropertyMock

# Add parent directory to path to import app
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

# Set a dummy API key for testing
os.environ['OPENROUTER_API_KEY'] = 'test-key-12345'

from app.parser import PromptParser, get_parser
from app.models import ExtractedSpecs


class TestPromptParser:
    """Tests for the PromptParser class."""

    def test_parser_initialization(self):
        """Test that parser initializes without errors."""
        parser = PromptParser()
        assert parser.llm is not None
        assert parser.prompt_template is not None
        assert parser.output_parser is not None

    @patch('app.parser.ChatOpenAI')
    def test_parser_parse_success(self, mock_chat_openai):
        """Test successful parsing of a prompt."""
        # Mock the LLM response
        mock_response = Mock()
        mock_response.content = '{"challenge_name": "Web Challenge", "description": "A web-based CTF challenge", "ports": [8080], "base_image": "nginx:latest"}'
        
        mock_llm_instance = Mock()
        mock_chat_openai.return_value = mock_llm_instance
        
        parser = PromptParser()
        
        # Create a mock chain that will be returned by the | operator
        mock_chain = Mock()
        mock_chain.invoke = Mock(return_value=mock_response)
        
        # Patch the __or__ method to return our mock chain
        with patch.object(type(parser.prompt_template), '__or__', return_value=mock_chain):
            result = parser.parse("Create a web challenge on port 8080")
        
        assert isinstance(result, ExtractedSpecs)
        assert result.challenge_name == "Web Challenge"
        assert result.ports == [8080]

    @patch('app.parser.ChatOpenAI')
    def test_parser_parse_with_empty_ports(self, mock_chat_openai):
        """Test parsing when no ports are specified."""
        mock_response = Mock()
        mock_response.content = '{"challenge_name": "Test Challenge", "description": "A test challenge", "ports": [], "base_image": "ubuntu:22.04"}'
        
        mock_llm_instance = Mock()
        mock_chat_openai.return_value = mock_llm_instance
        
        parser = PromptParser()
        
        # Create a mock chain
        mock_chain = Mock()
        mock_chain.invoke = Mock(return_value=mock_response)
        
        # Patch the __or__ method
        with patch.object(type(parser.prompt_template), '__or__', return_value=mock_chain):
            result = parser.parse("Create a simple challenge")
        
        assert result.ports == []
        assert result.base_image == "ubuntu:22.04"

    def test_get_parser_returns_singleton(self):
        """Test that get_parser returns the same instance."""
        parser1 = get_parser()
        parser2 = get_parser()
        assert parser1 is parser2

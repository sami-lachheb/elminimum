"""Tests for CTFd API client."""

import pytest
from unittest.mock import Mock, patch
from app.services.ctfd_client import CTFdClient, CTFdAPIError


def test_ctfd_client_initialization():
    """Test CTFd client initialization."""
    client = CTFdClient(
        base_url="http://localhost:8000",
        api_token="test_token"
    )
    
    assert client.base_url == "http://localhost:8000"
    assert client.api_token == "test_token"
    assert client.session.headers['Authorization'] == "Token test_token"
    assert client.session.headers['Content-Type'] == "application/json"


@patch('app.services.ctfd_client.requests.Session')
def test_create_challenge_success(mock_session_class):
    """Test successful challenge creation."""
    # Mock response
    mock_response = Mock()
    mock_response.json.return_value = {
        'success': True,
        'data': {
            'id': 42,
            'name': 'Test Challenge',
            'category': 'web'
        }
    }
    mock_response.raise_for_status = Mock()
    
    # Mock session
    mock_session = Mock()
    mock_session.post.return_value = mock_response
    mock_session_class.return_value = mock_session
    
    # Create client and test
    client = CTFdClient(
        base_url="http://localhost:8000",
        api_token="test_token"
    )
    
    result = client.create_challenge(
        name="Test Challenge",
        description="Test description",
        category="web"
    )
    
    assert result['id'] == 42
    assert result['name'] == 'Test Challenge'
    mock_session.post.assert_called_once()


@patch('app.services.ctfd_client.requests.Session')
def test_create_scenario_metadata_success(mock_session_class):
    """Test successful scenario metadata creation."""
    # Mock response
    mock_response = Mock()
    mock_response.json.return_value = {
        'success': True
    }
    mock_response.raise_for_status = Mock()
    
    # Mock session
    mock_session = Mock()
    mock_session.post.return_value = mock_response
    mock_session_class.return_value = mock_session
    
    # Create client and test
    client = CTFdClient(
        base_url="http://localhost:8000",
        api_token="test_token"
    )
    
    result = client.create_scenario_metadata(
        challenge_id=42,
        difficulty_rating=3,
        estimated_duration=30,
        extended_metadata={
            "source": "ai-generated",
            "generation_id": "test-123"
        }
    )
    
    assert result['success'] is True
    mock_session.post.assert_called_once()


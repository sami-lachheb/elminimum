"""CTFd API client for creating challenges and scenario metadata."""

import logging
import requests
from typing import Dict, Optional, Any
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type,
)

logger = logging.getLogger(__name__)


class CTFdAPIError(Exception):
    """Exception raised for CTFd API errors."""
    pass


class CTFdClient:
    """Client for interacting with CTFd API."""

    def __init__(self, base_url: str, api_token: str, timeout: int = 30):
        """Initialize CTFd API client.
        
        Args:
            base_url: CTFd base URL (e.g., "http://localhost:8000")
            api_token: CTFd API token for authentication
            timeout: Request timeout in seconds
        """
        self.base_url = base_url.rstrip('/')
        self.api_token = api_token
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            'Authorization': f'Token {api_token}',
            'Content-Type': 'application/json'
        })

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type((requests.exceptions.RequestException, CTFdAPIError)),
        reraise=True
    )
    def create_challenge(
        self,
        name: str,
        description: str,
        category: str,
        value: int = 100,
        challenge_type: str = "standard",
        state: str = "visible"
    ) -> Dict[str, Any]:
        """Create a challenge in CTFd.
        
        Args:
            name: Challenge name
            description: Challenge description
            category: Challenge category (web, crypto, pwn, etc.)
            value: Point value (default: 100)
            challenge_type: Challenge type (default: "standard")
            state: Challenge state (default: "visible")
            
        Returns:
            Dict containing challenge data including 'id'
            
        Raises:
            CTFdAPIError: If challenge creation fails
        """
        url = f"{self.base_url}/api/v1/challenges"
        payload = {
            "name": name,
            "description": description,
            "category": category,
            "value": value,
            "type": challenge_type,
            "state": state
        }
        
        try:
            logger.info(f"Creating challenge in CTFd: {name}")
            response = self.session.post(url, json=payload, timeout=self.timeout)
            response.raise_for_status()
            
            data = response.json()
            if not data.get('success'):
                raise CTFdAPIError(f"CTFd API returned success=false: {data}")
            
            challenge_id = data['data']['id']
            logger.info(f"Challenge created successfully: {name} (ID: {challenge_id})")
            return data['data']
            
        except requests.exceptions.HTTPError as e:
            logger.error(f"HTTP error creating challenge: {e.response.status_code} - {e.response.text}")
            raise CTFdAPIError(f"Failed to create challenge: {e.response.text}")
        except requests.exceptions.RequestException as e:
            logger.error(f"Request error creating challenge: {e}")
            raise CTFdAPIError(f"Failed to create challenge: {e}")

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type((requests.exceptions.RequestException, CTFdAPIError)),
        reraise=True
    )
    def create_scenario_metadata(
        self,
        challenge_id: int,
        difficulty_rating: Optional[int] = None,
        estimated_duration: Optional[int] = None,
        extended_metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Create scenario metadata for a challenge.
        
        Args:
            challenge_id: CTFd challenge ID
            difficulty_rating: Difficulty rating (1-5)
            estimated_duration: Estimated duration in minutes
            extended_metadata: Extended metadata dict (must include source="ai-generated")
            
        Returns:
            Dict containing response data
            
        Raises:
            CTFdAPIError: If metadata creation fails
        """
        url = f"{self.base_url}/api/v1/scenario_metadata/challenges/{challenge_id}"
        payload = {}
        
        if difficulty_rating is not None:
            payload['difficulty_rating'] = difficulty_rating
        if estimated_duration is not None:
            payload['estimated_duration'] = estimated_duration
        if extended_metadata is not None:
            payload['extended_metadata'] = extended_metadata
        
        try:
            logger.info(f"Creating scenario metadata for challenge {challenge_id}")
            response = self.session.post(url, json=payload, timeout=self.timeout)
            response.raise_for_status()
            
            data = response.json()
            if not data.get('success'):
                raise CTFdAPIError(f"CTFd API returned success=false: {data}")
            
            logger.info(f"Scenario metadata created successfully for challenge {challenge_id}")
            return data
            
        except requests.exceptions.HTTPError as e:
            logger.error(f"HTTP error creating metadata: {e.response.status_code} - {e.response.text}")
            raise CTFdAPIError(f"Failed to create scenario metadata: {e.response.text}")
        except requests.exceptions.RequestException as e:
            logger.error(f"Request error creating metadata: {e}")
            raise CTFdAPIError(f"Failed to create scenario metadata: {e}")

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type((requests.exceptions.RequestException, CTFdAPIError)),
        reraise=True
    )
    def create_flag(
        self,
        challenge_id: int,
        content: str,
        flag_type: str = "static",
        data: str = ""
    ) -> Dict[str, Any]:
        """Create a flag for a challenge in CTFd.
        
        Args:
            challenge_id: CTFd challenge ID
            content: Flag content (e.g., "FLAG{...}")
            flag_type: Flag type (default: "static")
            data: Flag data (e.g., case sensitivity for static flags)
            
        Returns:
            Dict containing flag data
            
        Raises:
            CTFdAPIError: If flag creation fails
        """
        url = f"{self.base_url}/api/v1/flags"
        payload = {
            "challenge_id": challenge_id,
            "content": content,
            "type": flag_type,
            "data": data
        }
        
        try:
            logger.info(f"Creating flag in CTFd for challenge {challenge_id}")
            response = self.session.post(url, json=payload, timeout=self.timeout)
            response.raise_for_status()
            
            resp_data = response.json()
            if not resp_data.get('success'):
                raise CTFdAPIError(f"CTFd API returned success=false: {resp_data}")
            
            logger.info(f"Flag created successfully for challenge {challenge_id}")
            return resp_data['data']
            
        except requests.exceptions.HTTPError as e:
            logger.error(f"HTTP error creating flag: {e.response.status_code} - {e.response.text}")
            raise CTFdAPIError(f"Failed to create flag: {e.response.text}")
        except requests.exceptions.RequestException as e:
            logger.error(f"Request error creating flag: {e}")
            raise CTFdAPIError(f"Failed to create flag: {e}")

    def close(self):
        """Close the HTTP session."""
        self.session.close()


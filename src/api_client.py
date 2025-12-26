"""
Formbricks API Client
Handles all interactions with the Formbricks Management and Client APIs.
"""

import requests
import json
import time
from typing import Dict, List, Optional, Any
from urllib.parse import urljoin
import click

from config import FORMBRICKS_URL, FORMBRICKS_API_KEY, API_TIMEOUT, API_RETRIES
from logger import get_logger

logger = get_logger("api_client")


class FormbricksAPIClient:
    """Client for interacting with Formbricks APIs."""
    
    def __init__(self, api_url: str = FORMBRICKS_URL, api_key: str = FORMBRICKS_API_KEY):
        self.base_url = api_url
        self.api_key = api_key
        self.session = requests.Session()
        self.session.timeout = API_TIMEOUT
    
    def _request(
        self,
        method: str,
        endpoint: str,
        data: Optional[Dict] = None,
        json_data: Optional[Dict] = None,
        headers: Optional[Dict] = None,
        retry_count: int = 0
    ) -> Dict[str, Any]:
        """Make a request to the Formbricks API with retry logic."""
        
        url = urljoin(self.base_url, endpoint)
        
        # Prepare headers
        req_headers = headers or {}
        if self.api_key and "Authorization" not in req_headers:
            req_headers["Authorization"] = f"Bearer {self.api_key}"
        req_headers["Content-Type"] = "application/json"
        
        try:
            if method.upper() == "GET":
                response = self.session.get(url, headers=req_headers, timeout=API_TIMEOUT)
            elif method.upper() == "POST":
                response = self.session.post(
                    url,
                    headers=req_headers,
                    data=data,
                    json=json_data,
                    timeout=API_TIMEOUT
                )
            elif method.upper() == "PUT":
                response = self.session.put(
                    url,
                    headers=req_headers,
                    data=data,
                    json=json_data,
                    timeout=API_TIMEOUT
                )
            elif method.upper() == "DELETE":
                response = self.session.delete(url, headers=req_headers, timeout=API_TIMEOUT)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")
            
            # Handle different response codes
            if response.status_code in [200, 201, 204]:
                if response.text:
                    try:
                        return response.json()
                    except json.JSONDecodeError:
                        return {"status": "success", "code": response.status_code}
                else:
                    return {"status": "success", "code": response.status_code}
            
            elif response.status_code == 400:
                error_msg = response.text
                logger.error(f"Bad request: {error_msg}")
                raise ValueError(f"Bad request: {error_msg}")
            
            elif response.status_code == 401:
                raise PermissionError("Unauthorized - Invalid API key or credentials")
            
            elif response.status_code == 404:
                raise ValueError(f"Not found: {url}")
            
            elif response.status_code == 429:  # Rate limit
                if retry_count < API_RETRIES:
                    wait_time = 2 ** retry_count  # Exponential backoff
                    logger.warning(f"Rate limited, waiting {wait_time}s before retry...")
                    time.sleep(wait_time)
                    return self._request(method, endpoint, data, json_data, headers, retry_count + 1)
                else:
                    raise RuntimeError("Rate limit exceeded, max retries reached")
            
            elif response.status_code >= 500:
                if retry_count < API_RETRIES:
                    wait_time = 2 ** retry_count
                    logger.warning(f"Server error, waiting {wait_time}s before retry...")
                    time.sleep(wait_time)
                    return self._request(method, endpoint, data, json_data, headers, retry_count + 1)
                else:
                    raise RuntimeError(f"Server error: {response.status_code} - {response.text}")
            
            else:
                raise RuntimeError(f"Request failed: {response.status_code} - {response.text}")
        
        except requests.Timeout:
            if retry_count < API_RETRIES:
                logger.warning(f"Request timeout, retrying... (attempt {retry_count + 1})")
                time.sleep(2 ** retry_count)
                return self._request(method, endpoint, data, json_data, headers, retry_count + 1)
            else:
                raise RuntimeError("Request timeout after max retries")
        
        except requests.ConnectionError as e:
            if retry_count < API_RETRIES:
                logger.warning(f"Connection error, retrying... (attempt {retry_count + 1})")
                time.sleep(2 ** retry_count)
                return self._request(method, endpoint, data, json_data, headers, retry_count + 1)
            else:
                raise RuntimeError(f"Connection error: {str(e)}")
    
    # ===== Management API Methods =====
    
    def get_environment(self) -> Dict[str, Any]:
        """Get the current environment information."""
        return self._request("GET", "/api/v1/management/me/environments")
    
    def create_survey(self, environment_id: str, survey_data: Dict) -> Dict[str, Any]:
        """Create a new survey."""
        endpoint = f"/api/v1/management/environments/{environment_id}/surveys"
        return self._request("POST", endpoint, json_data=survey_data)
    
    def get_surveys(self, environment_id: str) -> List[Dict]:
        """Get all surveys for an environment."""
        endpoint = f"/api/v1/management/environments/{environment_id}/surveys"
        response = self._request("GET", endpoint)
        return response if isinstance(response, list) else response.get("data", [])
    
    def get_survey(self, environment_id: str, survey_id: str) -> Dict[str, Any]:
        """Get a specific survey."""
        endpoint = f"/api/v1/management/environments/{environment_id}/surveys/{survey_id}"
        return self._request("GET", endpoint)
    
    def update_survey(self, environment_id: str, survey_id: str, survey_data: Dict) -> Dict[str, Any]:
        """Update a survey."""
        endpoint = f"/api/v1/management/environments/{environment_id}/surveys/{survey_id}"
        return self._request("PUT", endpoint, json_data=survey_data)
    
    def delete_survey(self, environment_id: str, survey_id: str) -> Dict[str, Any]:
        """Delete a survey."""
        endpoint = f"/api/v1/management/environments/{environment_id}/surveys/{survey_id}"
        return self._request("DELETE", endpoint)
    
    def create_user(self, environment_id: str, user_data: Dict) -> Dict[str, Any]:
        """Create a new user in an environment."""
        endpoint = f"/api/v1/management/environments/{environment_id}/members"
        return self._request("POST", endpoint, json_data=user_data)
    
    def get_users(self, environment_id: str) -> List[Dict]:
        """Get all users for an environment."""
        endpoint = f"/api/v1/management/environments/{environment_id}/members"
        response = self._request("GET", endpoint)
        return response if isinstance(response, list) else response.get("data", [])
    
    def update_user_role(self, environment_id: str, user_id: str, role: str) -> Dict[str, Any]:
        """Update a user's role."""
        endpoint = f"/api/v1/management/environments/{environment_id}/members/{user_id}"
        return self._request("PUT", endpoint, json_data={"role": role})
    
    # ===== Client API Methods =====
    
    def create_response(
        self,
        survey_id: str,
        response_data: Dict[str, Any],
        api_key: Optional[str] = None
    ) -> Dict[str, Any]:
        """Create a survey response using the Client API."""
        endpoint = f"/api/v1/client/surveys/{survey_id}/responses"
        
        # Client API uses a different authentication method
        headers = {}
        if api_key:
            headers["x-api-key"] = api_key
        
        return self._request("POST", endpoint, json_data=response_data, headers=headers)
    
    def get_survey_public(self, survey_id: str) -> Dict[str, Any]:
        """Get survey details using the public/client API."""
        endpoint = f"/api/v1/client/surveys/{survey_id}"
        return self._request("GET", endpoint)
    
    # ===== Utility Methods =====
    
    def close(self):
        """Close the session."""
        self.session.close()
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()


def get_api_client() -> FormbricksAPIClient:
    """Get an instance of the Formbricks API client."""
    return FormbricksAPIClient()

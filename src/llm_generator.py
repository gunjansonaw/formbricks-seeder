"""
LLM integration for generating realistic survey and user data
Supports OpenAI, Ollama, and other LLM providers.
"""

import json
from typing import Dict, List, Any, Optional
import click

from config import (
    LLM_PROVIDER,
    OPENAI_API_KEY,
    LLM_MODEL,
    OLLAMA_BASE_URL,
    OLLAMA_MODEL,
    LLM_TEMPERATURE,
    LLM_MAX_TOKENS,
)
from logger import get_logger

logger = get_logger("llm_generator")


class LLMGenerator:
    """Generate realistic data using an LLM provider."""
    
    def __init__(self, provider: str = LLM_PROVIDER):
        self.provider = provider.lower()
        
        if self.provider == "openai":
            self._init_openai()
        elif self.provider == "ollama":
            self._init_ollama()
        else:
            raise ValueError(f"Unsupported LLM provider: {provider}")
    
    def _init_openai(self):
        """Initialize OpenAI client."""
        try:
            from openai import OpenAI
            
            if not OPENAI_API_KEY:
                raise ValueError("OPENAI_API_KEY environment variable not set")
            
            self.client = OpenAI(api_key=OPENAI_API_KEY)
            logger.info(f"OpenAI client initialized with model: {LLM_MODEL}")
        except ImportError:
            raise ImportError("openai package required. Install with: pip install openai")
    
    def _init_ollama(self):
        """Initialize Ollama client."""
        try:
            import requests
            
            # Test Ollama connection
            response = requests.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=5)
            if response.status_code != 200:
                raise ConnectionError(f"Cannot connect to Ollama at {OLLAMA_BASE_URL}")
            
            self.client = None  # We'll use requests directly for Ollama
            logger.info(f"Ollama client initialized with model: {OLLAMA_MODEL}")
        except ImportError:
            raise ImportError("requests package required. Install with: pip install requests")
        except ConnectionError as e:
            logger.error(f"Ollama connection failed: {e}")
            raise
    
    def generate_survey(self, survey_index: int) -> Dict[str, Any]:
        """Generate a realistic survey structure."""
        prompt = f"""Generate survey #{survey_index} in JSON format with the following structure:
{{
    "name": "survey title",
    "description": "survey description",
    "questions": [
        {{
            "id": "q1",
            "type": "text|multipleChoice|rating|nps|openText",
            "text": "question text",
            "required": true/false,
            "options": ["option1", "option2"] // for multiple choice
        }}
    ],
    "tags": ["tag1", "tag2"],
    "status": "draft" or "inProgress"
}}

Create a realistic survey about customer experience, product feedback, or employee satisfaction.
Make sure each survey is unique and contains 3-5 questions of different types.
Return ONLY the JSON, no additional text."""
        
        return self._call_llm(prompt, "survey")
    
    def generate_user(self, user_index: int) -> Dict[str, Any]:
        """Generate realistic user data."""
        first_names = [
            "Alice", "Bob", "Charlie", "Diana", "Emma", "Frank", "Grace", "Henry",
            "Iris", "Jack", "Karen", "Leo", "Maria", "Noah", "Olivia", "Peter"
        ]
        last_names = [
            "Anderson", "Brown", "Chen", "Davis", "Evans", "Fisher", "Garcia", "Harris",
            "Johnson", "Khan", "Lee", "Martinez", "Nelson", "O'Brien", "Patel", "Quinn"
        ]
        
        first_name = first_names[user_index % len(first_names)]
        last_name = last_names[user_index % len(last_names)]
        
        prompt = f"""Generate user #{user_index} in JSON format with the following structure:
{{
    "email": "email@example.com",
    "name": "{first_name} {last_name}",
    "role": "Owner" or "Manager"
}}

Create a realistic email address for {first_name} {last_name}.
The role should be randomly chosen between "Owner" and "Manager".
Return ONLY the JSON, no additional text."""
        
        return self._call_llm(prompt, "user")
    
    def generate_survey_response(self, survey_structure: Dict) -> Dict[str, Any]:
        """Generate realistic survey response data."""
        questions_summary = json.dumps(survey_structure.get("questions", []), indent=2)
        
        prompt = f"""Generate a survey response in JSON format for the following survey questions:
{questions_summary}

The response should be in this format:
{{
    "data": {{
        "question_id": "answer"
    }},
    "finished": true
}}

Generate realistic answers that would represent a typical respondent.
For multiple choice questions, choose one of the provided options.
For text questions, provide realistic short text answers.
For rating/NPS questions, provide numbers in the valid range.
Return ONLY the JSON, no additional text."""
        
        return self._call_llm(prompt, "response")
    
    def _call_llm(self, prompt: str, data_type: str) -> Dict[str, Any]:
        """Call the LLM and parse the response as JSON."""
        try:
            if self.provider == "openai":
                return self._call_openai(prompt, data_type)
            elif self.provider == "ollama":
                return self._call_ollama(prompt, data_type)
        except Exception as e:
            logger.error(f"Error generating {data_type}: {str(e)}")
            raise
    
    def _call_openai(self, prompt: str, data_type: str) -> Dict[str, Any]:
        """Call OpenAI API."""
        try:
            message = self.client.messages.create(
                model=LLM_MODEL,
                max_tokens=LLM_MAX_TOKENS,
                temperature=LLM_TEMPERATURE,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            )
            
            response_text = message.content[0].text
            
            # Parse JSON from response
            json_data = self._parse_json_response(response_text)
            logger.debug(f"Generated {data_type}: {json.dumps(json_data)[:100]}...")
            return json_data
        
        except Exception as e:
            logger.error(f"OpenAI API error: {str(e)}")
            raise
    
    def _call_ollama(self, prompt: str, data_type: str) -> Dict[str, Any]:
        """Call Ollama API."""
        import requests
        
        try:
            response = requests.post(
                f"{OLLAMA_BASE_URL}/api/generate",
                json={
                    "model": OLLAMA_MODEL,
                    "prompt": prompt,
                    "temperature": LLM_TEMPERATURE,
                    "stream": False
                },
                timeout=120
            )
            
            if response.status_code != 200:
                raise RuntimeError(f"Ollama request failed: {response.text}")
            
            response_data = response.json()
            response_text = response_data.get("response", "")
            
            # Parse JSON from response
            json_data = self._parse_json_response(response_text)
            logger.debug(f"Generated {data_type}: {json.dumps(json_data)[:100]}...")
            return json_data
        
        except Exception as e:
            logger.error(f"Ollama API error: {str(e)}")
            raise
    
    @staticmethod
    def _parse_json_response(text: str) -> Dict[str, Any]:
        """Extract and parse JSON from LLM response."""
        try:
            # Try direct JSON parsing first
            return json.loads(text)
        except json.JSONDecodeError:
            # Try to extract JSON from text
            import re
            
            # Look for JSON block in markdown code fence
            match = re.search(r'```json\s*(.*?)\s*```', text, re.DOTALL)
            if match:
                return json.loads(match.group(1))
            
            # Look for JSON object in curly braces
            match = re.search(r'\{.*\}', text, re.DOTALL)
            if match:
                return json.loads(match.group(0))
            
            raise ValueError(f"Could not parse JSON from response: {text[:200]}")


def generate_all_data(num_surveys: int, num_users: int) -> Dict[str, Any]:
    """Generate all required data using an LLM."""
    logger.info(f"Generating data using {LLM_PROVIDER} LLM...")
    click.echo(f"Generating realistic data using {LLM_PROVIDER}...")
    
    generator = LLMGenerator()
    
    data = {
        "surveys": [],
        "users": [],
        "responses": []
    }
    
    # Generate surveys
    click.echo(f"Generating {num_surveys} surveys...")
    for i in range(num_surveys):
        try:
            survey = generator.generate_survey(i + 1)
            survey["id"] = f"survey_{i+1}"
            data["surveys"].append(survey)
            click.echo(f"  ✓ Generated survey {i+1}: {survey.get('name', 'Untitled')}")
        except Exception as e:
            logger.error(f"Failed to generate survey {i+1}: {str(e)}")
            click.echo(f"  ✗ Failed to generate survey {i+1}: {str(e)}", err=True)
    
    # Generate users
    click.echo(f"Generating {num_users} users...")
    for i in range(num_users):
        try:
            user = generator.generate_user(i + 1)
            user["id"] = f"user_{i+1}"
            data["users"].append(user)
            click.echo(f"  ✓ Generated user {i+1}: {user.get('name', 'Unknown')}")
        except Exception as e:
            logger.error(f"Failed to generate user {i+1}: {str(e)}")
            click.echo(f"  ✗ Failed to generate user {i+1}: {str(e)}", err=True)
    
    # Generate responses
    click.echo(f"Generating survey responses...")
    for survey in data["surveys"]:
        try:
            response = generator.generate_survey_response(survey)
            response["survey_id"] = survey["id"]
            data["responses"].append(response)
            click.echo(f"  ✓ Generated response for {survey.get('name', 'Untitled')}")
        except Exception as e:
            logger.error(f"Failed to generate response for survey: {str(e)}")
            click.echo(f"  ✗ Failed to generate response: {str(e)}", err=True)
    
    logger.info(f"Data generation complete: {len(data['surveys'])} surveys, {len(data['users'])} users, {len(data['responses'])} responses")
    return data

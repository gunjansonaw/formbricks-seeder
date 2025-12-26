"""
'seed' command - Seed the Formbricks instance with generated data using APIs
"""

import json
import time
import click
from typing import Dict, List, Any, Optional

from api_client import FormbricksAPIClient
from commands.generate import load_generated_data
from docker_manager import is_formbricks_running
from config import FORMBRICKS_URL
from logger import get_logger

logger = get_logger("commands.seed")


def seed_command():
    """Seed the Formbricks instance with generated data."""
    try:
        click.echo(click.style("Seeding Formbricks instance...", fg="cyan", bold=True))
        click.echo()
        
        # Check if Formbricks is running
        if not is_formbricks_running():
            click.echo(click.style(f"✗ Formbricks is not running at {FORMBRICKS_URL}", fg="red"), err=True)
            click.echo("Please run: python main.py formbricks up", err=True)
            raise RuntimeError("Formbricks is not running")
        
        click.echo(click.style("✓ Formbricks is accessible", fg="green"))
        click.echo()
        
        # Load generated data
        click.echo("Loading generated data...")
        generated_data = load_generated_data()
        
        # Initialize API client
        client = FormbricksAPIClient()
        
        try:
            # Get environment
            click.echo("Getting environment information...")
            env_data = client.get_environment()
            
            # Handle different response formats
            if isinstance(env_data, dict):
                if "data" in env_data:
                    environments = env_data["data"]
                    if isinstance(environments, list) and len(environments) > 0:
                        environment_id = environments[0].get("id")
                    else:
                        environment_id = env_data.get("id")
                else:
                    environment_id = env_data.get("id")
            else:
                environment_id = env_data[0].get("id") if isinstance(env_data, list) else None
            
            if not environment_id:
                raise ValueError("Could not determine environment ID")
            
            logger.info(f"Using environment: {environment_id}")
            click.echo(f"✓ Using environment: {environment_id}")
            click.echo()
            
            # Seed surveys and collect their IDs
            click.echo("Creating surveys...")
            survey_id_map = seed_surveys(client, environment_id, generated_data["surveys"])
            
            click.echo()
            
            # Seed users
            click.echo("Creating users...")
            seed_users(client, environment_id, generated_data["users"])
            
            click.echo()
            
            # Seed responses
            click.echo("Creating survey responses...")
            seed_responses(client, survey_id_map, generated_data["responses"])
            
            click.echo()
            click.echo(click.style("✓ Seeding complete!", fg="green", bold=True))
            click.echo()
            click.echo("Summary:")
            click.echo(f"  • Surveys created: {len(survey_id_map)}")
            click.echo(f"  • Users created: {len(generated_data['users'])}")
            click.echo(f"  • Responses created: {len(generated_data['responses'])}")
            click.echo()
            click.echo(f"Access Formbricks at: {FORMBRICKS_URL}")
        
        finally:
            client.close()
    
    except Exception as e:
        logger.error(f"Failed to seed Formbricks: {str(e)}")
        click.echo(click.style(f"✗ Error: {str(e)}", fg="red"), err=True)
        raise


def seed_surveys(
    client: FormbricksAPIClient,
    environment_id: str,
    surveys: List[Dict[str, Any]]
) -> Dict[str, str]:
    """Create surveys and return mapping of generated IDs to Formbricks IDs."""
    survey_id_map = {}
    
    for survey_data in surveys:
        try:
            generated_id = survey_data.get("id")
            
            # Prepare survey data for API
            api_survey_data = {
                "name": survey_data.get("name", "Untitled Survey"),
                "description": survey_data.get("description", ""),
                "questions": survey_data.get("questions", []),
                "tags": survey_data.get("tags", []),
                "status": survey_data.get("status", "draft"),
            }
            
            # Create survey
            response = client.create_survey(environment_id, api_survey_data)
            
            # Extract survey ID from response
            survey_id = response.get("id") if isinstance(response, dict) else None
            
            if survey_id:
                survey_id_map[generated_id] = survey_id
                click.echo(f"  ✓ Created survey: {api_survey_data['name']}")
                logger.info(f"Created survey {survey_id}: {api_survey_data['name']}")
            else:
                logger.warning(f"Could not extract survey ID from response: {response}")
                click.echo(f"  ✗ Created survey but could not extract ID: {api_survey_data['name']}")
        
        except Exception as e:
            logger.error(f"Failed to create survey {survey_data.get('name', 'Untitled')}: {str(e)}")
            click.echo(f"  ✗ Failed to create survey: {str(e)}")
    
    return survey_id_map


def seed_users(
    client: FormbricksAPIClient,
    environment_id: str,
    users: List[Dict[str, Any]]
):
    """Create users in the environment."""
    for user_data in users:
        try:
            # Prepare user data for API
            api_user_data = {
                "email": user_data.get("email", ""),
                "name": user_data.get("name", ""),
                "role": user_data.get("role", "Manager"),
            }
            
            # Create user
            response = client.create_user(environment_id, api_user_data)
            
            click.echo(f"  ✓ Created user: {api_user_data['name']} ({api_user_data['role']})")
            logger.info(f"Created user: {api_user_data['name']} with role {api_user_data['role']}")
        
        except Exception as e:
            logger.error(f"Failed to create user {user_data.get('name', 'Unknown')}: {str(e)}")
            click.echo(f"  ✗ Failed to create user {user_data.get('name', 'Unknown')}: {str(e)}")


def seed_responses(
    client: FormbricksAPIClient,
    survey_id_map: Dict[str, str],
    responses: List[Dict[str, Any]]
):
    """Create survey responses using the Client API."""
    for response_data in responses:
        try:
            generated_survey_id = response_data.get("survey_id")
            formbricks_survey_id = survey_id_map.get(generated_survey_id)
            
            if not formbricks_survey_id:
                logger.warning(f"Could not find Formbricks survey ID for {generated_survey_id}")
                continue
            
            # Prepare response data
            api_response_data = {
                "data": response_data.get("data", {}),
                "finished": response_data.get("finished", True),
            }
            
            # Create response using Client API
            response = client.create_response(formbricks_survey_id, api_response_data)
            
            click.echo(f"  ✓ Created response for survey {formbricks_survey_id}")
            logger.info(f"Created response for survey {formbricks_survey_id}")
        
        except Exception as e:
            logger.error(f"Failed to create response: {str(e)}")
            click.echo(f"  ✗ Failed to create response: {str(e)}")

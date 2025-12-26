"""
'generate' command - Generate realistic data using LLM
"""

import json
import click
from pathlib import Path
from typing import Dict, Any

from config import (
    GENERATED_DATA_FILE,
    NUM_SURVEYS,
    NUM_USERS,
)
from llm_generator import generate_all_data
from logger import get_logger

logger = get_logger("commands.generate")


def generate_command():
    """Generate realistic survey and user data using an LLM."""
    try:
        click.echo(click.style("Generating realistic data...", fg="cyan", bold=True))
        click.echo()
        
        # Generate data
        generated_data = generate_all_data(NUM_SURVEYS, NUM_USERS)
        
        # Save to file
        save_generated_data(generated_data)
        
        click.echo()
        click.echo(click.style("✓ Data generation complete!", fg="green", bold=True))
        click.echo(f"Generated data saved to: {GENERATED_DATA_FILE}")
        click.echo()
        click.echo("Summary:")
        click.echo(f"  • Surveys: {len(generated_data['surveys'])}")
        click.echo(f"  • Users: {len(generated_data['users'])}")
        click.echo(f"  • Responses: {len(generated_data['responses'])}")
        click.echo()
        click.echo("Next step:")
        click.echo("  python main.py formbricks seed")
    
    except Exception as e:
        logger.error(f"Failed to generate data: {str(e)}")
        click.echo(click.style(f"✗ Error: {str(e)}", fg="red"), err=True)
        raise


def save_generated_data(data: Dict[str, Any]):
    """Save generated data to JSON file."""
    # Ensure directory exists
    GENERATED_DATA_FILE.parent.mkdir(exist_ok=True, parents=True)
    
    with open(GENERATED_DATA_FILE, 'w') as f:
        json.dump(data, f, indent=2)
    
    logger.info(f"Generated data saved to {GENERATED_DATA_FILE}")


def load_generated_data() -> Dict[str, Any]:
    """Load previously generated data from JSON file."""
    if not GENERATED_DATA_FILE.exists():
        raise FileNotFoundError(f"Generated data file not found: {GENERATED_DATA_FILE}")
    
    with open(GENERATED_DATA_FILE, 'r') as f:
        data = json.load(f)
    
    logger.info(f"Loaded generated data from {GENERATED_DATA_FILE}")
    return data

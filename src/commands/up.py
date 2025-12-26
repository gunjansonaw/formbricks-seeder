"""
'up' command - Start the local Formbricks instance
"""

import click
from docker_manager import start_docker_compose
from logger import get_logger

logger = get_logger("commands.up")


def up_command():
    """Start the Formbricks instance with Docker Compose."""
    try:
        click.echo(click.style("Starting Formbricks instance...", fg="cyan", bold=True))
        start_docker_compose()
        click.echo(click.style("\n✓ Formbricks is ready!", fg="green", bold=True))
        click.echo("Next steps:")
        click.echo("  1. Generate data: python main.py formbricks generate")
        click.echo("  2. Seed the data: python main.py formbricks seed")
    except Exception as e:
        logger.error(f"Failed to start Formbricks: {str(e)}")
        click.echo(click.style(f"✗ Error: {str(e)}", fg="red"), err=True)
        raise

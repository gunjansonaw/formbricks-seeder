"""
'down' command - Stop the Formbricks instance
"""

import click
from docker_manager import stop_docker_compose
from logger import get_logger

logger = get_logger("commands.down")


def down_command():
    """Stop and clean up the Formbricks instance."""
    try:
        click.echo(click.style("Stopping Formbricks instance...", fg="cyan", bold=True))
        stop_docker_compose()
    except Exception as e:
        logger.error(f"Failed to stop Formbricks: {str(e)}")
        click.echo(click.style(f"✗ Error: {str(e)}", fg="red"), err=True)
        raise

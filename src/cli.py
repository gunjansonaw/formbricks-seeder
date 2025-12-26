"""
Main CLI entry point for Formbricks Seeder
"""

import sys
import click
from pathlib import Path
import os

# Import command modules
from commands.up import up_command
from commands.down import down_command
from commands.generate import generate_command
from commands.seed import seed_command


@click.group()
def cli():
    """Formbricks Seeder - Manage local Formbricks instance and seed with realistic data."""
    pass


@click.group()
def formbricks():
    """Formbricks commands"""
    pass


@formbricks.command('up')
def up():
    """Start the local Formbricks instance with Docker Compose."""
    up_command()


@formbricks.command('down')
def down():
    """Stop and clean up the local Formbricks instance."""
    down_command()


@formbricks.command('generate')
def generate():
    """Generate realistic data using LLM."""
    generate_command()


@formbricks.command('seed')
def seed():
    """Seed the Formbricks instance with generated data using APIs."""
    seed_command()


cli.add_command(formbricks)


def main():
    """Main entry point."""
    try:
        cli()
    except Exception as e:
        click.echo(f"Error: {str(e)}", err=True)
        sys.exit(1)


if __name__ == "__main__":
    main()

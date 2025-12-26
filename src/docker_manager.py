"""
Docker Compose management for Formbricks
"""

import subprocess
import time
import sys
import requests
from pathlib import Path
from typing import Optional
import click

from config import (
    DOCKER_COMPOSE_FILE,
    DOCKER_DIR,
    FORMBRICKS_URL,
    DOCKER_TIMEOUT,
    API_TIMEOUT,
)
from logger import get_logger

logger = get_logger("docker_manager")


def get_docker_compose_content() -> str:
    """
    Generate Docker Compose file content for Formbricks.
    This includes PostgreSQL, Redis, and Formbricks services.
    """
    return """version: '3.8'

services:
  postgres:
    image: postgres:15-alpine
    container_name: formbricks-postgres
    environment:
      POSTGRES_USER: formbricks
      POSTGRES_PASSWORD: formbricks
      POSTGRES_DB: formbricks
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U formbricks"]
      interval: 10s
      timeout: 5s
      retries: 5
    networks:
      - formbricks-network

  redis:
    image: redis:7-alpine
    container_name: formbricks-redis
    ports:
      - "6379:6379"
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 10s
      timeout: 5s
      retries: 5
    networks:
      - formbricks-network

  formbricks:
    image: formbricks/formbricks:latest
    container_name: formbricks-app
    environment:
      DATABASE_URL: postgresql://formbricks:formbricks@postgres:5432/formbricks
      NEXTAUTH_SECRET: your-secret-key-change-this
      NEXTAUTH_URL: http://localhost:3000
      REDIS_URL: redis://redis:6379
      ENCRYPTION_KEY: your-encryption-key-change-this
      NODE_ENV: development
    ports:
      - "3000:3000"
    depends_on:
      postgres:
        condition: service_healthy
      redis:
        condition: service_healthy
    volumes:
      - ./uploads:/app/uploads
    networks:
      - formbricks-network
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:3000/health"]
      interval: 10s
      timeout: 5s
      retries: 5

volumes:
  postgres_data:

networks:
  formbricks-network:
    driver: bridge
"""


def create_docker_compose_file():
    """Create the docker-compose.yml file."""
    DOCKER_DIR.mkdir(exist_ok=True, parents=True)
    
    with open(DOCKER_COMPOSE_FILE, 'w') as f:
        f.write(get_docker_compose_content())
    
    logger.info(f"Docker Compose file created at {DOCKER_COMPOSE_FILE}")


def is_formbricks_running() -> bool:
    """Check if Formbricks is running and accessible."""
    try:
        response = requests.get(f"{FORMBRICKS_URL}/health", timeout=API_TIMEOUT)
        return response.status_code == 200
    except (requests.ConnectionError, requests.Timeout):
        return False


def start_docker_compose():
    """Start the Docker Compose services."""
    logger.info("Starting Docker Compose services...")
    
    try:
        # Create docker-compose file if it doesn't exist
        if not DOCKER_COMPOSE_FILE.exists():
            create_docker_compose_file()
        
        # Start services
        result = subprocess.run(
            ["docker-compose", "up", "-d"],
            cwd=str(DOCKER_DIR),
            capture_output=True,
            text=True,
            timeout=DOCKER_TIMEOUT
        )
        
        if result.returncode != 0:
            logger.error(f"Docker Compose failed: {result.stderr}")
            raise RuntimeError(f"Failed to start Docker Compose: {result.stderr}")
        
        logger.info("Docker Compose services started")
        
        # Wait for Formbricks to be ready
        logger.info("Waiting for Formbricks to be ready...")
        start_time = time.time()
        while time.time() - start_time < DOCKER_TIMEOUT:
            if is_formbricks_running():
                logger.info("✓ Formbricks is ready and accessible")
                click.echo(click.style(f"✓ Formbricks is running at {FORMBRICKS_URL}", fg="green"))
                return True
            
            logger.debug("Waiting for Formbricks to be ready...")
            time.sleep(5)
        
        logger.error("Timeout waiting for Formbricks to be ready")
        raise RuntimeError("Timeout waiting for Formbricks to start")
    
    except subprocess.TimeoutExpired:
        logger.error("Docker Compose command timed out")
        raise RuntimeError("Docker Compose command timed out")
    except Exception as e:
        logger.error(f"Error starting Docker Compose: {str(e)}")
        raise


def stop_docker_compose():
    """Stop the Docker Compose services."""
    logger.info("Stopping Docker Compose services...")
    
    try:
        if not DOCKER_COMPOSE_FILE.exists():
            logger.warning("Docker Compose file not found, nothing to stop")
            return True
        
        result = subprocess.run(
            ["docker-compose", "down", "-v"],
            cwd=str(DOCKER_DIR),
            capture_output=True,
            text=True,
            timeout=DOCKER_TIMEOUT
        )
        
        if result.returncode != 0:
            logger.error(f"Docker Compose down failed: {result.stderr}")
            # Don't raise error, just log it
        
        logger.info("Docker Compose services stopped and cleaned up")
        click.echo(click.style("✓ Formbricks instance stopped and cleaned up", fg="green"))
        return True
    
    except subprocess.TimeoutExpired:
        logger.error("Docker Compose down command timed out")
        raise RuntimeError("Docker Compose down command timed out")
    except Exception as e:
        logger.error(f"Error stopping Docker Compose: {str(e)}")
        raise


def get_container_status() -> dict:
    """Get the status of Docker containers."""
    try:
        result = subprocess.run(
            ["docker", "ps", "-a", "--filter", "name=formbricks", "--format", "{{.Names}},{{.Status}}"],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        status = {}
        for line in result.stdout.strip().split('\n'):
            if line:
                parts = line.rsplit(',', 1)
                if len(parts) == 2:
                    status[parts[0]] = parts[1]
        
        return status
    except Exception as e:
        logger.error(f"Error getting container status: {str(e)}")
        return {}

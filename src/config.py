"""
Configuration management for the Formbricks Seeder
"""

import os
from pathlib import Path
from typing import Optional
import json

# Project root
PROJECT_ROOT = Path(__file__).parent.parent

# Directories
CONFIG_DIR = PROJECT_ROOT / "config"
DATA_DIR = PROJECT_ROOT / "data"
LOGS_DIR = PROJECT_ROOT / "logs"
DOCKER_DIR = PROJECT_ROOT / "docker"

# Create directories if they don't exist
for directory in [CONFIG_DIR, DATA_DIR, LOGS_DIR, DOCKER_DIR]:
    directory.mkdir(exist_ok=True)

# Generated data files
GENERATED_DATA_FILE = DATA_DIR / "generated_data.json"

# Formbricks configuration
FORMBRICKS_HOST = os.getenv("FORMBRICKS_HOST", "localhost")
FORMBRICKS_PORT = int(os.getenv("FORMBRICKS_PORT", "3000"))
FORMBRICKS_URL = f"http://{FORMBRICKS_HOST}:{FORMBRICKS_PORT}"
FORMBRICKS_API_URL = f"{FORMBRICKS_URL}/api"

# API Keys and credentials (set via environment variables)
FORMBRICKS_API_KEY = os.getenv("FORMBRICKS_API_KEY", "")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "openai")  # openai, ollama, etc.
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")

# Docker Compose
DOCKER_COMPOSE_FILE = DOCKER_DIR / "docker-compose.yml"

# Logging
LOG_FILE = LOGS_DIR / "seeder.log"
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

# Data generation parameters
NUM_SURVEYS = 5
NUM_RESPONSES_PER_SURVEY = 1  # Minimum
NUM_USERS = 10
USER_ROLES = ["Manager", "Owner"]  # Available roles

# LLM Parameters
LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4-turbo")  # For OpenAI
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama2")  # For Ollama
LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0.7"))
LLM_MAX_TOKENS = int(os.getenv("LLM_MAX_TOKENS", "2000"))

# Timeouts
DOCKER_TIMEOUT = int(os.getenv("DOCKER_TIMEOUT", "300"))  # 5 minutes
API_TIMEOUT = int(os.getenv("API_TIMEOUT", "30"))  # 30 seconds
API_RETRIES = int(os.getenv("API_RETRIES", "3"))


def load_env_file(env_file: Optional[Path] = None):
    """Load environment variables from .env file if it exists."""
    if env_file is None:
        env_file = PROJECT_ROOT / ".env"
    
    if env_file.exists():
        with open(env_file, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#'):
                    if '=' in line:
                        key, value = line.split('=', 1)
                        os.environ.setdefault(key.strip(), value.strip())


def get_config_summary() -> str:
    """Get a summary of current configuration."""
    return f"""
Formbricks Seeder Configuration:
- Formbricks URL: {FORMBRICKS_URL}
- LLM Provider: {LLM_PROVIDER}
- Surveys to generate: {NUM_SURVEYS}
- Users to generate: {NUM_USERS}
- Responses per survey: {NUM_RESPONSES_PER_SURVEY}
- Data directory: {DATA_DIR}
- Config directory: {CONFIG_DIR}
"""


# Load .env file on import
load_env_file()

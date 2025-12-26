# Formbricks Seeder

A Python CLI application for managing a local Formbricks instance and seeding it with realistic data using LLMs.

## Overview

This project enables you to:
1. **Start** a local Formbricks instance with Docker Compose
2. **Generate** realistic survey and user data using OpenAI or Ollama
3. **Seed** the Formbricks instance with generated data using official APIs
4. **Stop** and clean up the Formbricks instance

## Features

- ✅ Docker Compose setup for local Formbricks + PostgreSQL + Redis
- ✅ LLM integration for realistic data generation (OpenAI, Ollama)
- ✅ API-only seeding (Management API + Client API)
- ✅ Structured data generation with JSON output
- ✅ Comprehensive error handling and retry logic
- ✅ Detailed logging and progress feedback
- ✅ Production-ready code quality

## Requirements

- Python 3.8+
- Docker and Docker Compose
- OpenAI API key (if using OpenAI) OR Ollama running locally (if using Ollama)
- Internet connection for LLM API calls

## Quick Start

**5-minute setup?** See [QUICKSTART.md](QUICKSTART.md)

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/yourusername/formbricks-seeder.git
cd formbricks-seeder
```

### 2. Create a Python virtual environment

```bash
python -m venv venv

# On Windows
venv\Scripts\activate

# On macOS/Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Copy `.env.example` to `.env` and update with your settings:

```bash
cp .env.example .env
```

Edit `.env` and set:
- `FORMBRICKS_API_KEY`: Your Formbricks API key
- `OPENAI_API_KEY`: Your OpenAI API key (for GPT models)
- Or configure Ollama settings if using local LLM

Example:
```env
FORMBRICKS_HOST=localhost
FORMBRICKS_PORT=3000
FORMBRICKS_API_KEY=your-api-key
OPENAI_API_KEY=sk-your-openai-key
LLM_PROVIDER=openai
LLM_MODEL=gpt-4-turbo
```

## Usage

### Command: Start Formbricks (`up`)

Start the local Formbricks instance with Docker Compose:

```bash
python main.py formbricks up
```

This will:
- Create a Docker Compose file with PostgreSQL, Redis, and Formbricks
- Start all services
- Wait for Formbricks to be ready
- Display the access URL

### Command: Generate Data (`generate`)

Generate realistic survey and user data using an LLM:

```bash
python main.py formbricks generate
```

This will:
- Generate 5 unique surveys with questions
- Generate 10 unique users with names and roles
- Generate survey responses for each survey
- Save structured JSON data to `data/generated_data.json`

### Command: Seed Data (`seed`)

Seed the Formbricks instance with generated data using APIs:

```bash
python main.py formbricks seed
```

This will:
- Load previously generated data
- Create surveys in Formbricks
- Create users with Manager/Owner roles
- Create survey responses
- Display statistics

### Command: Stop Formbricks (`down`)

Stop and clean up the Formbricks instance:

```bash
python main.py formbricks down
```

This will:
- Stop all Docker containers
- Remove containers and volumes
- Clean up resources

## Complete Workflow Example

```bash
# 1. Start Formbricks
python main.py formbricks up
# Output: Formbricks is running at http://localhost:3000

# 2. Generate data
python main.py formbricks generate
# Output: Generated 5 surveys, 10 users, 5 responses

# 3. Seed the data
python main.py formbricks seed
# Output: Seeded all data successfully

# 4. Access Formbricks at http://localhost:3000

# 5. When done, stop Formbricks
python main.py formbricks down
```

## Configuration Options

### Environment Variables

All configuration is managed through `.env` file:

```env
# Formbricks Connection
FORMBRICKS_HOST=localhost
FORMBRICKS_PORT=3000
FORMBRICKS_API_KEY=your-api-key

# LLM Provider (openai or ollama)
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-your-key
LLM_MODEL=gpt-4-turbo
LLM_TEMPERATURE=0.7
LLM_MAX_TOKENS=2000

# Ollama Configuration (if using Ollama)
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama2

# Data Generation
NUM_SURVEYS=5
NUM_USERS=10
NUM_RESPONSES_PER_SURVEY=1

# Logging
LOG_LEVEL=INFO

# Timeouts
DOCKER_TIMEOUT=300
API_TIMEOUT=30
API_RETRIES=3
```

## Project Structure

```
formbricks-seeder/
├── main.py                          # Entry point
├── requirements.txt                 # Python dependencies
├── .env.example                     # Environment variables template
├── README.md                        # This file
├── src/
│   ├── __init__.py
│   ├── cli.py                       # CLI command routing
│   ├── config.py                    # Configuration management
│   ├── logger.py                    # Logging setup
│   ├── docker_manager.py            # Docker Compose operations
│   ├── api_client.py                # Formbricks API client
│   ├── llm_generator.py             # LLM data generation
│   └── commands/
│       ├── __init__.py
│       ├── up.py                    # 'up' command implementation
│       ├── down.py                  # 'down' command implementation
│       ├── generate.py              # 'generate' command implementation
│       └── seed.py                  # 'seed' command implementation
├── docker/
│   └── docker-compose.yml           # Generated Docker Compose file
├── data/
│   └── generated_data.json          # Generated survey/user data
├── logs/
│   └── seeder.log                   # Application logs
└── config/
    └── (additional configuration)
```

## Data Generation

### Generated Survey Structure

```json
{
  "id": "survey_1",
  "name": "Customer Satisfaction Survey",
  "description": "A survey about customer experience",
  "questions": [
    {
      "id": "q1",
      "type": "multipleChoice",
      "text": "How satisfied are you?",
      "required": true,
      "options": ["Very Satisfied", "Satisfied", "Neutral", "Dissatisfied"]
    },
    {
      "id": "q2",
      "type": "rating",
      "text": "Rate your experience",
      "required": true
    }
  ],
  "tags": ["customer", "satisfaction"],
  "status": "inProgress"
}
```

### Generated User Structure

```json
{
  "id": "user_1",
  "email": "alice.johnson@example.com",
  "name": "Alice Johnson",
  "role": "Manager"
}
```

### Generated Response Structure

```json
{
  "survey_id": "survey_1",
  "data": {
    "q1": "Very Satisfied",
    "q2": "5"
  },
  "finished": true
}
```

## API Integration

### Management API

Used for:
- Creating surveys
- Creating users
- Managing environment settings

Endpoint: `{FORMBRICKS_URL}/api/v1/management/...`

### Client API

Used for:
- Submitting survey responses
- Accessing public survey data

Endpoint: `{FORMBRICKS_URL}/api/v1/client/...`

## LLM Providers

### OpenAI

For using OpenAI models:

1. Get API key from https://platform.openai.com/api-keys
2. Set in `.env`:
   ```env
   LLM_PROVIDER=openai
   OPENAI_API_KEY=sk-your-key
   LLM_MODEL=gpt-4-turbo
   ```

### Ollama (Local)

For using Ollama locally:

1. Install Ollama from https://ollama.ai
2. Pull a model: `ollama pull llama2`
3. Start Ollama: `ollama serve`
4. Set in `.env`:
   ```env
   LLM_PROVIDER=ollama
   OLLAMA_BASE_URL=http://localhost:11434
   OLLAMA_MODEL=llama2
   ```

## Logging

Logs are written to:
- Console (level: INFO)
- File: `logs/seeder.log` (level: DEBUG)

Change log level in `.env`:
```env
LOG_LEVEL=DEBUG  # Options: DEBUG, INFO, WARNING, ERROR, CRITICAL
```

## Error Handling

The application includes:
- Automatic retry logic with exponential backoff
- Timeout handling
- Connection error recovery
- Detailed error logging
- User-friendly error messages

## Production Considerations

1. **Security**:
   - Never commit `.env` files with real credentials
   - Use secure API key management
   - Rotate API keys regularly

2. **Performance**:
   - Adjust `LLM_MAX_TOKENS` for cost optimization
   - Consider batch processing for large datasets
   - Monitor API rate limits

3. **Data Quality**:
   - Generated data is realistic but random
   - Add manual validation before production use
   - Consider data sanitization for sensitive fields

## Troubleshooting

### Docker not found

```
Error: 'docker' is not recognized
```

Solution: Install Docker Desktop from https://www.docker.com/products/docker-desktop

### OpenAI API key error

```
Error: OPENAI_API_KEY environment variable not set
```

Solution: Check `.env` file and ensure `OPENAI_API_KEY` is set correctly

### Formbricks not responding

```
Error: Formbricks is not running at http://localhost:3000
```

Solution: Check Docker containers: `docker ps` and check logs: `docker logs formbricks-app`

### Rate limit error

The application automatically retries with exponential backoff. Check your LLM quota.

## Code Quality

The project follows:
- PEP 8 style guidelines
- Type hints for better IDE support
- Comprehensive error handling
- Extensive logging for debugging
- Modular architecture for maintainability
- Clean separation of concerns

## Testing

Run the complete workflow:

```bash
python main.py formbricks up
python main.py formbricks generate
python main.py formbricks seed
python main.py formbricks down
```

Check the logs for detailed execution information:

```bash
tail -f logs/seeder.log
```

## API Integration

For detailed information about how the seeder interacts with Formbricks APIs:
- See [API_INTEGRATION.md](API_INTEGRATION.md)

## For Developers

- **Architecture & Design**: See [DEVELOPMENT.md](DEVELOPMENT.md)
- **GitHub Setup**: See [GITHUB_SETUP.md](GITHUB_SETUP.md)
- **Quick Start**: See [QUICKSTART.md](QUICKSTART.md)

## API Integration References

- Formbricks API: https://formbricks.com/docs/overview/introduction
- Formbricks GitHub: https://github.com/formbricks/formbricks

## Contributing

To improve this project:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

MIT License - See LICENSE file for details

## Support

For issues, questions, or suggestions:
- Create an issue on GitHub
- Check existing documentation
- Review logs in `logs/seeder.log`

## Author

Created as part of the Formbricks seeding challenge.

---

**Happy seeding! 🌱**

# Development Guide

## Architecture Overview

The Formbricks Seeder is built with a modular, layered architecture:

```
CLI Layer (cli.py)
    ↓
Commands Layer (commands/*.py)
    ↓
Service Layer (docker_manager.py, api_client.py, llm_generator.py)
    ↓
Configuration Layer (config.py, logger.py)
```

## Module Descriptions

### CLI Module (`cli.py`)
- Entry point for all commands
- Uses Click framework for command parsing
- Routes commands to appropriate handlers

### Command Modules (`commands/`)

#### `up.py`
- Starts the Formbricks instance
- Calls `docker_manager.start_docker_compose()`
- Waits for health check

#### `down.py`
- Stops the Formbricks instance
- Calls `docker_manager.stop_docker_compose()`
- Cleans up volumes

#### `generate.py`
- Generates realistic data using `llm_generator.generate_all_data()`
- Saves output to JSON file
- Provides progress feedback

#### `seed.py`
- Loads generated data
- Uses `FormbricksAPIClient` to create surveys, users, responses
- Maps generated IDs to Formbricks IDs

### Docker Manager (`docker_manager.py`)
- Generates Docker Compose configuration
- Manages container lifecycle
- Health checks and startup verification

### API Client (`api_client.py`)
- Implements Formbricks Management API methods
- Implements Formbricks Client API methods
- Handles authentication and retries
- Parses and validates responses

### LLM Generator (`llm_generator.py`)
- Supports multiple LLM providers (OpenAI, Ollama)
- Generates surveys, users, and responses
- Parses LLM output as JSON
- Error handling for malformed responses

## Key Design Decisions

### 1. Modular Architecture
Each concern is isolated in its own module for testability and maintainability.

### 2. Configuration Management
All configuration is centralized in `config.py` and loaded from `.env` file.

### 3. API-Only Seeding
Uses official APIs instead of direct database manipulation for:
- Portability across deployments
- Respect for data integrity
- Support for authentication mechanisms

### 4. Retry Logic
All API calls include exponential backoff retry logic for:
- Rate limit handling
- Transient error recovery
- Improved reliability

### 5. JSON Data Generation
Generated data is saved as JSON for:
- Reusability without regenerating
- Inspection and validation
- Version control

## Adding New Features

### Adding a New Command

1. Create a new file in `src/commands/new_command.py`:
```python
def new_command():
    """Description of the command."""
    try:
        click.echo("Starting...")
        # Implementation
        click.echo("Done!")
    except Exception as e:
        logger.error(f"Error: {str(e)}")
        raise
```

2. Register in `src/cli.py`:
```python
@formbricks.command('new-command')
def new_cmd():
    """New command description"""
    new_command()
```

### Adding LLM Provider Support

1. Add provider initialization in `LLMGenerator._init_<provider>()`:
```python
def _init_mynewprovider(self):
    """Initialize my new provider."""
    # Initialize client
    self.client = MyProvider()
```

2. Add provider call in `LLMGenerator._call_llm()`:
```python
elif self.provider == "mynewprovider":
    return self._call_mynewprovider(prompt, data_type)
```

3. Implement the call method:
```python
def _call_mynewprovider(self, prompt: str, data_type: str) -> Dict:
    # Implementation
```

### Adding API Endpoints

Add methods to `FormbricksAPIClient`:
```python
def new_endpoint(self, param1: str, data: Dict) -> Dict:
    """Description."""
    endpoint = f"/api/v1/management/endpoint/{param1}"
    return self._request("POST", endpoint, json_data=data)
```

## Testing

### Manual Testing Workflow

```bash
# 1. Start fresh
python main.py formbricks down  # Clean up any existing instance
python main.py formbricks up    # Start new instance

# 2. Monitor startup
docker ps  # Check containers
docker logs formbricks-app -f  # Watch app logs

# 3. Generate data
python main.py formbricks generate

# 4. Inspect generated data
cat data/generated_data.json | python -m json.tool

# 5. Seed data
python main.py formbricks seed

# 6. Verify in Formbricks UI
# Access http://localhost:3000 in browser

# 7. Cleanup
python main.py formbricks down
```

### Debugging Tips

1. **Enable debug logging**:
   ```bash
   LOG_LEVEL=DEBUG python main.py formbricks seed
   ```

2. **Check logs**:
   ```bash
   tail -f logs/seeder.log
   ```

3. **Inspect Docker containers**:
   ```bash
   docker logs formbricks-app
   docker exec -it formbricks-postgres psql -U formbricks -c "SELECT COUNT(*) FROM surveys;"
   ```

4. **Test API connectivity**:
   ```bash
   curl -X GET http://localhost:3000/health
   curl -X GET http://localhost:3000/api/v1/management/me/environments \
     -H "Authorization: Bearer YOUR_API_KEY"
   ```

## Performance Optimization

### LLM Generation
- Adjust `LLM_MAX_TOKENS` to reduce API costs
- Use smaller models for faster generation
- Implement caching for repeated surveys

### API Seeding
- Consider batch endpoints if available
- Adjust `API_TIMEOUT` for slow connections
- Monitor rate limits with `API_RETRIES`

### Docker
- Use lightweight images
- Pre-build images for faster startup
- Use volumes for data persistence

## Common Issues and Solutions

### Issue: JSON parsing errors from LLM

**Cause**: LLM returned malformed JSON

**Solution**: 
- Adjust prompt in `llm_generator.py`
- Use a more capable model
- Implement JSON validation and retry

### Issue: API rate limiting

**Cause**: Too many requests to LLM or Formbricks API

**Solution**:
- Increase `API_RETRIES`
- Reduce `LLM_MAX_TOKENS`
- Add delays between requests

### Issue: Docker containers not starting

**Cause**: Port conflicts, insufficient resources

**Solution**:
- Check `docker ps -a` for existing containers
- Kill conflicting containers
- Check system resources

## Future Enhancements

1. **Batch Operations**: Add bulk upload endpoints
2. **Data Validation**: Add schema validation for generated data
3. **Custom Templates**: Support custom survey templates
4. **Database Inspection**: Read-only database queries for verification
5. **Async Processing**: Use asyncio for parallel API calls
6. **Web UI**: Add simple web interface for command execution
7. **CI/CD Integration**: GitHub Actions for testing
8. **Monitoring**: Prometheus metrics and Grafana dashboard

## Dependencies

### Core
- `click`: Command-line interface
- `requests`: HTTP client
- `python-dotenv`: Environment variable management

### LLM Support
- `openai`: OpenAI API client (optional)
- `requests`: For Ollama integration

### Development (recommended)
- `pytest`: Testing framework
- `black`: Code formatting
- `flake8`: Linting
- `mypy`: Type checking

Install dev dependencies:
```bash
pip install pytest black flake8 mypy
```

## Code Style

Follow PEP 8 with these guidelines:

```python
# Type hints for all functions
def process_data(input_data: Dict[str, Any]) -> List[str]:
    """Process input data.
    
    Args:
        input_data: The input dictionary
        
    Returns:
        List of processed strings
    """
    pass

# Docstrings for all modules, classes, and functions
# Line length: 100 characters maximum
# Use meaningful variable names
# Log at appropriate levels
```

## Version Control

Keep `.env` files out of version control:

```bash
# Add to .gitignore
echo ".env" >> .gitignore
echo "logs/" >> .gitignore
echo "data/generated_data.json" >> .gitignore
```

## Resources

- [Formbricks API Docs](https://formbricks.com/docs/overview/introduction)
- [Click Documentation](https://click.palletsprojects.com/)
- [Requests Documentation](https://requests.readthedocs.io/)
- [OpenAI Python Client](https://github.com/openai/openai-python)
- [Ollama](https://ollama.ai)

---

Happy coding! 🚀

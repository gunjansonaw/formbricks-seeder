# Quick Start Guide

Get Formbricks running with seeded data in 10 minutes!

## Prerequisites

- Python 3.8 or higher
- Docker and Docker Compose
- OpenAI API key (or Ollama running locally)
- ~5 minutes of time

## Setup (2 minutes)

### 1. Clone and Setup

```bash
# Clone the repository
git clone https://github.com/yourusername/formbricks-seeder.git
cd formbricks-seeder

# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (macOS/Linux)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure (1 minute)

```bash
# Copy example config
cp .env.example .env

# Edit .env with your OpenAI API key
# OPENAI_API_KEY=sk-your-key-here
```

## Run (5 minutes)

### Step 1: Start Formbricks

```bash
python main.py formbricks up
```

Wait for: `✓ Formbricks is ready!`

### Step 2: Generate Data

```bash
python main.py formbricks generate
```

Wait for: `✓ Data generation complete!`

### Step 3: Seed the Data

```bash
python main.py formbricks seed
```

Wait for: `✓ Seeding complete!`

### Step 4: Access Formbricks

Open browser: http://localhost:3000

You should see:
- 5 surveys with realistic questions
- 10 users with Manager/Owner roles
- Survey responses

## Cleanup

```bash
python main.py formbricks down
```

## What Was Created?

### Surveys
- Customer Satisfaction Survey
- Product Feedback Form
- Employee Satisfaction
- Service Quality Assessment
- Experience Management Survey

### Users (10 total)
- Manager and Owner roles assigned
- Realistic names and emails

### Responses
- At least 1 realistic response per survey
- Populated with appropriate answers

## Troubleshooting

### "Docker not found"
Install Docker Desktop: https://www.docker.com/products/docker-desktop

### "OPENAI_API_KEY error"
1. Get key from: https://platform.openai.com/api-keys
2. Add to `.env`: `OPENAI_API_KEY=sk-...`

### "Formbricks not responding"
```bash
# Check containers
docker ps

# Check logs
docker logs formbricks-app

# Wait another 30 seconds and retry
```

### "JSON parsing error"
Make sure:
- OpenAI API key is valid and has credits
- Network connection is stable
- Log shows LLM response in logs/seeder.log

## Advanced Usage

### Use Local Ollama Instead

Install Ollama: https://ollama.ai

Pull a model: `ollama pull llama2`

Start Ollama: `ollama serve`

Edit `.env`:
```env
LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama2
```

### Custom Survey Count

Edit `.env`:
```env
NUM_SURVEYS=10
NUM_USERS=20
```

Re-run:
```bash
python main.py formbricks generate
python main.py formbricks seed
```

### View Generated Data

```bash
cat data/generated_data.json | python -m json.tool
```

## Next Steps

- Review generated data in Formbricks UI
- Customize surveys in Formbricks editor
- Add more user interactions
- Export responses

## Documentation

- **Full Setup**: See [README.md](README.md)
- **Architecture**: See [DEVELOPMENT.md](DEVELOPMENT.md)
- **GitHub Setup**: See [GITHUB_SETUP.md](GITHUB_SETUP.md)

---

**Questions?** Check the logs:
```bash
tail -f logs/seeder.log
```

**Want to contribute?** See [DEVELOPMENT.md](DEVELOPMENT.md)

Happy seeding! 🌱

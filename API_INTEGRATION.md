# API Integration Guide

This document explains how the Formbricks Seeder integrates with Formbricks APIs.

## Overview

The seeder uses two main Formbricks APIs:
1. **Management API** - For creating surveys and users
2. **Client API** - For submitting survey responses

## Architecture

```
┌─────────────────────────────────────────────────┐
│          Formbricks Seeder (Python CLI)         │
├─────────────────────────────────────────────────┤
│                  API Client Layer                │
│          (api_client.py - FormbricksAPIClient)   │
├─────────────────────────────────────────────────┤
│  Management API      │          Client API       │
│  (Surveys/Users)     │     (Responses)           │
├─────────────────────────────────────────────────┤
│        Formbricks Instance (Docker)              │
│   (PostgreSQL + Redis + Formbricks App)          │
└─────────────────────────────────────────────────┘
```

## Management API

### Purpose
Create surveys, users, and manage environment settings.

### Base URL
```
http://localhost:3000/api/v1/management
```

### Authentication
Bearer token in Authorization header:
```
Authorization: Bearer {FORMBRICKS_API_KEY}
```

### Key Endpoints Used

#### Get Environment
Retrieve current environment and user information.

**Endpoint**: `GET /me/environments`

**Response**:
```json
{
  "data": [
    {
      "id": "env_12345...",
      "name": "Default Environment",
      "type": "production"
    }
  ]
}
```

**Code**: `api_client.get_environment()`

---

#### Create Survey
Create a new survey in an environment.

**Endpoint**: `POST /environments/{environmentId}/surveys`

**Request Body**:
```json
{
  "name": "Customer Feedback",
  "description": "Collect customer feedback",
  "questions": [
    {
      "id": "q1",
      "type": "multipleChoice",
      "text": "How satisfied are you?",
      "required": true,
      "options": ["Very Satisfied", "Satisfied", "Neutral"]
    }
  ],
  "tags": ["customer", "feedback"],
  "status": "draft"
}
```

**Response**:
```json
{
  "id": "survey_12345...",
  "name": "Customer Feedback",
  "status": "draft",
  "createdAt": "2024-01-01T00:00:00Z"
}
```

**Code**: `api_client.create_survey(environment_id, survey_data)`

---

#### Get Surveys
Retrieve all surveys in an environment.

**Endpoint**: `GET /environments/{environmentId}/surveys`

**Response**:
```json
{
  "data": [
    {
      "id": "survey_12345...",
      "name": "Customer Feedback",
      "status": "draft"
    }
  ]
}
```

**Code**: `api_client.get_surveys(environment_id)`

---

#### Create User
Add a user to an environment with specific role.

**Endpoint**: `POST /environments/{environmentId}/members`

**Request Body**:
```json
{
  "email": "user@example.com",
  "name": "John Doe",
  "role": "Manager"
}
```

**Response**:
```json
{
  "id": "user_12345...",
  "email": "user@example.com",
  "name": "John Doe",
  "role": "Manager"
}
```

**Code**: `api_client.create_user(environment_id, user_data)`

---

#### Update User Role
Change a user's role in the environment.

**Endpoint**: `PUT /environments/{environmentId}/members/{userId}`

**Request Body**:
```json
{
  "role": "Owner"
}
```

**Code**: `api_client.update_user_role(environment_id, user_id, role)`

## Client API

### Purpose
Submit survey responses from respondents.

### Base URL
```
http://localhost:3000/api/v1/client
```

### Authentication
API key in header (for public submissions):
```
x-api-key: {CLIENT_API_KEY}
```

Or public endpoint (no auth required).

### Key Endpoints Used

#### Create Response
Submit a survey response.

**Endpoint**: `POST /surveys/{surveyId}/responses`

**Request Body**:
```json
{
  "data": {
    "q1": "Very Satisfied",
    "q2": "5"
  },
  "finished": true
}
```

**Response**:
```json
{
  "id": "response_12345...",
  "surveyId": "survey_12345...",
  "status": "submitted"
}
```

**Code**: `api_client.create_response(survey_id, response_data)`

---

#### Get Survey (Public)
Retrieve survey details without authentication.

**Endpoint**: `GET /surveys/{surveyId}`

**Response**:
```json
{
  "id": "survey_12345...",
  "name": "Customer Feedback",
  "questions": [...]
}
```

**Code**: `api_client.get_survey_public(survey_id)`

## Implementation Details

### Error Handling

The `FormbricksAPIClient` handles:

1. **Rate Limiting (429)**
   - Exponential backoff retry
   - Max 3 retries by default

2. **Server Errors (5xx)**
   - Automatic retry with backoff
   - Timeout after max retries

3. **Connection Errors**
   - Retry with exponential backoff
   - Helpful error messages

4. **Authentication (401)**
   - Immediate fail with helpful message
   - Check API key validity

5. **Bad Requests (400)**
   - Return error details
   - Log request/response for debugging

### Request/Response Flow

```python
# Simple example
client = FormbricksAPIClient()

# 1. Get environment
env_data = client.get_environment()
environment_id = env_data['data'][0]['id']

# 2. Create survey
survey_response = client.create_survey(environment_id, {
    'name': 'My Survey',
    'questions': [...]
})
survey_id = survey_response['id']

# 3. Create response
client.create_response(survey_id, {
    'data': {'q1': 'answer1'},
    'finished': True
})

client.close()
```

## API Keys and Authentication

### Getting API Key

1. Start Formbricks: `python main.py formbricks up`
2. Go to http://localhost:3000
3. Create account or login
4. Navigate to Settings → API Keys
5. Copy the Management API key
6. Set in `.env`: `FORMBRICKS_API_KEY=...`

### Security Best Practices

✅ **DO**:
- Store keys in `.env` file (not in code)
- Use environment variables
- Rotate keys regularly
- Use different keys for different environments

❌ **DON'T**:
- Commit `.env` files to git
- Hardcode keys in source code
- Share keys publicly
- Use the same key across environments

## Rate Limiting

Formbricks APIs have rate limits. The client handles this with:

```python
# Automatic retry with exponential backoff
# Retry 1: wait 1 second
# Retry 2: wait 2 seconds
# Retry 3: wait 4 seconds
```

Configure in `.env`:
```env
API_RETRIES=3        # Max retries
API_TIMEOUT=30       # Request timeout in seconds
```

## Timeout Handling

Default timeouts:
- API request: 30 seconds
- Docker startup: 300 seconds

Configure in `.env`:
```env
API_TIMEOUT=30
DOCKER_TIMEOUT=300
```

## Data Validation

The seeder validates:
1. Survey structure (required fields)
2. Question types (text, multipleChoice, rating, nps, openText)
3. Response data (matches question types)
4. User roles (Manager, Owner)

## Debugging API Issues

### Enable Debug Logging

```bash
LOG_LEVEL=DEBUG python main.py formbricks seed
```

### Check API Connectivity

```bash
# Test health endpoint
curl http://localhost:3000/health

# Test authentication
curl -H "Authorization: Bearer YOUR_API_KEY" \
  http://localhost:3000/api/v1/management/me/environments
```

### Review Logs

```bash
tail -f logs/seeder.log | grep "api_client"
```

## API Response Examples

### Successful Survey Creation

```json
{
  "id": "survey_clj7hq8jp000108jm8i0v1z1e",
  "name": "Customer Satisfaction Survey",
  "description": "Feedback on your experience",
  "status": "draft",
  "createdAt": "2024-01-01T10:30:00Z",
  "updatedAt": "2024-01-01T10:30:00Z",
  "questions": [
    {
      "id": "q1",
      "type": "multipleChoice",
      "text": "How satisfied are you?",
      "required": true,
      "options": ["Very Satisfied", "Satisfied"]
    }
  ]
}
```

### Successful User Creation

```json
{
  "id": "user_clj7hq8jp000108jm8i0v1z1f",
  "email": "alice@example.com",
  "name": "Alice Johnson",
  "role": "Manager",
  "createdAt": "2024-01-01T10:30:00Z"
}
```

### Successful Response Creation

```json
{
  "id": "response_clj7hq8jp000108jm8i0v1z1g",
  "surveyId": "survey_clj7hq8jp000108jm8i0v1z1e",
  "data": {
    "q1": "Very Satisfied"
  },
  "finished": true,
  "submittedAt": "2024-01-01T10:35:00Z"
}
```

## Formbricks Documentation

For complete API documentation, visit:
https://formbricks.com/docs/overview/introduction

Key sections:
- [API Reference](https://formbricks.com/docs/api-reference)
- [Authentication](https://formbricks.com/docs/authentication)
- [Management API](https://formbricks.com/docs/api/management)
- [Client API](https://formbricks.com/docs/api/client)

## Troubleshooting

### API Key Invalid
```
Error: Unauthorized - Invalid API key or credentials
```
Solution: Verify API key in `.env`

### Survey Not Found
```
Error: Not found: .../surveys/survey_123
```
Solution: Check survey ID is correct in environment

### Response Data Invalid
```
Error: Bad request: Invalid response data
```
Solution: Ensure response matches survey questions

### Rate Limited
```
Error: Rate limit exceeded
```
Solution: Wait or increase `API_RETRIES` in `.env`

## Future Enhancements

- [ ] Batch create surveys
- [ ] Bulk user import
- [ ] Response export
- [ ] Survey analytics
- [ ] Webhook integrations

---

**Questions?** Check [README.md](README.md) or [DEVELOPMENT.md](DEVELOPMENT.md)

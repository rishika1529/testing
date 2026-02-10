
# BFHL API Project

## Endpoints

### POST /bfhl
Handles:
- fibonacci
- prime
- lcm
- hcf
- AI

### GET /health
Health check endpoint.

## Run Locally

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Environment Variables

Set:

OFFICIAL_EMAIL=your_chitkara_email
GEMINI_API_KEY=your_api_key

## Deployment
Deploy using Vercel, Railway, or Render.

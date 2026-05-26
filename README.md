# Smart Factory AI Monitoring System

Small local MVP for a backend-owned smart factory assistant workflow:

1. Product image and metadata input
2. Replaceable defect-detection model service
3. Backend validation, persistence, metrics, and recommendation APIs
4. SQLite-backed inspection history
5. Dashboard views for inspection, monitoring, recommendations, and improvement

## Run

```bash
cp .env.example .env
docker compose up --build
```

Dashboard: `http://localhost:5173`  
Backend health: `http://localhost:8000/health`

## Test

```bash
PYTHONPATH=backend/src pytest backend/tests
npm --prefix dashboard test
```

## Architecture

The dashboard calls only backend-owned API client functions in
`dashboard/src/api/client.ts`. Defect detection and recommendations are wrapped
behind backend service modules so they can later be replaced by independent model
services. Local SQLite and file storage are used for the MVP while keeping
contracts compatible with future production storage and deployment options.

# Analytics Event Processing System

Backend system with three components:

1. **Ingestion API** – Fast FastAPI service that validates and queues events.
2. **Processor Worker** – Background loop that reads queued events and persists them to SQLite.
3. **Reporting API** – FastAPI service that aggregates stored events for analytics reporting.

## Architecture Decision

- **Queue**: Supports three modes:
  - **File-Based Queue (default)**: Uses a JSONL file for cross-process communication - no external dependencies required. Perfect for development and testing without Redis. Events persist to disk.
  - **In-Memory Queue**: Set `ANALYTICS_QUEUE_TYPE=memory`. Uses Python's built-in `queue.Queue` - only works within a single process. Good for testing when running everything in one process.
  - **Redis Queue**: For production, set `ANALYTICS_QUEUE_TYPE=redis`. Redis provides sub-millisecond enqueue/dequeue operations, persistence, and can be hosted locally or managed. Keeps ingestion independent from processing.
  
  Ingestion never waits on the database—events are acknowledged once placed on the queue.
- **Database**: SQLite (can be swapped for Postgres/MySQL by changing `ANALYTICS_DATABASE_URL`).
  Events are stored in an `events` table; reporting queries perform aggregations (counts,
  distinct users, top paths).

## Database Schema

| column     | type      | notes                         |
|------------|-----------|-------------------------------|
| id         | integer   | primary key                   |
| site_id    | text      | indexed                       |
| event_type | text      | required                      |
| path       | text      | required                      |
| user_id    | text      | nullable                      |
| timestamp  | datetime  | stored in UTC                 |

## Setup

1. **Install dependencies**
   ```bash
   cd analytics_service
   python -m venv .venv
   .venv\Scripts\activate  # PowerShell: .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

2. **Queue Configuration (Optional)**
   - **Default (No setup needed)**: Uses file-based queue - works out of the box! No Redis or Docker required.
   - **For Redis (Production)**: 
     - Install Redis (Docker: `docker run -d --name analytics-redis -p 6379:6379 redis:7`)
     - Or install Redis natively on your system
     - Set `ANALYTICS_QUEUE_TYPE=redis` in environment or `.env` file

3. **Environment (optional)**  
   Create `.env` to override defaults:
   ```
   ANALYTICS_QUEUE_TYPE=file  # "file" (default), "memory", or "redis" for production
   ANALYTICS_REDIS_URL=redis://localhost:6379/0  # only needed if queue_type=redis
   ANALYTICS_DATABASE_URL=sqlite:///D:/TY/Api_project/analytics_service/analytics.db
   ANALYTICS_REDIS_QUEUE_KEY=analytics_events
   ```

## Running the Services

Open three terminals (activate the virtualenv in each).

1. **Ingestion API**
   ```bash
   uvicorn analytics_service.ingestion_service:app --reload --port 8001
   ```
2. **Processor Worker**
   ```bash
   python -m analytics_service.processor_service
   ```
3. **Reporting API**
   ```bash
   uvicorn analytics_service.reporting_service:app --reload --port 8002
   ```

## API Usage

### POST /event

**PowerShell:**
```powershell
curl -X POST http://localhost:8001/event `
  -H "Content-Type: application/json" `
  -d '{\"site_id\":\"site-abc-123\",\"event_type\":\"page_view\",\"path\":\"/pricing\",\"user_id\":\"user-xyz-789\",\"timestamp\":\"2025-11-12T19:30:01Z\"}'
```

**Bash/Linux/Mac:**
```bash
curl -X POST http://localhost:8001/event \
  -H "Content-Type: application/json" \
  -d '{"site_id":"site-abc-123","event_type":"page_view","path":"/pricing","user_id":"user-xyz-789","timestamp":"2025-11-12T19:30:01Z"}'
```

Response:
```json
{"status":"accepted"}
```

### GET /stats

**PowerShell:**
```powershell
curl "http://localhost:8002/stats?site_id=site-abc-123&date=2025-11-12"
```

**Bash/Linux/Mac:**
```bash
curl "http://localhost:8002/stats?site_id=site-abc-123&date=2025-11-12"
```
Example response:
```json
{
  "site_id": "site-abc-123",
  "date": "2025-11-12",
  "total_views": 1450,
  "unique_users": 212,
  "top_paths": [
    {"path": "/pricing", "views": 700},
    {"path": "/blog/post-1", "views": 500},
    {"path": "/", "views": 250}
  ]
}
```


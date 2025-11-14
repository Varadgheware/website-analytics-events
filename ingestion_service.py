"""Fast ingestion API for analytics events."""

from fastapi import FastAPI, status

from .common.queue import enqueue_event
from .common.schemas import EventIn


app = FastAPI(title="Analytics Ingestion API")


@app.post("/event", status_code=status.HTTP_202_ACCEPTED)
async def ingest_event(event: EventIn):
    """Validate and enqueue incoming event."""
    enqueue_event(event.dict())
    return {"status": "accepted"}


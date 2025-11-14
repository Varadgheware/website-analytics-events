"""Reporting API exposing aggregated stats."""

from datetime import datetime, timedelta

from fastapi import FastAPI, HTTPException, Query

from .common.database import fetch_stats
from .common.schemas import StatsResponse


app = FastAPI(title="Analytics Reporting API")


@app.get("/stats", response_model=StatsResponse)
def get_stats(site_id: str = Query(...), date: str | None = Query(default=None)):
    """Aggregate stats for a site and optional date."""
    date_filter = None
    parsed_date = None
    if date:
        try:
            parsed_date = datetime.fromisoformat(date).date()
        except ValueError as exc:
            raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD.") from exc
        start = datetime.combine(parsed_date, datetime.min.time())
        end = start + timedelta(days=1)
        date_filter = (start, end)

    stats = fetch_stats(site_id, date_filter=date_filter)
    return StatsResponse(
        site_id=site_id,
        date=parsed_date,
        total_views=stats["total_views"],
        unique_users=stats["unique_users"],
        top_paths=stats["top_paths"],
    )


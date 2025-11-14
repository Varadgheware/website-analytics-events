"""Background worker that consumes events from queue and writes to DB."""

import signal
import sys
from datetime import datetime

from .common.config import get_settings
from .common.database import init_db, Event, get_session
from .common.queue import dequeue_event


settings = get_settings()
running = True


def handle_shutdown(signum, frame):
    global running
    running = False


def process_event(payload: dict) -> None:
    """Persist a single event payload."""
    with get_session() as session:
        event = Event(
            site_id=payload["site_id"],
            event_type=payload["event_type"],
            path=payload["path"],
            user_id=payload.get("user_id"),
            timestamp=datetime.fromisoformat(payload["timestamp"].replace("Z", "+00:00")),
        )
        session.add(event)


def worker_loop():
    """Consume events from queue and persist them."""
    init_db()
    while running:
        event = dequeue_event(block=True, timeout=5)
        if not event:
            continue
        process_event(event)


def main():
    signal.signal(signal.SIGINT, handle_shutdown)
    signal.signal(signal.SIGTERM, handle_shutdown)
    try:
        worker_loop()
    except KeyboardInterrupt:
        pass
    finally:
        sys.exit(0)


if __name__ == "__main__":
    main()


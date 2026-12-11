import time
from collections import defaultdict, deque
from fastapi import HTTPException, Request, status
from app.config.settings import get_settings

_request_log: dict[str, deque[float]] = defaultdict(deque)


def check_rate_limit(request: Request) -> None:
    """Simple in-memory sliding-window rate limiter per client IP."""
    settings = get_settings()
    client_ip = request.client.host if request.client else "unknown"
    now = time.monotonic()
    window = 60.0

    timestamps = _request_log[client_ip]
    while timestamps and now - timestamps[0] > window:
        timestamps.popleft()

    if len(timestamps) >= settings.RATE_LIMIT_PER_MINUTE:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Rate limit exceeded. Please wait a moment before trying again.",
        )
    timestamps.append(now)

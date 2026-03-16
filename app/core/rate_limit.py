from collections import defaultdict, deque
from datetime import datetime, timedelta

from fastapi import HTTPException, Request, status

_REQUEST_LOGS: dict[str, deque[datetime]] = defaultdict(deque)


def simple_rate_limit(request: Request, per_minute: int = 120) -> None:
    ip = request.client.host if request.client else "anonymous"
    now = datetime.utcnow()
    one_minute_ago = now - timedelta(minutes=1)

    window = _REQUEST_LOGS[ip]
    while window and window[0] < one_minute_ago:
        window.popleft()

    if len(window) >= per_minute:
        raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail="Rate limit exceeded")

    window.append(now)

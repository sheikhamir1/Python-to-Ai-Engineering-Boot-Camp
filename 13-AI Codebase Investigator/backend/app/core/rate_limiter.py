import threading
import time
from collections import defaultdict, deque

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse

_RATE_LIMIT_WINDOW = 60
_RATE_LIMIT_MAX = 10
_AI_ENDPOINTS = [
    "/api/v1/projects/{project_id}/chat",
    "/api/v1/projects/{project_id}/search",
    "/api/v1/projects/{project_id}/architecture",
]


def _is_rate_limited_route(route: str) -> bool:
    """Match ``{param}`` path-template segments against a concrete path.

    Matches the templated route itself as well as sub-paths mounted under it
    (e.g. the ``.../chat`` template also matches ``.../chat/stream``), with or
    without a trailing slash.
    """
    segments = [segment for segment in route.split("/") if segment]
    for pattern in _AI_ENDPOINTS:
        pattern_segments = [segment for segment in pattern.split("/") if segment]
        if len(segments) < len(pattern_segments):
            continue
        if all(
            pattern_segment.startswith("{") or pattern_segment == segment
            for pattern_segment, segment in zip(pattern_segments, segments)
        ):
            return True
    return False


class RateLimiterMiddleware(BaseHTTPMiddleware):
    def __init__(self, app: object) -> None:
        super().__init__(app)
        self._requests: dict[str, deque] = defaultdict(deque)
        self._lock = threading.Lock()

    async def dispatch(self, request: Request, call_next):
        route = request.url.path
        if not _is_rate_limited_route(route):
            return await call_next(request)

        key = request.client.host if request.client else "unknown"
        now = time.time()
        with self._lock:
            window = self._requests[key]
            while window and now - window[0] > _RATE_LIMIT_WINDOW:
                window.popleft()
            if len(window) >= _RATE_LIMIT_MAX:
                return JSONResponse(
                    status_code=429,
                    content={"detail": "Rate limit exceeded. Try again later."},
                )
            window.append(now)
        return await call_next(request)

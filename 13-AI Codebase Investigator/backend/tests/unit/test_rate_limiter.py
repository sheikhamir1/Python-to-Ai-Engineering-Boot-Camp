import asyncio
from unittest.mock import MagicMock
from starlette.requests import Request
from starlette.responses import JSONResponse
from app.core.rate_limiter import RateLimiterMiddleware, _RATE_LIMIT_MAX
def _make_request(path: str) -> Request:
    scope = {
        "type": "http",
        "method": "POST",
        "path": path,
        "headers": [],
        "client": ("127.0.0.1", 12345),
        "server": ("testserver", 80),
        "scheme": "http",
        "query_string": b"",
        "root_path": "",
    }
    return Request(scope)
async def _ok_response(request):
    return JSONResponse({"ok": True})
def test_rate_limiter_allows_requests_up_to_limit():
    middleware = RateLimiterMiddleware(app=MagicMock())
    for i in range(_RATE_LIMIT_MAX):
        request = _make_request(f"/api/v1/projects/proj-{i}/search")
        response = asyncio.run(middleware.dispatch(request, _ok_response))
        assert response.status_code == 200
def test_rate_limiter_blocks_excess_requests():
    middleware = RateLimiterMiddleware(app=MagicMock())
    request = _make_request("/api/v1/projects/project-1/search")
    for _ in range(_RATE_LIMIT_MAX):
        asyncio.run(middleware.dispatch(request, _ok_response))
    response = asyncio.run(middleware.dispatch(request, _ok_response))
    assert response.status_code == 429
    import json
    assert json.loads(response.body)["detail"] == "Rate limit exceeded. Try again later."
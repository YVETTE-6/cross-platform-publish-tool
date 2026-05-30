import asyncio
import httpx
from typing import Callable, Any


async def retry_request(
    func: Callable[..., Any],
    max_retries: int = 3,
    delay: float = 1.0,
    backoff: float = 2.0,
    retryable_exceptions: tuple = (httpx.HTTPStatusError, httpx.RequestError),
) -> Any:
    last_exception = None
    for attempt in range(max_retries):
        try:
            return await func()
        except retryable_exceptions as e:
            last_exception = e
            if attempt < max_retries - 1:
                await asyncio.sleep(delay * (backoff ** attempt))
    raise last_exception


async def safe_request(
    client: httpx.AsyncClient,
    method: str,
    url: str,
    max_retries: int = 3,
    **kwargs
) -> httpx.Response:
    async def _do():
        resp = await client.request(method, url, **kwargs)
        resp.raise_for_status()
        return resp
    return await retry_request(_do, max_retries=max_retries)

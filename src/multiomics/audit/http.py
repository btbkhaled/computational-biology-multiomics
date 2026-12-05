"""Small HTTP helpers shared by the Phase 0 audit scripts."""

from __future__ import annotations

from typing import Any

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

USER_AGENT = (
    "computational-biology-multiomics/0.1 "
    "(Phase 0 data audit; contact: bt.khaled@gmail.com)"
)
DEFAULT_TIMEOUT = 60.0


@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=1, max=8),
    reraise=True,
)
def get_text(
    url: str,
    *,
    params: dict[str, Any] | None = None,
    timeout: float = DEFAULT_TIMEOUT,
) -> str:
    """Fetch a URL as text with a bounded retry policy."""
    with httpx.Client(
        follow_redirects=True,
        timeout=timeout,
        headers={"User-Agent": USER_AGENT},
    ) as client:
        response = client.get(url, params=params)
        response.raise_for_status()
        return response.text


@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=1, max=8),
    reraise=True,
)
def get_json(
    url: str,
    *,
    params: dict[str, Any] | None = None,
    timeout: float = DEFAULT_TIMEOUT,
) -> dict[str, Any]:
    """Fetch a URL as JSON with a bounded retry policy."""
    with httpx.Client(
        follow_redirects=True,
        timeout=timeout,
        headers={"User-Agent": USER_AGENT},
    ) as client:
        response = client.get(url, params=params)
        response.raise_for_status()
        payload = response.json()
        if not isinstance(payload, dict):
            raise ValueError(f"Expected a JSON object from {url}")
        return payload


def head_status(url: str, *, timeout: float = DEFAULT_TIMEOUT) -> dict[str, Any]:
    """Return status and content length for a resource without downloading it."""
    with httpx.Client(
        follow_redirects=True,
        timeout=timeout,
        headers={"User-Agent": USER_AGENT},
    ) as client:
        response = client.head(url)
        return {
            "status_code": response.status_code,
            "content_length": response.headers.get("content-length"),
            "content_type": response.headers.get("content-type"),
        }

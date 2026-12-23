"""The ``/healthz`` route both servers expose in HTTP mode."""

import asyncio
import time
from collections.abc import Awaitable, Callable, Mapping

from starlette.requests import Request
from starlette.responses import JSONResponse

Probe = Callable[[], Awaitable[bool]]
Count = Callable[[], Awaitable[int]]
Route = Callable[[Request], Awaitable[JSONResponse]]


def make_healthz(
    probe: Probe,
    key: str,
    *,
    cache_seconds: float = 0.0,
    counts: Mapping[str, Count] | None = None,
) -> Route:
    """A ``/healthz`` route: ``{"server": true, <key>: <probe's answer>}``.

    HTTP mode only (stdio has no routes). It is never behind sign-in, since FastMCP
    does not guard custom routes, so it reveals nothing about the store, no version
    and no configuration: two booleans, and any ``counts``. 503 when the probe says no, so a monitor
    sees it.

    ``probe`` answers whether the store behind the server answers. It must not
    raise for a store that is down; if it does anyway, the answer is no. With
    ``cache_seconds`` above 0 one answer is reused that long, for a probe that is
    costly (one that signs in, say); 0 asks every time.

    ``counts`` adds numbers under names of their own, for a state worth watching that
    isn't an outage (items the store can't read yet, say). They never change the
    status. They are asked for only while the store answers, and one that raises is
    given as null. Anyone who can reach the route reads them, so give only a number
    that says nothing about what the store holds.
    """
    extra = dict(counts or {})
    if {"server", key} & extra.keys():
        raise ValueError("a count can't take the name of one of the route's own fields")
    last_at: float | None = None
    last: tuple[bool, dict[str, int | None]] = (False, {})
    lock = asyncio.Lock()

    async def count(ask_count: Count) -> int | None:
        try:
            return int(await ask_count())
        except Exception:
            return None

    async def ask() -> tuple[bool, dict[str, int | None]]:
        try:
            up = bool(await probe())
        except Exception:
            up = False
        return up, {name: await count(c) if up else None for name, c in extra.items()}

    async def healthz(_request: Request) -> JSONResponse:
        nonlocal last, last_at
        if cache_seconds <= 0:
            up, numbers = await ask()
        else:
            async with lock:
                now = time.monotonic()
                if last_at is None or now - last_at > cache_seconds:
                    last = await ask()
                    last_at = time.monotonic()
                up, numbers = last
        return JSONResponse({"server": True, key: up, **numbers}, status_code=200 if up else 503)

    return healthz

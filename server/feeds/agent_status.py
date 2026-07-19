"""Placeholder agent status — swap for real CI/agent backend later."""
from __future__ import annotations

import time


def build(ctx: dict) -> dict:
    # Later: read Redis / HTTP / files for real agent state
    states = ("idle", "thinking", "done", "fail")
    now = int(ctx.get("now") or time.time())
    state = states[(now // 8) % len(states)]
    detail = {
        "idle": "waiting",
        "thinking": "working",
        "done": "ok",
        "fail": "check logs",
    }[state]

    return {
        "v": 1,
        "poll_ms": 3000,
        "scene": {
            "type": "agent",
            "state": state,
            "detail": detail,
        },
        "meta": {
            "feed": "agent",
            "note": "stub — replace build() with real integration",
        },
    }

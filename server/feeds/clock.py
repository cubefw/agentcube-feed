"""Simple clock using low-level draw commands."""
from __future__ import annotations

import time


def build(ctx: dict) -> dict:
    now = time.localtime(ctx.get("now") or time.time())
    hhmm = time.strftime("%H:%M", now)
    date = time.strftime("%Y-%m-%d", now)
    # rough center for size 4: char 6*4=24 wide, 5 chars -> 120, x=(240-120)/2=60
    return {
        "v": 1,
        "poll_ms": 1000,
        "commands": [
            {"type": "clear", "color": "#0a0a14"},
            {"type": "rect", "x": 0, "y": 0, "w": 240, "h": 36, "color": "#1a1a3e", "fill": True},
            {"type": "text", "x": 8, "y": 10, "text": "CLOCK", "size": 2, "color": "#94a3b8"},
            {"type": "text", "x": 48, "y": 90, "text": hhmm, "size": 5, "color": "#22d3ee"},
            {"type": "text", "x": 50, "y": 160, "text": date, "size": 2, "color": "#c4b5fd"},
        ],
        "meta": {"feed": "clock"},
    }

"""Rotating demo scenes for first bring-up."""
from __future__ import annotations

import time


def build(ctx: dict) -> dict:
    now = int(ctx.get("now") or time.time())
    phase = (now // 5) % 4

    if phase == 0:
        scene = {
            "type": "message",
            "lines": ["AgentCube", "Feed OK"],
            "colors": ["#00ffff", "#a78bfa"],
            "bg": "#0a0a14",
            "size": 2,
        }
    elif phase == 1:
        scene = {
            "type": "status",
            "title": "CUBEFW",
            "subtitle": "demo feed",
            "ok": True,
        }
    elif phase == 2:
        scene = {
            "type": "progress",
            "title": "SYNC",
            "fraction": (now % 10) / 10.0,
            "color": "#22c55e",
        }
    else:
        scene = {
            "type": "agent",
            "state": "thinking",
            "detail": "poll me",
        }

    return {
        "v": 1,
        "poll_ms": 2000,
        "scene": scene,
        "meta": {"feed": "demo", "phase": phase},
    }

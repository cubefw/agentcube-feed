#!/usr/bin/env python3
"""
AgentCube Feed server — cube polls GET /v1/feed and renders JSON scenes.

  python3 server/app.py
  curl -s http://127.0.0.1:8787/v1/feed | jq .
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from server.feeds import demo, clock, agent_status  # noqa: E402

FEEDS = {
    "demo": demo.build,
    "clock": clock.build,
    "agent": agent_status.build,
}

# mutated only at process start via CLI
DEFAULT_FEED = "demo"
_active_default_feed = DEFAULT_FEED


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        sys.stderr.write("%s - %s\n" % (self.address_string(), fmt % args))

    def _json(self, code: int, obj: dict):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _text(self, code: int, text: str, ctype: str = "text/plain; charset=utf-8"):
        body = text.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization, X-AgentCube-Id, X-AgentCube-FW")
        self.end_headers()

    def do_GET(self):
        u = urlparse(self.path)
        path = u.path.rstrip("/") or "/"
        qs = parse_qs(u.query)

        if path in ("/", "/health"):
            return self._json(
                200,
                {
                    "status": "ok",
                    "service": "agentcube-feed",
                    "feeds": list(FEEDS.keys()),
                    "default": _active_default_feed,
                    "ts": int(time.time()),
                },
            )

        if path == "/v1/protocol":
            proto = (ROOT / "PROTOCOL.md").read_text(encoding="utf-8")
            return self._text(200, proto, "text/markdown; charset=utf-8")

        # GET /v1/feed?feed=clock
        # GET /v1/feed/clock
        feed_name = _active_default_feed
        if path == "/v1/feed":
            feed_name = (qs.get("feed") or [_active_default_feed])[0]
        elif path.startswith("/v1/feed/"):
            feed_name = path[len("/v1/feed/") :].split("/")[0] or _active_default_feed
        else:
            return self._json(404, {"error": "not_found", "path": path})

        builder = FEEDS.get(feed_name)
        if not builder:
            return self._json(
                404,
                {"error": "unknown_feed", "feed": feed_name, "available": list(FEEDS.keys())},
            )

        ctx = {
            "query": {k: v[0] if len(v) == 1 else v for k, v in qs.items()},
            "headers": {k: v for k, v in self.headers.items()},
            "path": path,
            "now": time.time(),
        }
        try:
            payload = builder(ctx)
        except Exception as e:
            return self._json(500, {"error": "feed_error", "message": str(e)})

        if not isinstance(payload, dict):
            return self._json(500, {"error": "feed_must_return_object"})
        payload.setdefault("v", 1)
        payload.setdefault("poll_ms", 5000)
        return self._json(200, payload)


def main():
    ap = argparse.ArgumentParser(description="AgentCube feed server")
    ap.add_argument("--host", default="0.0.0.0")
    ap.add_argument("--port", type=int, default=8787)
    ap.add_argument("--default-feed", default=DEFAULT_FEED, choices=sorted(FEEDS.keys()))
    args = ap.parse_args()

    global _active_default_feed
    _active_default_feed = args.default_feed

    httpd = ThreadingHTTPServer((args.host, args.port), Handler)
    print(f"agentcube-feed http://{args.host}:{args.port}/")
    print(f"  feed     http://127.0.0.1:{args.port}/v1/feed")
    print(f"  feeds    {', '.join(FEEDS)}")
    print(f"  default  {_active_default_feed}")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nbye")


if __name__ == "__main__":
    main()

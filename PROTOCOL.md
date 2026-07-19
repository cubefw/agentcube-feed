# AgentCube Feed Protocol (v1)

The cube (firmware) periodically **GETs** a configured URL and applies the response to the display.  
All application logic lives on the server; firmware only: poll → parse → render → sleep `poll_ms`.

## Request (cube → server)

```http
GET /v1/feed HTTP/1.1
Host: example.com
Accept: application/json
User-Agent: AgentCube/0.x
X-AgentCube-Id: <optional device id / MAC hash>
X-AgentCube-FW: <optional firmware version>
```

Query (optional, firmware may add later):

| Param | Meaning |
|-------|---------|
| `id` | device id |
| `w` / `h` | screen size (default 240) |

Server **must not** require interactive login for the feed URL (LAN token in path or static bearer is OK later).

## Response

`Content-Type: application/json`

```json
{
  "v": 1,
  "poll_ms": 5000,
  "scene": { "...": "see below" },
  "commands": [ ],
  "meta": { "name": "optional" }
}
```

| Field | Required | Description |
|-------|----------|-------------|
| `v` | yes | Protocol version (`1`) |
| `poll_ms` | no | Next poll delay (ms). Default firmware fallback e.g. 10000 |
| `scene` | no* | High-level screen (firmware maps to draw ops) |
| `commands` | no* | Low-level draw batch (same idea as `/api/v1/draw/batch`) |
| `meta` | no | Free-form; ignored by firmware |

\* At least one of `scene` or `commands` should be present.  
If **both** are present: apply `commands` **after** `scene` (overlay), or firmware may prefer `commands` only — **v1 rule: if `commands` non-empty, use only `commands`; else use `scene`.**

### Errors

- Non-200 / invalid JSON → firmware keeps last frame (or shows error scene) and retries with backoff.
- Empty body → no redraw, still honor `poll_ms` if JSON parseable.

---

## `scene` types (v1)

### `blank`
```json
{ "type": "blank", "color": "#000000" }
```

### `message`
Centered lines of text.
```json
{
  "type": "message",
  "lines": ["Hello", "AgentCube"],
  "colors": ["#00ffff", "#ffffff"],
  "bg": "#000000",
  "size": 2
}
```

### `status`
Top bar + title + optional subtitle + OK/fail dot.
```json
{
  "type": "status",
  "title": "BUILD",
  "subtitle": "phase 2",
  "ok": true,
  "bg": "#000000"
}
```

### `timer`
Big `MM:SS` (or raw text if `text` set).
```json
{
  "type": "timer",
  "seconds": 125,
  "label": "FOCUS",
  "color": "#00ffff",
  "bg": "#000000"
}
```

### `progress`
Title + bar 0..1.
```json
{
  "type": "progress",
  "title": "OTA",
  "fraction": 0.42,
  "color": "#00ff00",
  "bg": "#000000"
}
```

### `agent`
Simple agent presence.
```json
{
  "type": "agent",
  "state": "thinking",
  "detail": "planning"
}
```
`state`: `idle` | `thinking` | `done` | `fail`

### `raw` (escape hatch)
Same as top-level `commands` only:
```json
{
  "type": "raw",
  "commands": [
    { "type": "clear", "color": "#000000" },
    { "type": "text", "x": 8, "y": 12, "text": "HI", "size": 2, "color": "#ffffff" }
  ]
}
```

---

## `commands` (draw batch)

Compatible with AgentCube / HoloClawd-style primitives:

| type | main fields |
|------|-------------|
| `clear` | `color` |
| `pixel` | `x,y,color` |
| `line` | `x0,y0,x1,y1,color` |
| `rect` | `x,y,w,h,color,fill` |
| `circle` | `x,y,r,color,fill` |
| `triangle` | `x0,y0,x1,y1,x2,y2,color,fill` |
| `ellipse` | `x,y,rx,ry,color,fill` |
| `roundrect` | `x,y,w,h,r,color,fill` |
| `text` | `x,y,text,size,color,bg?,clear?` |

Colors: `#RRGGBB` strings.

---

## Firmware config (sketch)

```json
{
  "feed_url": "http://192.168.1.10:8787/v1/feed",
  "feed_enabled": true,
  "feed_poll_ms_default": 10000
}
```

Cube uses `poll_ms` from response when present.

---

## Design goals

1. **Logic on server** — new dashboards without flashing firmware.  
2. **Small payloads** — scenes preferred; full command lists when needed.  
3. **Stateless GET** — easy cache, CDN, or static file hosting for simple cases.  
4. **Extensible** — unknown `scene.type` → ignore / show “?”; bump `v` for breaking changes.

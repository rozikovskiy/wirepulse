<div align='center'>

# WirePulse

Lightweight HTTP server and handler framework built on top of Python's `socketserver` and `urllib.parse`.

## Features

</div>

- Minimal `BaseHTTPRequestHandler` with automatic parsing of HTTP method, path, query string (`dict[str, list[str]]`), headers, and body (`bytes`).
- Method routing via method names on your handler class (`GET`, `POST`, `PUT`, `DELETE`, `PATCH`, `HEAD`, `OPTIONS`) with automatic `400` and `405` responses.
- Helper `self.response(code, hint, body, headers)` for building raw HTTP responses with automatic `Content-Length`.
- Both single-threaded (`HTTPServer`) and multi-threaded (`ThreadingHTTPServer`) server classes.

<div align='center'>

## Quick Example

</div>

```python
from wirepulse import BaseHTTPRequestHandler, ThreadingHTTPServer


class Handler(BaseHTTPRequestHandler):
    def GET(self, path: str, query: dict[str, list[str]], protocol: str, headers: dict[str, str], body: bytes) -> bytes:
        name = query.get("name", ["world"])[0]
        return self.response(
            200,
            "OK",
            f"Hello, {name}! Path: {path}",
            {"Content-Type": "text/plain; charset=utf-8"},
        )

    def POST(self, path: str, query: dict[str, list[str]], protocol: str, headers: dict[str, str], body: bytes) -> bytes:
        return self.response(
            200,
            "OK",
            body,
            {"Content-Type": "application/octet-stream"},
        )


if __name__ == "__main__":
    ThreadingHTTPServer("127.0.0.1", 8010, Handler)
```

<div align='center'>

## Handler API

### Methods to implement

</div>

Define methods named after uppercase HTTP verbs on your subclass of `BaseHTTPRequestHandler`:

```python
def GET(self, path, query, protocol, headers, body) -> bytes: ...
```

- `path` (`str`): URL path without query string.
- `query` (`dict[str, list[str]]`): Parsed query parameters from `urllib.parse.parse_qs`.
- `protocol` (`str`): Request protocol string from the request line (for example, `HTTP/1.1`).
- `headers` (`dict[str, str]`): Request headers stripped of surrounding whitespace.
- `body` (`bytes`): Request payload read according to `Content-Length` (or `b""`).

Return value must be `bytes` — typically produced by `self.response(...)`.

### `self.response(code=200, hint="OK", body=b"", headers=None) -> bytes`
Formats a complete HTTP response (`self.Protocol` defaults to `"HTTP/1.0"`):
- Converts `str` bodies using `utf-8` (or attempts `bytes(body)` for other types).
- Sets `Content-Length` automatically if not already provided in `headers`.

## Servers

- `HTTPServer(url, port, handler)` — runs `TCPServer` with `serve_forever()` and cleans up with `shutdown()` and `server_close()`.
- `ThreadingHTTPServer(url, port, handler)` — runs `ThreadingTCPServer` for concurrent requests.

`url` accepts either a string (such as `"0.0.0.0"` or `"192.168.11.244"`) or a 4-tuple of integers like `(127, 0, 0, 1)`. `port` is clamped to `0..65535`.

<div align='center'>

## Notes & Limitations

</div>

- Built for local testing, prototyping, and lightweight custom servers rather than high-load production traffic.
- `BaseHTTPServer.__init__` starts `serve_forever()` immediately upon instantiation.

<div align='center'>

## Installing command

`pip install wirepulse`
or
`python -m pip install wirepulse`

</div>

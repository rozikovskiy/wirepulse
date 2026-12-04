<div align='center'>

# WirePulse

Lightweight HTTP server and request handler library built on Python's `socketserver` and `urllib.parse`.

## Features

</div>

- `BaseHTTPRequestHandler` with parsing of HTTP method, path, query string (`dict[str, list[str]]`), protocol version, headers, and body (`bytes`).
- Method dispatch by uppercase HTTP verb (`GET`, `POST`, `PUT`, `DELETE`, `PATCH`, `HEAD`, `OPTIONS`) with automatic `400`, `405`, `413`, and `431` responses.
- `MutableBaseHTTPRequestHandler` for stateful/mutable handler instances in single-threaded `HTTPServer`.
- `self.response(code, hint, body, headers)` helper for serializing raw HTTP responses with automatic `Content-Length`.
- Single-threaded (`HTTPServer`) and multi-threaded (`ThreadingHTTPServer`) server entry points with optional deferred startup (`dontRun`).
- Built-in request size and count limits (`MAX_*` module constants) with clean HTTP error responses instead of unhandled exceptions or dropped requests.

<div align='center'>

## Quick Example

</div>

```python
from wirepulse import BaseHTTPRequestHandler, ThreadingHTTPServer


class Handler(BaseHTTPRequestHandler):
    def GET(
        self,
        path: str,
        query: dict[str, list[str]],
        protocol: str,
        headers: dict[str, str],
        body: bytes,
    ) -> bytes:
        name = query.get("name", ["world"])[0]
        return self.response(
            200,
            "OK",
            f"Hello, {name}. Path: {path}",
            {"Content-Type": "text/plain; charset=utf-8"},
        )

    def POST(
        self,
        path: str,
        query: dict[str, list[str]],
        protocol: str,
        headers: dict[str, str],
        body: bytes,
    ) -> bytes:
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

### HTTP Verb Methods

</div>

Define methods named after uppercase HTTP verbs on a subclass of `BaseHTTPRequestHandler` or `MutableBaseHTTPRequestHandler`:

```python
def GET(
    self,
    path: str,
    query: dict[str, list[str]],
    protocol: str,
    headers: dict[str, str],
    body: bytes,
) -> bytes: ...
```

- `path` (`str`): Request path without query string.
- `query` (`dict[str, list[str]]`): Parsed query parameters from `urllib.parse.parse_qs`.
- `protocol` (`str`): HTTP protocol token from the request line (for example, `HTTP/1.1`).
- `headers` (`dict[str, str]`): Header map with leading and trailing whitespace stripped.
- `body` (`bytes`): Request body read according to `Content-Length`, or `b""` when absent.

Each verb method must return `bytes`—typically produced by `self.response(...)`.

### `self.response(code=200, hint="OK", body=b"", headers=None) -> bytes`

Builds a raw HTTP response using `self.Protocol` (defaults to `"HTTP/1.0"`):

- Encodes `str` bodies as `utf-8` and attempts `bytes(body)` for other non-`bytes` values.
- Sets `Content-Length` to `len(body)` unless already present in `headers`.

## Servers

- `HTTPServer(url, port, handler, dontRun=False)` — wraps `TCPServer` for sequential request handling; accepts a `BaseHTTPRequestHandler` subclass or a `MutableBaseHTTPRequestHandler` instance.
- `ThreadingHTTPServer(url, port, handler, dontRun=False)` — wraps `ThreadingTCPServer` for concurrent request handling; accepts a `BaseHTTPRequestHandler` subclass.

Arguments:

- `url` (`str`): Target host or IP address (for example, `"127.0.0.1"` or `"0.0.0.0"`).
- `port` (`int`): Target TCP port, clamped to `0..65535`.
- `handler` (`type[BaseHTTPRequestHandler] | MutableBaseHTTPRequestHandler`): Request handler class or mutable handler instance.
- `dontRun` (`bool`): If `True`, initializes the server without starting `serve_forever()`.

<div align='center'>

## Notes & Limitations

</div>

- Intended for local development, testing, prototyping, and internal tools rather than high-concurrency production workloads.
- `MutableBaseHTTPRequestHandler` is not supported with `ThreadingHTTPServer` (both subclasses and instances are rejected).
- When `dontRun` is `False`, initialization enters `serve_forever()` and runs `shutdown()` / `server_close()` on teardown.
- `MutableBaseHTTPRequestHandler` intentionally skips the base constructor in favor of lazy initialization, which remains a delicate pattern.
- Client sockets do not configure read/idle timeouts, so slow clients can hold a worker or connection open.

<div align='center'>

## Changelog

</div>

### `0.1.3` (proposed)

#### Fixes
- Added request size and count limits via `MAX_*` module constants: 8 KB max request line, 8 KB max header line, up to 100 headers, and 10 MB max body.
- Return `431` for oversized headers, `413` for oversized bodies, and `400` for malformed request lines, headers, or `Content-Length` values (previously these cases could raise exceptions or drop the request silently).
- Removed `*any` from `MutableBaseHTTPRequestHandler.__init__` (which shadowed the built-in `any`) and documented its lazy-initialization design.
- Updated `ThreadingHTTPServer` to reject `MutableBaseHTTPRequestHandler` instances in addition to subclasses.

#### Compatibility
- Public API remains unchanged: `BaseHTTPRequestHandler`, `MutableBaseHTTPRequestHandler`, `HTTPServer`, `ThreadingHTTPServer`, `response()`, `allowedMethods()`, and `dontRun`.

#### Tested
- Verified locally with `GET` requests including query strings, `405` on unsupported HTTP methods, `431` on oversized headers, `413` on oversized bodies, `400` on invalid `Content-Length`, and `POST` body echo.
from socketserver import StreamRequestHandler as _brh, TCPServer as _tcpserv, ThreadingTCPServer as _thtcpserv
from urllib.parse import urlsplit, parse_qs

MAX_REQUEST_LINE = 8 * 1024
MAX_HEADER_LINE = 8 * 1024
MAX_HEADER_COUNT = 100
MAX_BODY_SIZE = 10 * 1024 * 1024
ALLOWED_HTTP_METHODS = ('GET', 'POST', 'PUT', 'DELETE', 'PATCH', 'HEAD', 'OPTIONS')


class _RequestError(Exception):
    def __init__(self, code: int, hint: str) -> None:
        super().__init__(hint)
        self.code = code
        self.hint = hint


class BaseHTTPRequestHandler(_brh):
    Protocol: str = 'HTTP/1.0'
    timeout: float | None = 10.0

    def setup(self) -> None:
        if self.timeout is not None:
            self.request.settimeout(self.timeout)
        super().setup()

    def _read_line(self, limit: int) -> bytes:
        try:
            line = self.rfile.readline(limit + 1)
        except TimeoutError:
            raise _RequestError(408, 'Request Timeout')
        if len(line) > limit:
            raise _RequestError(431, 'Request Header Fields Too Large')
        return line

    def _read_request(self) -> tuple[str, str, dict[str, list[str]], str, dict[str, str], bytes]:
        first_line = self._read_line(MAX_REQUEST_LINE)
        if not first_line:
            raise _RequestError(400, 'Bad Request')

        try:
            method, raw_path, protocol = first_line.decode('utf-8').strip().split(' ', 2)
        except ValueError:
            raise _RequestError(400, 'Bad Request')

        parsed_url = urlsplit(raw_path)
        path = parsed_url.path
        query = parse_qs(parsed_url.query)

        headers: dict[str, str] = {}
        headers_lower: dict[str, str] = {}
        while True:
            line = self._read_line(MAX_HEADER_LINE)
            if line in (b'\r\n', b'\n', b''):
                break
            if len(headers) >= MAX_HEADER_COUNT:
                raise _RequestError(431, 'Request Header Fields Too Large')
            try:
                k, v = line.decode('utf-8').split(':', 1)
            except ValueError:
                raise _RequestError(400, 'Bad Request')
            key_clean = k.strip()
            val_clean = v.strip()
            headers[key_clean] = val_clean
            headers_lower[key_clean.lower()] = val_clean

        try:
            content_length = int(headers_lower.get('content-length', 0))
        except ValueError:
            raise _RequestError(400, 'Bad Request')
        if content_length < 0:
            raise _RequestError(400, 'Bad Request')
        if content_length > MAX_BODY_SIZE:
            raise _RequestError(413, 'Payload Too Large')

        try:
            body = self.rfile.read(content_length) if content_length > 0 else b''
        except TimeoutError:
            raise _RequestError(408, 'Request Timeout')

        if len(body) < content_length:
            raise _RequestError(400, 'Bad Request')

        return method, path, query, protocol, headers, body

    def response(
        self,
        code: int = 200,
        hint: str = 'OK',
        body: str | bytes = b'',
        headers: dict[str, object] | None = None
    ) -> bytes:
        res_headers = dict(headers) if headers else {}

        if not isinstance(body, bytes):
            if isinstance(body, str):
                body = body.encode('utf-8')
            else:
                try:
                    body = bytes(body)
                except Exception as e:
                    raise ValueError("body must be convertible to bytes.") from e

        if not any(k.lower() == 'content-length' for k in res_headers):
            res_headers['Content-Length'] = len(body)

        header_lines = ""
        for k, v in res_headers.items():
            k_str, v_str = str(k), str(v)
            if '\r' in k_str or '\n' in k_str or '\r' in v_str or '\n' in v_str:
                raise ValueError("Header names and values must not contain CR or LF characters.")
            header_lines += f"{k_str}: {v_str}\r\n"

        head = f"{self.Protocol} {code} {hint}\r\n{header_lines}\r\n".encode('utf-8')
        return head + body

    def allowedMethods(self) -> list[str]:
        return [m for m in ALLOWED_HTTP_METHODS if hasattr(self, m)]

    def handle(self) -> None:
        try:
            method, path, query, protocol, headers, body = self._read_request()
        except _RequestError as e:
            self.wfile.write(self.response(e.code, e.hint, e.hint, {'Connection': 'close'}))
            return

        if method not in ALLOWED_HTTP_METHODS or not hasattr(self, method):
            allowed = ", ".join(self.allowedMethods())
            self.wfile.write(
                self.response(
                    405,
                    'Method Not Allowed',
                    f'Method not allowed. Available: {allowed or "none"}',
                    {'Allow': allowed} if allowed else None
                )
            )
            return

        func = getattr(self, method)
        self.wfile.write(func(path, query, protocol, headers, body))


class MutableBaseHTTPRequestHandler(BaseHTTPRequestHandler):

    def __init__(self, *args, **kwargs) -> None:
        return

    def __call__(self, request, client_address, server):
        BaseHTTPRequestHandler.__init__(self, request, client_address, server)
        return self


class BaseHTTPServer:
    __slots__ = ('server',)

    def __init__(
        self,
        url: str,
        port: int,
        handler: type,
        serverFunc,
        dontRun: bool = False,
    ) -> None:
        self.server = serverFunc(
            (url, max(0, min(65535, port))),
            handler
        )
        try:
            self.server.allow_reuse_address = True
        except Exception:
            pass
        if dontRun:
            return
        self.run()

    def run(self) -> None:
        try:
            self.server.serve_forever()
        finally:
            self.server.shutdown()
            self.server.server_close()


class HTTPServer(BaseHTTPServer):
    __slots__ = ()

    def __init__(
        self,
        url: str,
        port: int,
        handler: type,
        dontRun: bool = False
    ) -> None:
        super().__init__(url, port, handler, _tcpserv, dontRun)


class ThreadingHTTPServer(BaseHTTPServer):
    __slots__ = ()

    def __init__(
        self,
        url: str,
        port: int,
        handler: type,
        dontRun: bool = False
    ) -> None:
        if isinstance(handler, MutableBaseHTTPRequestHandler) or (
            isinstance(handler, type) and issubclass(handler, MutableBaseHTTPRequestHandler)
        ):
            raise ValueError(
                "MutableBaseHTTPRequestHandler is not supported with ThreadingHTTPServer. "
                "Use HTTPServer instead."
            )
        super().__init__(url, port, handler, _thtcpserv, dontRun)


__all__ = (
    'HTTPServer',
    'ThreadingHTTPServer',
    'BaseHTTPRequestHandler',
    'MutableBaseHTTPRequestHandler',
)

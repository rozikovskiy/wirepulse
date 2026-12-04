from socketserver import StreamRequestHandler as _brh, TCPServer as _tcpserv, ThreadingTCPServer as _thtcpserv
from urllib.parse import urlsplit, parse_qs

class BaseHTTPRequestHandler(_brh):
    Protocol: str = 'HTTP/1.0'

    def _read_request(self) -> tuple[str, str, dict[str, list[str]], str, dict[str, str], bytes] | None:
        try:
            first_line = self.rfile.readline()
            if not first_line:
                return None
            method, raw_path, protocol = first_line.decode('utf-8').strip().split(' ', 2)

            parsed_url = urlsplit(raw_path)
            path = parsed_url.path
            query = parse_qs(parsed_url.query)

            headers: dict[str, str] = {}
            while True:
                line = self.rfile.readline()
                if line in (b'\r\n', b'\n', b''):
                    break
                k, v = line.decode('utf-8').split(':', 1)
                headers[k.strip()] = v.strip()

            content_length = int(headers.get('Content-Length', 0))
            body = self.rfile.read(content_length) if content_length > 0 else b''

            return method, path, query, protocol, headers, body
        except Exception:
            return None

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
                    raise ValueError("body must be convertable to bytes.") from e

        res_headers.setdefault('Content-Length', len(body))

        header_lines = "".join(f"{k}: {v}\r\n" for k, v in res_headers.items())
        head = f"{self.Protocol} {code} {hint}\r\n{header_lines}\r\n".encode('utf-8')
        return head + body

    def allowedMethods(self) -> list[str]:
        return [m for m in ('GET', 'POST', 'PUT', 'DELETE', 'PATCH', 'HEAD', 'OPTIONS') if hasattr(self, m)]

    def handle(self) -> None:
        res = self._read_request()
        if res is None:
            self.wfile.write(self.response(400, 'Bad Request', 'Bad Request', {'Connection': 'close'}))
            return

        method, path, query, protocol, headers, body = res
        if not hasattr(self, method):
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

class BaseHTTPServer:
    __slots__ = ('server',)
    def __init__(
        self,
        url: str,
        port: int,
        handler: type,
        serverFunc
    ) -> None:
        self.server = serverFunc(
            (url, max(0, min(65535, port))),
            handler
        )
        try: self.server.allow_reuse_address = True
        except Exception: pass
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
        handler: type
    ) -> None:
        super().__init__(url, port, handler, _tcpserv)
        
class ThreadingHTTPServer(BaseHTTPServer):
    __slots__ = ()
    def __init__(
        self,
        url: str,
        port: int,
        handler: type
    ) -> None:
        super().__init__(url, port, handler, _thtcpserv)

__all__ = ('HTTPServer','ThreadingHTTPServer', 'BaseHTTPRequestHandler')
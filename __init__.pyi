"""
Ryn HTTP module for beginners (but it not value what a advanced users cannot use the htryn.)

BaseHTTPRequestHandler: Use it for inheriting the your own classes.
HTTPServer/ThreadingHTTPServer: Use it for running the your own Request Handler.
"""

from socketserver import StreamRequestHandler as _brh, TCPServer as _tcpserv, ThreadingTCPServer as _thtcpserv
from typing import SupportsInt, SupportsBytes, NewType, TypeVar, Generic, overload, Literal

SupportsStr = NewType('_T', str)
UrlLike = NewType('_T1', str | tuple[int, int, int, int])
_T2 = TypeVar('_T2')
_T3 = TypeVar('_T3')
AnotherRequestHandler = NewType('_T4', type)

class IntegerInRange(int, Generic[_T2, _T3]):
    @overload
    def __gt__(self, other: Literal[0]) -> Literal[True]:
        "Return `True` if it larger than 0."
    @overload
    def __lt__(self, other: Literal[65535]) -> Literal[True]:
        "Return `True` if it smaller than 0."

class BaseHTTPRequestHandler(_brh):
    """
    Base request handler. Create the subclass of this type and write your own methods.
    Example: create a `def GET(self, url: str, query: dict[str, list[str]], protocol: str, headers: dict[str, str], body: bytes) -> bytes`.
    And use internal method `def response(...)` for return HTTP valid response.
    """
    Protocol: str = "HTTP/1.0"
    "Protocol in response. `HTTP/1.0` by default."
    def allowedMethods(self) -> list[str]:
        "Method for getting allow since 405 error code. Like `Allow: GET, POST, ...`"
    def response(
        self,
        code: SupportsInt = 200,
        hint: SupportsBytes | str = 'OK',
        body: SupportsBytes | str = b'',
        headers: dict[SupportsStr, SupportsStr] = {}
    ) -> bytes:
        "Creates a ready HTTP response. Also passing 'Content-Length' (`{'Content-Length': len(body)}`) by default"

class HTTPServer:
    """
    Upping the server, and calling your Request Handler.
    """
    server: _tcpserv
    def __init__(
        self,
        url: UrlLike,
        port: IntegerInRange[0, 65535],
        handler: BaseHTTPRequestHandler | AnotherRequestHandler
    ) -> None:
        """
        Initializes the HTTP server which supports a threading.
        
        Url: string like `"(0-255).(0-255).(0-255).(0-255)"` or tuple `(0-255,0-255,0-255,0-255)`
        Port: integer in range 0-65535
        Handler: your Request Handler
        """

class ThreadingHTTPServer:
    """
    Upping the threading server, and calling your Request Handler.
    """
    server: _tcpserv
    def __init__(
        self,
        url: UrlLike,
        port: IntegerInRange[0, 65535],
        handler: BaseHTTPRequestHandler | AnotherRequestHandler
    ) -> None:
        """
        Initializes the HTTP server which supports a threading.
        
        Url: string like `"(0-255).(0-255).(0-255).(0-255)"` or tuple `(0-255,0-255,0-255,0-255)`
        Port: integer in range 0-65535
        Handler: your Request Handler
        """
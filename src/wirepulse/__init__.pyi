"""
WirePulse: small HTTP server and request handler library.

BaseHTTPRequestHandler: Subclass it and define methods named after HTTP verbs.
MutableBaseHTTPRequestHandler: Handler instance variant for the single-threaded HTTPServer.
HTTPServer/ThreadingHTTPServer: Run a server with your request handler.
"""

from socketserver import (
    StreamRequestHandler as _brh,
    TCPServer as _tcpserv,
    ThreadingTCPServer as _thtcpserv,
)
from typing import Generic, Literal, NewType, SupportsBytes, SupportsInt, TypeVar, overload

SupportsStr = NewType('_T', str)
UrlLike = NewType('_T1', str)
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
        headers: dict[SupportsStr, SupportsStr] = {},
    ) -> bytes:
        "Creates a ready HTTP response. Also passing 'Content-Length' (`{'Content-Length': len(body)}`) by default"


class MutableBaseHTTPRequestHandler(BaseHTTPRequestHandler):
    """
    Mutable request handler for single-threaded HTTPServer.
    Does not support ThreadingHTTPServer.
    """


class HTTPServer:
    """
    Upping the server, and calling your Request Handler.
    """

    server: _tcpserv

    def __init__(
        self,
        url: UrlLike,
        port: IntegerInRange[0, 65535],
        handler: type[BaseHTTPRequestHandler | AnotherRequestHandler] | MutableBaseHTTPRequestHandler,
        dontRun: bool = False
    ) -> None:
        """
        Initializes the HTTP server.

        Url: string like `"(0-255).(0-255).(0-255).(0-255)"` or host address
        Port: integer in range 0-65535
        Handler: your Request Handler
        dontRun: boolean, if `True` server does not running. 
        """


class ThreadingHTTPServer:
    """
    Upping the threading server, and calling your Request Handler.
    """

    server: _thtcpserv

    def __init__(
        self,
        url: UrlLike,
        port: IntegerInRange[0, 65535],
        handler: type[BaseHTTPRequestHandler | AnotherRequestHandler],
        dontRun: bool = False
    ) -> None:
        """
        Initializes the HTTP server which supports a threading.

        Url: string like `"(0-255).(0-255).(0-255).(0-255)"` or host address
        Port: integer in range 0-65535
        Handler: your Request Handler
        dontRun: boolean, if `True` server does not running. 
        """

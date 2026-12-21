"""Chapter 15.1: what an HTTP request and response really are.

Starts a tiny web API on your own computer, then talks to it with the standard
library, so you can see every part of the conversation. No internet needed.

Run it:
    uv run chapters/ch15-web-and-apis/01-http-basics/main.py
"""

import json
import threading
import urllib.error
import urllib.request
from collections.abc import Iterator
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

BOOKS = {1: {"id": 1, "title": "Python 101", "year": 2027}}


class BookAPI(BaseHTTPRequestHandler):
    def _send(self, status: int, body: dict) -> None:
        data = json.dumps(body).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self) -> None:
        if self.path == "/books":
            self._send(200, {"books": list(BOOKS.values())})
        elif self.path.startswith("/books/") and self.path[7:].isdigit():
            book = BOOKS.get(int(self.path[7:]))
            self._send(200, book) if book else self._send(
                404, {"error": "no such book"}
            )
        else:
            self._send(404, {"error": "not found"})

    def do_POST(self) -> None:
        if self.path != "/books":
            return self._send(404, {"error": "not found"})
        length = int(self.headers.get("Content-Length", 0))
        try:
            book = json.loads(self.rfile.read(length))
            title = str(book["title"])
        except ValueError, KeyError:
            return self._send(400, {"error": "send JSON with a title"})
        new = {"id": max(BOOKS) + 1, "title": title, "year": book.get("year")}
        BOOKS[new["id"]] = new
        self._send(201, new)

    def log_message(self, *args: object) -> None:  # keep the demo output quiet
        pass


@contextmanager
def running_server() -> Iterator[str]:
    server = ThreadingHTTPServer(("127.0.0.1", 0), BookAPI)  # port 0: pick a free port
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}"
    finally:
        server.shutdown()
        server.server_close()


def request(method: str, url: str, body: dict | None = None) -> tuple[int, dict, dict]:
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Accept", "application/json")
    if data:
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            return resp.status, dict(resp.headers), json.load(resp)
    except urllib.error.HTTPError as error:  # 4xx and 5xx arrive as exceptions
        return error.code, dict(error.headers), json.load(error)


def main() -> None:
    with running_server() as base:
        print("Server:", base)
        status, headers, body = request("GET", f"{base}/books")
        print(status, headers["Content-Type"], body)
        print(
            *request("POST", f"{base}/books", {"title": "Fluent AI", "year": 2027})[::2]
        )
        print(*request("GET", f"{base}/books/2")[::2])
        print(*request("GET", f"{base}/books/99")[::2])
        print(*request("POST", f"{base}/books", {"name": "oops"})[::2])


if __name__ == "__main__":
    main()

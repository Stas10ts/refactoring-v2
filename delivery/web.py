import json
from collections.abc import Callable
from http.server import BaseHTTPRequestHandler
from pathlib import Path
from typing import Any

Action = Callable[[dict[str, Any]], dict[str, Any]]
INDEX = Path(__file__).parents[1] / "index.html"


def make_handler(
    list_rows: Callable[[], list[dict[str, Any]]], actions: dict[str, Action]
) -> type[BaseHTTPRequestHandler]:
    class Handler(BaseHTTPRequestHandler):
        def reply(self, data: Any, status: int = 200) -> None:
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(json.dumps(data, ensure_ascii=False).encode())

        def do_GET(self) -> None:
            if self.path == "/":
                try:
                    html = INDEX.read_bytes()
                except OSError:
                    self.reply({"error": "Страница недоступна"}, 500)
                    return
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.end_headers()
                self.wfile.write(html)
            elif self.path == "/api/orders":
                self.reply(list_rows())
            else:
                self.reply({"error": "Not found"}, 404)

        def do_POST(self) -> None:
            try:
                data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                action = actions.get(self.path)
                if action is None:
                    self.reply({"error": "Not found"}, 404)
                    return
                self.reply(action(data), 201 if self.path == "/api/orders" else 200)
            except (ValueError, TypeError, KeyError, AttributeError) as exc:
                self.reply({"error": str(exc)}, 400)

    return Handler

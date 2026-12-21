"""只读 HTTP 服务（第 5 层）。

端点:
  GET /health          -> {"ok": true, "version": ...}
  GET /v1/latest       -> 最近一次校准报告（JSON）
  GET /v1/reports      -> 全部报告摘要
  GET /                -> HTML 看板

无写接口。只读意味着不需要鉴权也能安全暴露在内网。
"""

from __future__ import annotations

import json
import os
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Dict, List, Optional

_SAFE_ID = re.compile(r"^[A-Za-z0-9._-]+$")


class _Store:
    """从目录读校准报告 JSON。"""

    def __init__(self, reports_dir: Optional[str]) -> None:
        self.dir = reports_dir
        self._cache: Dict[str, Any] = {}

    def list(self) -> List[str]:
        if not self.dir or not os.path.isdir(self.dir):
            return []
        return sorted(f for f in os.listdir(self.dir) if f.endswith(".json"))

    def load(self, name: str) -> Optional[Dict[str, Any]]:
        if not _SAFE_ID.match(name):
            return None
        path = os.path.join(self.dir or "", name)
        if not os.path.isfile(path):
            return None
        try:
            with open(path, encoding="utf-8") as f:
                return json.load(f)
        except (OSError, json.JSONDecodeError):
            return None

    def latest(self) -> Optional[Dict[str, Any]]:
        names = self.list()
        if not names:
            return None
        return self.load(names[-1])


def _make_handler(store: _Store):
    class Handler(BaseHTTPRequestHandler):
        server_version = "promptlens/1.0"

        def log_message(self, fmt: str, *args: Any) -> None:  # noqa: A003
            pass

        def _send(self, code: int, body: bytes, ctype: str) -> None:
            try:
                self.send_response(code)
                self.send_header("Content-Type", ctype)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            except (BrokenPipeError, ConnectionAbortedError):
                pass

        def do_GET(self) -> None:  # noqa: N802
            path = self.path.split("?", 1)[0]
            if path == "/health":
                self._send(200, json.dumps({"ok": True, "version": "1.0.0"})
                           .encode(), "application/json")
                return
            if path == "/v1/latest":
                rep = store.latest()
                if rep is None:
                    self._send(404, b'{"error":"no reports"}',
                               "application/json")
                else:
                    self._send(200, json.dumps(rep, ensure_ascii=False)
                               .encode(), "application/json")
                return
            if path == "/v1/reports":
                self._send(200, json.dumps({"files": store.list()}).encode(),
                           "application/json")
                return
            if path == "/" or path == "/index.html":
                rep = store.latest()
                if rep is None:
                    self._send(200, "<h1>promptlens</h1><p>暂无报告</p>"
                               .encode("utf-8"),
                               "text/html; charset=utf-8")
                else:
                    import html as _html
                    body = ("<html><head><meta charset='utf-8'></head><body>"
                            "<h1>promptlens</h1><pre>%s</pre></body></html>"
                            % _html.escape(json.dumps(rep, ensure_ascii=False,
                                                      indent=2)))
                    self._send(200, body.encode(), "text/html; charset=utf-8")
                return
            self._send(404, b'{"error":"not found"}', "application/json")

    return Handler


def make_server(host: str, port: int,
                reports_dir: Optional[str] = None) -> ThreadingHTTPServer:
    return ThreadingHTTPServer((host, port), _make_handler(_Store(reports_dir)))


def serve(host: str = "127.0.0.1", port: int = 8765,
          reports_dir: Optional[str] = None) -> None:
    srv = make_server(host, port, reports_dir)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()

"""web —— 第 5 层: 只读 HTTP 工具（JSON 输出 + HTML 看板）。"""

from .server import make_server, serve  # noqa: F401

__all__ = ["make_server", "serve"]

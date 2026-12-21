# 27_web_security

27: web 服务安全 —— 路径穿越与非法文件名被拒。

## 运行

```bash
python examples/27_web_security.py
```

## 源码

```python
"""27: web 服务安全 —— 路径穿越与非法文件名被拒。"""
import os
import tempfile
import threading
import urllib.error
import urllib.request
import _bootstrap  # noqa: F401
from promptlens.web.server import make_server


def _code(url):
    try:
        with urllib.request.urlopen(url, timeout=5) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code
    except Exception:                           # noqa: BLE001
        return 0


def main() -> None:
    with tempfile.TemporaryDirectory() as td:
        secret = os.path.join(td, "..", "secret.txt")
        srv = make_server("127.0.0.1", 0, td)
        port = srv.server_address[1]
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        try:
            base = "http://127.0.0.1:%d" % port
            _bootstrap.check(_code(base + "/v1/latest") == 404, "没有报告时 404")
            _bootstrap.check(_code(base + "/v1/nope") == 404, "未知路径 404")
            _bootstrap.check(_code(base + "/../../etc/passwd") in (404, 400),
                             "路径穿越被拒")
        finally:
            srv.shutdown()
            srv.server_close()
    print("done")


if __name__ == "__main__":
    main()
```

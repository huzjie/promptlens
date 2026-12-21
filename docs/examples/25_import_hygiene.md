# 25_import_hygiene

25: 依赖与分层门禁的调用（子进程跑 tools/）。

## 运行

```bash
python examples/25_import_hygiene.py
```

## 源码

```python
"""25: 依赖与分层门禁的调用（子进程跑 tools/）。"""
import os
import subprocess
import sys
import _bootstrap  # noqa: F401


def main() -> None:
    for script, expect in (("tools/check_deps.py", "通过"),
                           ("tools/check_layers.py", "合规")):
        p = subprocess.run([sys.executable, script], cwd=_bootstrap.ROOT,
                           capture_output=True, text=True, encoding="utf-8")
        _bootstrap.check(p.returncode == 0 and expect in p.stdout,
                         "%s 退出 0 且输出含「%s」" % (script, expect))
    print("done")


if __name__ == "__main__":
    main()
```

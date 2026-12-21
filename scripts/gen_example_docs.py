"""为每个示例脚本生成一份说明文档 docs/examples/<name>.md。"""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EX = os.path.join(ROOT, "examples")
OUT = os.path.join(ROOT, "docs", "examples")


def main() -> None:
    os.makedirs(OUT, exist_ok=True)
    names = sorted(f for f in os.listdir(EX)
                   if f[:2].isdigit() and f.endswith(".py"))
    for f in names:
        with open(os.path.join(EX, f), encoding="utf-8") as fh:
            src = fh.read()
        m = re.search(r'"""(.+?)"""', src, re.S)
        desc = m.group(1).strip().splitlines()[0] if m else ""
        lines = [
            "# %s" % f.replace(".py", ""),
            "",
            desc,
            "",
            "## 运行",
            "",
            "```bash",
            "python examples/%s" % f,
            "```",
            "",
            "## 源码",
            "",
            "```python",
            src.rstrip(),
            "```",
            "",
        ]
        with open(os.path.join(OUT, f.replace(".py", ".md")), "w",
                  encoding="utf-8", newline="\n") as fh:
            fh.write("\n".join(lines))
    print("wrote %d example docs" % len(names))


if __name__ == "__main__":
    main()

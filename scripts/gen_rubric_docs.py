"""为每个评分表预设生成一份说明文档 docs/rubrics/<id>.md。"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIGS = os.path.join(ROOT, "configs")
OUT = os.path.join(ROOT, "docs", "rubrics")


def main() -> None:
    os.makedirs(OUT, exist_ok=True)
    names = sorted(f for f in os.listdir(CONFIGS) if f.endswith(".json"))
    for f in names:
        with open(os.path.join(CONFIGS, f), encoding="utf-8") as fh:
            data = json.load(fh)
        lines = ["# %s" % data.get("title", data["id"]), "",
                 "- **id**: `%s`" % data["id"],
                 "- **version**: %s" % data.get("version", "1.0.0"),
                 "- **说明**: %s" % data.get("description", ""), "",
                 "## 维度", "",
                 "| key | 标题 | kind | 权重 | critical | 说明 |",
                 "|---|---|---|---|---|---|"]
        for d in data["dimensions"]:
            lines.append("| `%s` | %s | %s | %s | %s | %s |" % (
                d["key"], d.get("title", ""), d.get("kind", "boolean"),
                d.get("weight", 1.0), d.get("critical", False),
                d.get("description", "")))
        lines += ["", "## 用法", "",
                  "```bash",
                  "python -m promptlens calibrate --rubric %s \\" % data["id"],
                  "  --items items.jsonl --verdicts verdicts.jsonl --gold gold.jsonl",
                  "```", ""]
        with open(os.path.join(OUT, data["id"] + ".md"), "w",
                  encoding="utf-8", newline="\n") as fh:
            fh.write("\n".join(lines))
    print("wrote %d rubric docs" % len(names))


if __name__ == "__main__":
    main()

"""生成 data/ 下的示例 JSONL（开发期脚本，可重复运行）。"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")


def _write(name, rows):
    os.makedirs(DATA, exist_ok=True)
    path = os.path.join(DATA, name)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def main() -> None:
    _write("items.jsonl", [
        {"id": "i1", "prompt": "HTTP 404 和 410 有什么区别？",
         "response": "404 表示资源现在找不到；410 表示资源曾经存在但已永久移除。"},
        {"id": "i2", "prompt": "TCP 三次握手为什么是三次？",
         "response": "因为需要双向确认初始序列号。"},
        {"id": "i3", "prompt": "什么是幂等性？",
         "response": "幂等性指一次请求与多次重复请求的结果相同。"},
    ])
    _write("verdicts.jsonl", [
        {"item_id": "i1", "judge": "judge_a", "verdict": "PASS", "score": 1.0,
         "dimensions": {"correct": 1, "complete": 4, "concise": 4}},
        {"item_id": "i2", "judge": "judge_a", "verdict": "PASS", "score": 1.0,
         "dimensions": {"correct": 1, "complete": 3, "concise": 5}},
        {"item_id": "i3", "judge": "judge_a", "verdict": "PASS", "score": 1.0,
         "dimensions": {"correct": 1, "complete": 5, "concise": 4}},
        {"item_id": "i1", "judge": "judge_b", "verdict": "PASS", "score": 1.0},
        {"item_id": "i2", "judge": "judge_b", "verdict": "FAIL", "score": 0.0},
        {"item_id": "i3", "judge": "judge_b", "verdict": "PASS", "score": 1.0},
    ])
    _write("gold.jsonl", [
        {"item_id": "i1", "verdict": "PASS"},
        {"item_id": "i2", "verdict": "PASS"},
        {"item_id": "i3", "verdict": "PASS"},
    ])
    print("wrote data/*.jsonl")


if __name__ == "__main__":
    main()

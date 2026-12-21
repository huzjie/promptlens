import io
import json
import os
import sys
import tempfile
import threading
import unittest
import urllib.request
from contextlib import redirect_stdout

from tests.helpers import sample_rubric
from promptlens.cli import build_parser, main
from promptlens.web.server import make_server

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIGS = os.path.join(ROOT, "configs")


def _run(argv):
    buf = io.StringIO()
    with redirect_stdout(buf):
        rc = main(argv)
    return rc, buf.getvalue()


class TestCli(unittest.TestCase):
    def test_no_args(self):
        rc, out = _run([])
        self.assertEqual(rc, 2)

    def test_doctor(self):
        rc, out = _run(["doctor"])
        self.assertEqual(rc, 0)
        self.assertIn("项通过", out)

    def test_lint_configs(self):
        rc, out = _run(["lint", CONFIGS])
        self.assertEqual(rc, 0)
        # 期望份数从目录实际数量来，不硬编码
        n = len([f for f in os.listdir(CONFIGS) if f.endswith(".json")])
        self.assertIn("%d/%d" % (n, n), out)

    def test_lint_missing(self):
        rc, out = _run(["lint", os.path.join(CONFIGS, "不存在.json")])
        self.assertEqual(rc, 1)

    def test_prompt(self):
        rc, out = _run(["prompt", "--rubric", "qa-correctness",
                        "--question", "问", "--response", "答"])
        self.assertEqual(rc, 0)
        self.assertIn("评分纪律", out)

    def test_prompt_pairwise(self):
        rc, out = _run(["prompt", "--rubric", "pairwise-preference",
                        "--pairwise", "A 答案", "B 答案"])
        self.assertEqual(rc, 0)
        self.assertIn("winner", out)

    def test_parse_ok(self):
        rc, out = _run(["parse", "--text", '{"verdict":"PASS"}'])
        self.assertEqual(rc, 0)
        self.assertEqual(json.loads(out)["verdict"], "PASS")

    def test_parse_fail(self):
        rc, out = _run(["parse", "--text", "nope"])
        self.assertEqual(rc, 1)

    def test_parse_file(self):
        with tempfile.TemporaryDirectory() as td:
            p = os.path.join(td, "r.txt")
            with open(p, "w", encoding="utf-8") as f:
                f.write('{"verdict":"FAIL"}')
            rc, out = _run(["parse", "--file", p])
            self.assertEqual(rc, 0)

    def test_demo(self):
        rc, out = _run(["demo"])
        self.assertEqual(rc, 0)
        self.assertIn("校准报告", out)

    def _files(self, td):
        items = os.path.join(td, "i.jsonl")
        verdicts = os.path.join(td, "v.jsonl")
        gold = os.path.join(td, "g.jsonl")
        with open(items, "w", encoding="utf-8") as f:
            f.write('{"id":"i1","prompt":"q","response":"a"}\n')
        with open(verdicts, "w", encoding="utf-8") as f:
            f.write('{"item_id":"i1","judge":"j","verdict":"PASS"}\n')
        with open(gold, "w", encoding="utf-8") as f:
            f.write('{"item_id":"i1","verdict":"PASS"}\n')
        return items, verdicts, gold

    def test_calibrate_json(self):
        with tempfile.TemporaryDirectory() as td:
            items, verdicts, gold = self._files(td)
            rc, out = _run(["calibrate", "--rubric", "strict-boolean",
                            "--items", items, "--verdicts", verdicts,
                            "--gold", gold, "--json"])
            self.assertEqual(rc, 0)
            self.assertEqual(json.loads(out)["rubric_id"], "strict-boolean")

    def test_calibrate_md_html(self):
        with tempfile.TemporaryDirectory() as td:
            items, verdicts, gold = self._files(td)
            for flag in ("--md", "--html"):
                rc, out = _run(["calibrate", "--rubric", "strict-boolean",
                                "--items", items, "--verdicts", verdicts,
                                "--gold", gold, flag])
                self.assertEqual(rc, 0)
                self.assertTrue(out.strip())

    def test_calibrate_out(self):
        with tempfile.TemporaryDirectory() as td:
            items, verdicts, gold = self._files(td)
            out_path = os.path.join(td, "out", "rep.json")
            rc, out = _run(["calibrate", "--rubric", "strict-boolean",
                            "--items", items, "--verdicts", verdicts,
                            "--gold", gold, "--out", out_path])
            self.assertEqual(rc, 0)
            self.assertTrue(os.path.isfile(out_path))

    def test_calibrate_baseline(self):
        with tempfile.TemporaryDirectory() as td:
            items, verdicts, gold = self._files(td)
            base = os.path.join(td, "base.json")
            with open(base, "w", encoding="utf-8") as f:
                json.dump({"rubric_id": "strict-boolean", "n_items": 1,
                           "agreements": {"kappa": {"metric": "cohen_kappa",
                                                    "value": 1.0, "n": 1}}}, f)
            rc, out = _run(["calibrate", "--rubric", "strict-boolean",
                            "--items", items, "--verdicts", verdicts,
                            "--gold", gold, "--baseline", base, "--json"])
            self.assertEqual(rc, 0)
            self.assertIn("drift", json.loads(out))

    def test_calibrate_per_judge(self):
        with tempfile.TemporaryDirectory() as td:
            items, verdicts, gold = self._files(td)
            rc, out = _run(["calibrate", "--rubric", "strict-boolean",
                            "--items", items, "--verdicts", verdicts,
                            "--gold", gold, "--per-judge", "--json"])
            self.assertEqual(rc, 0)
            self.assertIn("per_judge", json.loads(out))

    def test_calibrate_lengths(self):
        with tempfile.TemporaryDirectory() as td:
            items, verdicts, gold = self._files(td)
            rc, out = _run(["calibrate", "--rubric", "strict-boolean",
                            "--items", items, "--verdicts", verdicts,
                            "--gold", gold, "--lengths", "--json"])
            self.assertEqual(rc, 0)

    def test_calibrate_pairwise(self):
        with tempfile.TemporaryDirectory() as td:
            items, verdicts, gold = self._files(td)
            pw = os.path.join(td, "pw.json")
            with open(pw, "w", encoding="utf-8") as f:
                json.dump({"forward": ["A"], "reverse": ["A"]}, f)
            rc, out = _run(["calibrate", "--rubric", "strict-boolean",
                            "--items", items, "--verdicts", verdicts,
                            "--gold", gold, "--pairwise", pw, "--json"])
            self.assertEqual(rc, 0)
            self.assertEqual(json.loads(out)["biases"]["position_bias"], 1.0)

    def test_arbitrate(self):
        with tempfile.TemporaryDirectory() as td:
            items, verdicts, gold = self._files(td)
            rc, out = _run(["arbitrate", "--verdicts", verdicts, "--gold", gold])
            self.assertEqual(rc, 0)
            d = json.loads(out)
            self.assertEqual(d["verdicts"]["i1"], "PASS")

    def test_drift_cmd(self):
        with tempfile.TemporaryDirectory() as td:
            a = os.path.join(td, "a.json")
            b = os.path.join(td, "b.json")
            for p, k in ((a, 0.8), (b, 0.6)):
                with open(p, "w", encoding="utf-8") as f:
                    json.dump({"rubric_id": "r", "n_items": 10,
                               "agreements": {"kappa": {"metric": "cohen_kappa",
                                                        "value": k, "n": 10}}}, f)
            rc, out = _run(["drift", "--prev", a, "--cur", b])
            self.assertEqual(rc, 2)
            self.assertEqual(json.loads(out)["level"], "warn")

    def test_missing_rubric(self):
        with self.assertRaises(SystemExit):
            main(["prompt", "--rubric", "does-not-exist"])


class TestServer(unittest.TestCase):
    def test_endpoints(self):
        with tempfile.TemporaryDirectory() as td:
            with open(os.path.join(td, "a.json"), "w", encoding="utf-8") as f:
                json.dump({"rubric_id": "r", "grade": "A"}, f)
            srv = make_server("127.0.0.1", 0, td)
            port = srv.server_address[1]
            threading.Thread(target=srv.serve_forever, daemon=True).start()
            try:
                with urllib.request.urlopen(
                        "http://127.0.0.1:%d/health" % port, timeout=5) as r:
                    self.assertEqual(r.status, 200)
                    self.assertTrue(json.loads(r.read())["ok"])
                with urllib.request.urlopen(
                        "http://127.0.0.1:%d/v1/latest" % port, timeout=5) as r:
                    self.assertEqual(json.loads(r.read())["rubric_id"], "r")
                with urllib.request.urlopen(
                        "http://127.0.0.1:%d/" % port, timeout=5) as r:
                    self.assertIn(b"promptlens", r.read())
            finally:
                srv.shutdown()
                srv.server_close()

    def test_404(self):
        with tempfile.TemporaryDirectory() as td:
            srv = make_server("127.0.0.1", 0, td)
            port = srv.server_address[1]
            threading.Thread(target=srv.serve_forever, daemon=True).start()
            try:
                with self.assertRaises(Exception):
                    urllib.request.urlopen(
                        "http://127.0.0.1:%d/v1/nope" % port, timeout=5)
            finally:
                srv.shutdown()
                srv.server_close()


if __name__ == "__main__":
    unittest.main()

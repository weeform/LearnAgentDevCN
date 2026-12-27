"""跑 capstones/ 下三个项目的验收测试。

用法：python capstones/run_acceptance.py
"""
from __future__ import annotations

import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))


def main() -> int:
    failures, total = [], 0
    for name in sorted(os.listdir(ROOT)):
        folder = os.path.join(ROOT, name)
        tests = os.path.join(folder, "tests")
        if not os.path.isdir(tests):
            continue
        result = subprocess.run(
            [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-p", "test_*.py"],
            cwd=folder, capture_output=True, text=True, encoding="utf-8", errors="ignore")
        out = result.stdout + result.stderr
        m = re.search(r"Ran (\d+) tests?", out)
        n = int(m.group(1)) if m else 0
        total += n
        ok = result.returncode == 0 and n > 0
        print(f"[{'PASS' if ok else 'FAIL'}] {name}（{n} tests）")
        if not ok:
            failures.append(name)
            print(out[-1000:])
    if failures:
        print("失败：", ", ".join(failures))
        return 1
    print(f"全部通过：{total} tests。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""跑 `code/` 下所有锚点的离线测试（纯标准库，不发一次真实 API 请求）。

用法：python code/run_all_tests.py
退出码 0 = 全绿；找不到测试也算失败（防止空跑）。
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
        if not os.path.isdir(folder) or not any(f.startswith("test_") for f in os.listdir(folder)):
            continue
        result = subprocess.run(
            [sys.executable, "-m", "unittest", "discover", "-s", ".", "-p", "test_*.py"],
            cwd=folder, capture_output=True, text=True, encoding="utf-8", errors="ignore")
        out = result.stdout + result.stderr
        m = re.search(r"Ran (\d+) tests?", out)
        n = int(m.group(1)) if m else 0
        total += n
        ok = result.returncode == 0 and n > 0
        print(f"[{'PASS' if ok else 'FAIL'}] {name}（{n} tests）")
        if not ok:
            failures.append(name)
            print(out[-800:])
    if failures:
        print("失败：", ", ".join(failures))
        return 1
    print(f"全部通过：{total} tests。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

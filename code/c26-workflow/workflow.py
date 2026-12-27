"""C26-3 的可跑骨架：状态外置 + checkpoint + 幂等 + 预算熔断 + 人工确认。

简化版任务：把若干 batch 逐个 fetch → apply；所有进度落在一个 JSON 文件里。
测试：python -m unittest -v test_workflow.py
"""
from __future__ import annotations

import json
import os


class Workflow:
    def __init__(self, state_path: str, *, batches, budget_usd: float, cost_per_batch: float = 0.004):
        self.path = state_path
        self.batches = list(batches)
        self.budget_usd = budget_usd
        self.cost_per_batch = cost_per_batch
        self.state = self._load()

    # ---------- 状态读写 ----------
    def _load(self) -> dict:
        if os.path.exists(self.path):
            with open(self.path, encoding="utf-8") as fh:
                return json.load(fh)
        return {"status": "new", "batches_done": [], "idem": {},
                "spent_usd": 0.0, "pending_approval": None, "report": None}

    def _save(self) -> None:
        tmp = self.path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(self.state, fh, ensure_ascii=False, indent=2)
        os.replace(tmp, self.path)          # 原子替换，别出现半个 JSON

    # ---------- 主流程 ----------
    def run(self, fetch, apply, *, approve=None) -> dict:
        if self.state["status"] == "new":
            self.state["status"] = "awaiting_approval"
            self.state["pending_approval"] = {"action": "apply", "batches": len(self.batches)}
            self._save()

        if self.state["status"] == "awaiting_approval":
            if approve is not True:         # 人在回路：没点同意就不动
                return self.state
            self.state["status"] = "running"
            self.state["pending_approval"] = None
            self._save()

        for batch in self.batches:
            key = str(batch)
            mark = self.state["idem"].get(key)
            if mark == "done":              # 幂等：已完成直接跳过
                continue
            if mark == "intent":            # 上次开工没写完 → 交人对账，不盲目重做
                self.state["status"] = "needs_reconcile"
                self._save()
                return self.state
            if self.state["spent_usd"] + self.cost_per_batch > self.budget_usd + 1e-12:
                self.state["status"] = "budget_stopped"   # 花之前判，不是花完了再停
                self._save()
                return self.state

            self.state["idem"][key] = "intent"            # 先占位并落盘
            self._save()
            payload = fetch(batch)
            apply(batch, payload)                          # 若这里崩溃，状态停在 intent
            self.state["idem"][key] = "done"
            self.state["batches_done"].append(batch)
            self.state["spent_usd"] = round(self.state["spent_usd"] + self.cost_per_batch, 6)
            self._save()

        self.state["status"] = "done"
        self.state["report"] = {"processed": len(self.state["batches_done"]),
                                "spent_usd": self.state["spent_usd"]}
        self._save()
        return self.state

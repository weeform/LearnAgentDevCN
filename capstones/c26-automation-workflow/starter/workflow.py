"""C26 自动化工作流 capstone 的最小基线：把 20 条数据分 5 批写入下游。

状态外置（一个 JSON）+ 审批闸 + 花前判预算 + 三态幂等 + 对账 + 报告。
对应 C26-1 的三项验收：断点续跑 / 超预算熔断 / 敏感步骤确认。
升级路线（C26-2/3）：接真实下游、加超时与重试、多任务时换 SQLite（见 C23-4）。
"""
from __future__ import annotations

import json
import os


class Workflow:
    def __init__(self, state_path: str, batches_path: str, sink_path: str, *,
                 budget_usd: float = 0.05, cost_per_batch: float = 0.004):
        self.state_path = state_path
        self.sink_path = sink_path
        self.budget_usd = budget_usd
        self.cost_per_batch = cost_per_batch
        with open(batches_path, encoding="utf-8") as fh:
            self.batches = json.load(fh)["batches"]
        self.state = self._load_state()

    # ---------- 状态读写（原子替换） ----------
    def _load_state(self) -> dict:
        if os.path.exists(self.state_path):
            with open(self.state_path, encoding="utf-8") as fh:
                return json.load(fh)
        return {"status": "new", "idem": {}, "done_batches": [],
                "spent_usd": 0.0, "report": None}

    def _save_state(self) -> None:
        tmp = self.state_path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(self.state, fh, ensure_ascii=False, indent=2)
        os.replace(tmp, self.state_path)

    # ---------- 默认上下游（测试可替身） ----------
    def _default_fetch(self, batch_id: str) -> list:
        return next(b["items"] for b in self.batches if b["batch_id"] == batch_id)

    def _default_apply(self, batch_id: str, rows: list) -> None:
        with open(self.sink_path, "a", encoding="utf-8") as fh:
            for row in rows:
                fh.write(json.dumps({"batch_id": batch_id, "item": row}, ensure_ascii=False) + "\n")

    def _report(self) -> dict:
        done = [b for b in self.batches if self.state["idem"].get(b["batch_id"]) == "done"]
        return {"batches_done": len(done), "items": sum(len(b["items"]) for b in done),
                "spent_usd": self.state["spent_usd"]}

    # ---------- 主流程 ----------
    def run(self, *, approve=None, fetch=None, apply=None) -> dict:
        fetch, apply = fetch or self._default_fetch, apply or self._default_apply
        if self.state["status"] == "new":
            self.state["status"] = "awaiting_approval"
            self._save_state()
        if self.state["status"] == "awaiting_approval":
            if approve is not True:
                return self.state
            self.state["status"] = "running"
            self._save_state()

        for batch in self.batches:
            bid = batch["batch_id"]
            mark = self.state["idem"].get(bid)
            if mark == "done":
                continue
            if mark == "intent":                      # 上次开工没记账 → 交人对账
                self.state["status"] = "needs_reconcile"
                self._save_state()
                return self.state
            if self.state["spent_usd"] + self.cost_per_batch > self.budget_usd + 1e-12:
                self.state["status"] = "budget_stopped"
                self._save_state()
                return self.state

            self.state["idem"][bid] = "intent"        # 先占位、落盘，再动手
            self._save_state()
            rows = fetch(bid)
            apply(bid, rows)                          # 若在这里崩：状态留在 intent
            self.state["idem"][bid] = "done"
            self.state["done_batches"].append(bid)
            self.state["spent_usd"] = round(self.state["spent_usd"] + self.cost_per_batch, 6)
            self._save_state()

        self.state["status"] = "done"
        self.state["report"] = self._report()
        self._save_state()
        return self.state

    def reconcile(self, batch_id: str, outcome: str = "done") -> dict:
        """人工对账：把停在 intent 的批次落成 done（已写入）或撤掉（确认没写，重跑）。"""
        if self.state["idem"].get(batch_id) != "intent":
            raise ValueError(f"{batch_id} 不在待对账状态")
        if outcome == "done":
            self.state["idem"][batch_id] = "done"
            self.state["done_batches"].append(batch_id)
            self.state["spent_usd"] = round(self.state["spent_usd"] + self.cost_per_batch, 6)
        elif outcome == "not_done":
            self.state["idem"].pop(batch_id)
        else:
            raise ValueError("outcome 只能是 done 或 not_done")
        self.state["status"] = "running"
        self._save_state()
        return self.state

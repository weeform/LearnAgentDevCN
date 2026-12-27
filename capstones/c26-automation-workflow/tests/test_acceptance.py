"""C26 验收脚本：断点续跑 + 对账 + 幂等 + 预算熔断 + 审批闸。

运行：cd capstones/c26-automation-workflow && python -m unittest discover -s tests -p "test_*.py" -v
"""
import json
import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "starter"))

from workflow import Workflow  # noqa: E402

BATCHES = os.path.join(ROOT, "starter", "data", "input_batches.json")


class TestC26Acceptance(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.state = os.path.join(self.tmp.name, "state.json")
        self.sink = os.path.join(self.tmp.name, "sink.jsonl")

    def tearDown(self):
        self.tmp.cleanup()

    def _wf(self, **kw):
        return Workflow(self.state, BATCHES, self.sink, **kw)

    def _sink_items(self):
        if not os.path.exists(self.sink):
            return []
        with open(self.sink, encoding="utf-8") as fh:
            return [json.loads(line)["item"] for line in fh if line.strip()]

    def test_approval_gate_then_finish(self):
        wf = self._wf()
        st = wf.run()                              # 没点同意
        self.assertEqual(st["status"], "awaiting_approval")
        self.assertEqual(self._sink_items(), [])
        st = wf.run(approve=True)
        self.assertEqual(st["status"], "done")
        self.assertEqual(st["report"], {"batches_done": 5, "items": 20, "spent_usd": 0.02})
        self.assertEqual(len(self._sink_items()), 20)

    def test_replay_writes_nothing_new(self):
        self._wf().run(approve=True)
        st = self._wf().run(approve=True)
        self.assertEqual(st["status"], "done")
        self.assertEqual(len(self._sink_items()), 20)

    def test_crash_after_write_then_reconcile_then_resume(self):
        wf = self._wf()
        base_apply = wf._default_apply

        def crash_after_write(batch_id, rows):
            base_apply(batch_id, rows)
            if batch_id == "b1":
                raise RuntimeError("写完 b1 后进程崩了，还没来得及记账")

        with self.assertRaises(RuntimeError):
            wf.run(approve=True, apply=crash_after_write)
        self.assertEqual(wf.state["idem"]["b1"], "intent")
        self.assertEqual(len(self._sink_items()), 8)     # b0 + b1 已写进下游

        wf2 = self._wf()
        st = wf2.run(approve=True)
        self.assertEqual(st["status"], "needs_reconcile")  # 不自动重做
        self.assertEqual(len(self._sink_items()), 8)

        wf2.reconcile("b1", "done")                         # 人工确认 b1 已写入
        st = wf2.run(approve=True)
        self.assertEqual(st["status"], "done")
        items = self._sink_items()
        self.assertEqual(len(items), 20)
        self.assertEqual(len(set(items)), 20)               # 没有一条重复
        self.assertEqual(st["report"]["items"], 20)

    def test_budget_stops_before_overspend(self):
        wf = self._wf(budget_usd=0.011, cost_per_batch=0.004)
        st = wf.run(approve=True)
        self.assertEqual(st["status"], "budget_stopped")
        self.assertEqual(st["report"], None)
        self.assertLessEqual(st["spent_usd"], 0.011)
        self.assertEqual(len(self._sink_items()), 8)        # 只跑了 b0、b1

    def test_reconcile_rejects_unknown_or_bad_outcome(self):
        wf = self._wf()
        with self.assertRaises(ValueError):
            wf.reconcile("b0", "done")
        with self.assertRaises(ValueError):
            wf.reconcile("b0", "maybe")


if __name__ == "__main__":
    unittest.main()

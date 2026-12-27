"""用故障注入与重启验证：审批、幂等、预算、断点续跑。"""
import os
import tempfile
import unittest

from workflow import Workflow

BATCHES = [1, 2, 3]


class TestWorkflow(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmp.name, "state.json")
        self.applied = []

    def tearDown(self):
        self.tmp.cleanup()

    def _fetch(self, batch):
        return {"batch": batch, "rows": [batch * 10 + i for i in range(3)]}

    def _apply(self, batch, payload):
        self.applied.append(batch)

    def test_approval_gate_then_happy_path(self):
        wf = Workflow(self.path, batches=BATCHES, budget_usd=1.0)
        st = wf.run(self._fetch, self._apply)              # 没给 approve
        self.assertEqual(st["status"], "awaiting_approval")
        self.assertEqual(self.applied, [])

        st = wf.run(self._fetch, self._apply, approve=True)
        self.assertEqual(st["status"], "done")
        self.assertEqual(self.applied, BATCHES)
        self.assertEqual(st["report"], {"processed": 3, "spent_usd": 0.012})

    def test_replay_is_idempotent(self):
        wf = Workflow(self.path, batches=BATCHES, budget_usd=1.0)
        wf.run(self._fetch, self._apply, approve=True)
        self.assertEqual(len(self.applied), 3)
        wf2 = Workflow(self.path, batches=BATCHES, budget_usd=1.0)   # 重新加载状态
        st = wf2.run(self._fetch, self._apply, approve=True)
        self.assertEqual(st["status"], "done")
        self.assertEqual(len(self.applied), 3)              # 没有重复写

    def test_crash_mid_batch_leaves_intent_and_resume_flags_reconcile(self):
        wf = Workflow(self.path, batches=BATCHES, budget_usd=1.0)

        def flaky_apply(batch, payload):
            if batch == 2:
                raise RuntimeError("进程在第 2 批写到一半崩了")
            self.applied.append(batch)

        with self.assertRaises(RuntimeError):
            wf.run(self._fetch, flaky_apply, approve=True)
        self.assertEqual(wf.state["idem"]["1"], "done")
        self.assertEqual(wf.state["idem"]["2"], "intent")
        self.assertEqual(self.applied, [1])

        wf2 = Workflow(self.path, batches=BATCHES, budget_usd=1.0)
        st = wf2.run(self._fetch, self._apply, approve=True)
        self.assertEqual(st["status"], "needs_reconcile")  # 不自动重做未知结果
        self.assertEqual(self.applied, [1])

    def test_resume_after_restart_skips_done_batches(self):
        wf = Workflow(self.path, batches=BATCHES, budget_usd=1.0)
        wf.state.update({"status": "running", "idem": {"1": "done"},
                         "batches_done": [1], "spent_usd": 0.004})
        wf._save()
        wf2 = Workflow(self.path, batches=BATCHES, budget_usd=1.0)
        st = wf2.run(self._fetch, self._apply, approve=True)
        self.assertEqual(st["status"], "done")
        self.assertEqual(self.applied, [2, 3])             # 第 1 批不再重跑
        self.assertEqual(st["spent_usd"], 0.012)

    def test_budget_stops_before_overspend(self):
        wf = Workflow(self.path, batches=BATCHES, budget_usd=0.01, cost_per_batch=0.004)
        st = wf.run(self._fetch, self._apply, approve=True)
        self.assertEqual(st["status"], "budget_stopped")
        self.assertEqual(self.applied, [1, 2])             # 第三批会越过 0.01 → 不做
        self.assertLessEqual(st["spent_usd"], 0.01)


if __name__ == "__main__":
    unittest.main()

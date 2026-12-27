"""复现 C3-3 的三个算例与反向算例（数字与正文一致）。"""
import unittest

import cost


class TestC3Examples(unittest.TestCase):
    def test_single_call(self):
        self.assertAlmostEqual(
            cost.call_cost("gpt-6.1-sol", in_full=2500, out=400), 0.0090, places=6)
        self.assertAlmostEqual(
            cost.call_cost("claude-opus-5.5", in_full=2500, out=400), 0.0180, places=6)
        self.assertAlmostEqual(
            cost.call_cost("gpt-6-astra", in_full=2500, out=400), 0.0450, places=6)

    def test_loop_inputs_table(self):
        expected = {5: 19_500, 10: 56_500, 20: 183_000, 40: 646_000}
        for n, total in expected.items():
            self.assertEqual(cost.loop_input_tokens(2500, 700, n), total, msg=f"n={n}")

    def test_loop_cost(self):
        kw = dict(prefix_tokens=2500, step_new_tokens=700, steps=10, out_per_step=200)
        self.assertAlmostEqual(cost.loop_cost("gpt-6.1-sol", **kw), 0.1330, places=4)
        self.assertAlmostEqual(cost.loop_cost("gpt-6-astra", **kw), 0.6650, places=4)
        self.assertAlmostEqual(cost.loop_cost("gpt-6-luna", **kw), 0.00665, places=5)

    def test_cache_scenario_a(self):
        kw = dict(prefix_tokens=2400, step_new_tokens=700, steps=10, out_per_step=200)
        no_cache = cost.loop_cost("gpt-6.1-sol", **kw)
        with_cache = cost.cached_loop_cost("gpt-6.1-sol", **kw)
        self.assertAlmostEqual(no_cache, 0.1310, places=4)
        self.assertAlmostEqual(with_cache, 0.0854, places=4)
        self.assertAlmostEqual(cost.saving_ratio(no_cache, with_cache), 0.348, places=3)

    def test_cache_scenario_b(self):
        kw = dict(prefix_tokens=8000, step_new_tokens=500, steps=10, out_per_step=200)
        no_cache = cost.loop_cost("gpt-6.1-sol", **kw)
        with_cache = cost.cached_loop_cost("gpt-6.1-sol", **kw)
        self.assertAlmostEqual(no_cache, 0.2250, places=4)
        self.assertAlmostEqual(with_cache, 0.0730, places=4)
        self.assertAlmostEqual(cost.saving_ratio(no_cache, with_cache), 0.676, places=3)

    def test_prefix_rewrite_is_more_expensive(self):
        """反向算例：前缀每步重写 $0.1430，比稳定前缀 $0.0854 贵 67%。"""
        kw = dict(prefix_tokens=2400, step_new_tokens=700, steps=10, out_per_step=200)
        stable = cost.cached_loop_cost("gpt-6.1-sol", **kw)
        rewritten = cost.rewrite_prefix_cost("gpt-6.1-sol", **kw)
        self.assertAlmostEqual(rewritten, 0.1430, places=4)
        self.assertAlmostEqual(rewritten / stable - 1, 0.674, places=3)


if __name__ == "__main__":
    unittest.main()

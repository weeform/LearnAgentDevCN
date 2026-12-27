"""judge 解析容错与一致率 / kappa 的测试。"""
import unittest

from judge import JudgeParseError, agreement, build_judge_prompt, cohen_kappa, parse_judge


class TestJudgeParsing(unittest.TestCase):
    def test_plain_json(self):
        obj = parse_judge('{"pass": true, "reason": "调用了工具，城市正确"}')
        self.assertTrue(obj["pass"])

    def test_fenced_json(self):
        raw = '```json\n{"pass": false, "reason": "编造了温度"}\n```'
        self.assertFalse(parse_judge(raw)["pass"])

    def test_json_surrounded_by_prose(self):
        raw = '结果如下： {"pass": true, "reason": "ok"} 以上。'
        self.assertEqual(parse_judge(raw)["pass"], True)

    def test_garbage_raises_parse_error(self):
        with self.assertRaises(JudgeParseError):
            parse_judge("我觉得还行，给 8 分。")

    def test_prompt_requires_json_and_rubric(self):
        p = build_judge_prompt("北京天气?", "晴，20 度", ["是否调用了 search_weather", "是否编造数值"])
        self.assertIn("JSON", p)
        self.assertIn("search_weather", p)


class TestAgreementMetrics(unittest.TestCase):
    def test_balanced_agreement_gives_kappa_08(self):
        human = [1] * 10 + [0] * 10
        pred = [1] * 9 + [0, 1] + [0] * 9       # 18/20 一致
        self.assertAlmostEqual(cohen_kappa(human, pred), 0.8, places=6)
        m = agreement(human, pred)
        self.assertAlmostEqual(m["raw_agreement"], 0.9, places=6)
        self.assertEqual(m["false_pass"], 1)
        self.assertEqual(m["false_fail"], 1)

    def test_class_imbalance_raw_agreement_090_kappa_zero(self):
        """9 个通过 + 1 个不通过，judge 全判通过：一致率 90%，kappa 却是 0。"""
        human = [1] * 9 + [0]
        pred = [1] * 10
        m = agreement(human, pred)
        self.assertAlmostEqual(m["raw_agreement"], 0.9, places=6)
        self.assertAlmostEqual(m["kappa"], 0.0, places=6)
        self.assertEqual(m["false_pass"], 1)

    def test_empty_input_rejected(self):
        with self.assertRaises(ValueError):
            agreement([], [])


if __name__ == "__main__":
    unittest.main()

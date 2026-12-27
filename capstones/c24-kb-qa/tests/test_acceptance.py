"""C24 验收脚本：把 C24-1 的验收口径落成 10 题小样本的断言。

运行：cd capstones/c24-kb-qa && python -m unittest -v tests/test_acceptance.py
（从 capstones/c24-kb-qa 目录运行；测试会把 starter/ 加入 sys.path。）
"""
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "starter"))

from kb_qa import KBQA, load_docs, load_eval_set  # noqa: E402


class TestC24Acceptance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.docs = load_docs()
        cls.eval_set = load_eval_set()
        cls.kb = KBQA(cls.docs)
        cls.answers = {row["id"]: cls.kb.answer(row["question"]) for row in cls.eval_set}
        cls.doc_ids = {d["id"] for d in cls.docs}

    def test_answer_shape(self):
        for ans in self.answers.values():
            self.assertIn("answer", ans)
            self.assertIn("citations", ans)
            self.assertIsInstance(ans["refused"], bool)
            self.assertTrue(isinstance(ans["answer"], str) and ans["answer"])

    def test_answerable_questions_cite_the_gold_doc(self):
        for row in self.eval_set:
            if row["type"] != "answerable":
                continue
            ans = self.answers[row["id"]]
            self.assertFalse(ans["refused"], msg=f'{row["id"]} 不该拒答')
            self.assertIn(row["gold_doc"], ans["citations"], msg=f'{row["id"]} 引用错')
            self.assertIn(row["keyword"], ans["answer"], msg=f'{row["id"]} 答案不含关键信息')

    def test_unanswerable_questions_are_refused(self):
        for row in self.eval_set:
            if row["type"] != "unanswerable":
                continue
            ans = self.answers[row["id"]]
            self.assertTrue(ans["refused"], msg=f'{row["id"]} 应该拒答')
            self.assertEqual(ans["citations"], [])

    def test_citations_are_real_doc_ids(self):
        for ans in self.answers.values():
            for cid in ans["citations"]:
                self.assertIn(cid, self.doc_ids)

    def test_sample_scales_to_target(self):
        answerable = [r for r in self.eval_set if r["type"] == "answerable"]
        cited = sum(1 for r in answerable if r["gold_doc"] in self.answers[r["id"]]["citations"])
        traceable_rate = cited / len(answerable)
        self.assertGreaterEqual(traceable_rate, 0.95, "可溯源率（8 题样本）应 100%")
        self.assertEqual(len(self.docs) >= 5, True)


if __name__ == "__main__":
    unittest.main()

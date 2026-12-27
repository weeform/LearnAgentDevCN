"""离线 RAG 的检索 / 引用 / 拒答测试（语料见 data/corpus.json）。"""
import unittest

from rag import Index, answer, chunk_text, load_chunks


class TestMiniRAG(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.chunks = load_chunks()
        cls.index = Index(cls.chunks)

    def test_chunking_splits_and_covers_all_docs(self):
        self.assertGreater(len(self.chunks), 4)  # 至少有一篇被切成多块
        self.assertEqual({c["doc_id"] for c in self.chunks}, {"refund", "export", "pricing", "sla"})
        self.assertGreaterEqual(len(chunk_text("甲。" * 60, max_chars=80)), 2)

    def test_refund_question_cites_refund_doc(self):
        res = answer("退款多久到账", self.index)
        self.assertFalse(res["refused"])
        self.assertEqual(res["citations"], ["refund"])
        self.assertIn("3 个工作日", res["answer"])

    def test_export_question_cites_export_doc(self):
        res = answer("可以导出笔记吗", self.index)
        self.assertFalse(res["refused"])
        self.assertEqual(res["citations"], ["export"])
        self.assertIn("Markdown", res["answer"])

    def test_pricing_question_cites_pricing_doc(self):
        res = answer("免费版能建多少篇笔记", self.index)
        self.assertFalse(res["refused"])
        self.assertEqual(res["citations"], ["pricing"])

    def test_out_of_scope_question_is_refused(self):
        res = answer("今天天气怎么样", self.index)
        self.assertTrue(res["refused"])
        self.assertEqual(res["citations"], [])

    def test_rerank_keeps_refund_on_top(self):
        cands = self.index.search("退款到账时间", k=3)
        self.assertGreaterEqual(len(cands), 1)
        self.assertEqual(cands[0]["chunk"]["doc_id"], "refund")


if __name__ == "__main__":
    unittest.main()

"""trace 记录器的字段、父子关系、错误记录与采样测试。"""
import unittest

from trace import FIELDS, ErrorKeepingSampler, Tracer, summary


class TestTracer(unittest.TestCase):
    def test_nested_spans_and_fields(self):
        tracer = Tracer()
        with tracer.span("agent.run", input="退款 A100") as root:
            with tracer.span("llm.call", input="messages", model="gpt-6.1-sol") as llm:
                llm.tokens = {"in": 120, "out": 20}
                llm.output = "tool_call: search_orders"
            with tracer.span("tool.search_orders", input={"query": "A100"}) as tool:
                tool.output = '[{"id": "A100"}]'
            root.output = "已退款"

        self.assertEqual(len(tracer.spans), 3)
        by_name = {s["name"]: s for s in tracer.spans}
        self.assertIsNone(by_name["agent.run"]["parent_id"])
        self.assertEqual(by_name["llm.call"]["parent_id"], by_name["agent.run"]["span_id"])
        self.assertEqual(by_name["tool.search_orders"]["parent_id"], by_name["agent.run"]["span_id"])
        self.assertNotEqual(by_name["llm.call"]["span_id"], by_name["tool.search_orders"]["span_id"])
        for s in tracer.spans:
            self.assertEqual(set(s), set(FIELDS))
        self.assertEqual(by_name["llm.call"]["model"], "gpt-6.1-sol")
        self.assertEqual(by_name["llm.call"]["tokens"], {"in": 120, "out": 20})
        self.assertEqual(by_name["tool.search_orders"]["status"], "ok")

        s = summary(tracer.spans)
        self.assertEqual(s["spans"], 3)
        self.assertEqual(s["errors"], 0)
        self.assertEqual(s["tokens"], {"in": 120, "out": 20})

    def test_exception_marks_span_error_and_propagates(self):
        tracer = Tracer()
        with self.assertRaises(ValueError):
            with tracer.span("agent.run"):
                with tracer.span("tool.fail"):
                    raise ValueError("boom")
        by_name = {s["name"]: s for s in tracer.spans}
        self.assertEqual(by_name["tool.fail"]["status"], "error")
        self.assertIn("ValueError", by_name["tool.fail"]["error"])
        self.assertEqual(by_name["agent.run"]["status"], "error")
        self.assertEqual(summary(tracer.spans)["errors"], 2)

    def test_sampler_keeps_error_spans(self):
        tracer = Tracer(ErrorKeepingSampler(rate=0.0, seed=1))
        with tracer.span("ok.span"):
            pass
        with self.assertRaises(RuntimeError):
            with tracer.span("bad.span"):
                raise RuntimeError("x")
        names = [s["name"] for s in tracer.spans]
        self.assertEqual(names, ["bad.span"])


if __name__ == "__main__":
    unittest.main()

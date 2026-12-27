"""用剧本替身模型测试 ReAct 循环：正常跑通、工具报错回传、三种保险。"""
import ast
import json
import operator
import unittest

from react import ScriptedModel, Tool, run_agent

REFUND_LOG = []
ORDERS = {
    "A100": {"id": "A100", "status": "已发货", "amount": 398.0},
    "A101": {"id": "A101", "status": "待发货", "amount": 99.0},
}


def search_orders(query):
    hits = [o for oid, o in ORDERS.items() if query.lower() in oid.lower()]
    if not hits:
        raise LookupError(f"订单 {query} 不存在")
    return hits


def refund_order(order_id, amount):
    if amount <= 0:
        raise ValueError("amount 必须为正数")
    order = search_orders(order_id)[0]
    if amount > order["amount"]:
        raise ValueError("退款金额不能超过订单金额")
    REFUND_LOG.append((order_id, amount))
    return {"refunded": order_id, "amount": amount}


_OPS = {ast.Add: operator.add, ast.Sub: operator.sub,
        ast.Mult: operator.mul, ast.Div: operator.truediv}


def calc(expression):
    def ev(node):
        if isinstance(node, ast.Expression):
            return ev(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
            return _OPS[type(node.op)](ev(node.left), ev(node.right))
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            return -ev(node.operand)
        raise ValueError("不支持的表达式")

    return ev(ast.parse(expression, mode="eval"))


def tool_calls(name, args, cid="call_1"):
    return {"role": "assistant", "content": None,
            "tool_calls": [{"id": cid, "type": "function",
                            "function": {"name": name,
                                         "arguments": json.dumps(args, ensure_ascii=False)}}]}


def make_tools():
    return [
        Tool("search_orders", "按订单号查询订单状态和金额", search_orders,
             {"type": "object", "properties": {"query": {"type": "string"}},
              "required": ["query"]}),
        Tool("refund_order", "对指定订单发起退款", refund_order,
             {"type": "object", "properties": {"order_id": {"type": "string"},
                                               "amount": {"type": "number"}},
              "required": ["order_id", "amount"]}),
        Tool("calc", "计算算术表达式", calc,
             {"type": "object", "properties": {"expression": {"type": "string"}},
              "required": ["expression"]}),
    ]


class TestReactLoop(unittest.TestCase):
    def setUp(self):
        REFUND_LOG.clear()

    def test_happy_path_uses_three_tools(self):
        turns = [
            tool_calls("search_orders", {"query": "A100"}, "c1"),
            tool_calls("calc", {"expression": "199*2"}, "c2"),
            tool_calls("refund_order", {"order_id": "A100", "amount": 398}, "c3"),
            {"role": "assistant", "content": "订单 A100 已退款 398 元。"},
        ]
        res = run_agent("把 A100 的两件订单退款", ScriptedModel(turns), make_tools())
        self.assertEqual(res.stop_reason, "final")
        self.assertEqual(res.steps, 4)
        self.assertEqual(REFUND_LOG, [("A100", 398)])
        names = [t["name"] for t in res.trace]
        for expected in ("tool.search_orders", "tool.calc", "tool.refund_order"):
            self.assertIn(expected, names)
        tool_msgs = [m for m in res.messages if m["role"] == "tool"]
        self.assertEqual([m["tool_call_id"] for m in tool_msgs], ["c1", "c2", "c3"])

    def test_tool_error_is_fed_back_and_model_self_corrects(self):
        turns = [
            tool_calls("refund_order", {"order_id": "A999", "amount": 100}, "c1"),
            tool_calls("refund_order", {"order_id": "A100", "amount": 100}, "c2"),
            {"role": "assistant", "content": "A999 不存在，已改为退 A100 100 元。"},
        ]
        res = run_agent("退款", ScriptedModel(turns), make_tools())
        self.assertEqual(res.stop_reason, "final")
        tool_msgs = [m for m in res.messages if m["role"] == "tool"]
        self.assertIn("ERROR", tool_msgs[0]["content"])
        self.assertIn("LookupError", tool_msgs[0]["content"])
        self.assertEqual(REFUND_LOG, [("A100", 100)])

    def test_unknown_tool_returns_error_observation(self):
        turns = [tool_calls("delete_everything", {}, "c1"),
                 {"role": "assistant", "content": "没有这个工具，无法删除。"}]
        res = run_agent("删库", ScriptedModel(turns), make_tools())
        self.assertEqual(res.stop_reason, "final")
        obs = [m for m in res.messages if m["role"] == "tool"][0]["content"]
        self.assertIn("unknown tool", obs)

    def test_max_steps_stops_the_loop(self):
        turns = [tool_calls("search_orders", {"query": q}, f"c{i}")
                 for i, q in enumerate(["A100", "A101", "A10", "A1", "A"])]
        res = run_agent("一直查", ScriptedModel(turns), make_tools(), max_steps=3)
        self.assertEqual(res.stop_reason, "max_steps")
        self.assertEqual(res.steps, 3)

    def test_same_call_three_times_is_loop_detected(self):
        turns = [tool_calls("search_orders", {"query": "A100"}, f"c{i}") for i in range(3)]
        res = run_agent("死循环", ScriptedModel(turns), make_tools())
        self.assertEqual(res.stop_reason, "loop_detected")
        self.assertTrue(any(t.get("error") == "loop_detected" for t in res.trace))

    def test_token_budget_cuts_before_tool_execution(self):
        turn = tool_calls("search_orders", {"query": "A100"}, "c1")
        turn["usage"] = {"prompt_tokens": 6000, "completion_tokens": 500}
        res = run_agent("贵", ScriptedModel([turn]), make_tools(), token_budget=5000)
        self.assertEqual(res.stop_reason, "budget")
        self.assertEqual(REFUND_LOG, [])
        self.assertFalse(any(t["name"].startswith("tool.") for t in res.trace))


if __name__ == "__main__":
    unittest.main()

"""起真实子进程走一遍 MCP 握手：list / call / error。"""
import unittest

from client import MCPClient, MCPError


class TestMCPStdio(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = MCPClient()
        cls.info = cls.client.initialize()

    @classmethod
    def tearDownClass(cls):
        cls.client.close()

    def test_initialize(self):
        self.assertEqual(self.info["serverInfo"]["name"], "learn-mcp-demo")
        self.assertIn("tools", self.info["capabilities"])

    def test_tools_list(self):
        names = {t["name"] for t in self.client.list_tools()}
        self.assertEqual(names, {"add", "lookup_course", "word_count"})

    def test_tools_call(self):
        res = self.client.call_tool("add", {"a": 2, "b": 3})
        self.assertFalse(res["isError"])
        self.assertEqual(res["content"][0]["text"], "5")
        res = self.client.call_tool("lookup_course", {"code": "C12"})
        self.assertIn("MCP", res["content"][0]["text"])
        res = self.client.call_tool("word_count", {"text": "你好 agent"})
        self.assertIn('"chars": 8', res["content"][0]["text"])

    def test_invalid_args_return_is_error_result(self):
        res = self.client.call_tool("lookup_course", {"code": "C99"})
        self.assertTrue(res["isError"])
        self.assertIn("C99", res["content"][0]["text"])
        res = self.client.call_tool("add", {"a": "oops", "b": 1})
        self.assertTrue(res["isError"])

    def test_unknown_tool_is_jsonrpc_error(self):
        with self.assertRaises(MCPError) as ctx:
            self.client.call_tool("no_such_tool", {})
        self.assertEqual(ctx.exception.code, -32602)


if __name__ == "__main__":
    unittest.main()

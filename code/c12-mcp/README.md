# c12-mcp · 最小 MCP stdio server + client

对应：`03-stage-2-minimal-agent-loop/03-c12-mcp/01-what-is-mcp.md`、`02-use-mcp-server.md`、`03-write-mcp-server.md`

不装 SDK，用标准库把 MCP 的三步摊开：`initialize` → `tools/list` → `tools/call`。传输是换行分隔的 JSON-RPC（MCP stdio 传输），握手走 legacy 版（C12-1 §6 说明了 2026-07-28 的无状态化修订）。

```bash
cd code/c12-mcp
python client.py            # 走一遍：握手 → 列工具 → 调两个工具
python -m unittest -v test_mcp.py
```

| 文件 | 内容 |
|---|---|
| `server.py` | 3 个工具（add / lookup_course / word_count）+ JSON-RPC 分发 + stdio 循环；参数错返 `isError`，未知工具返 `-32602` |
| `client.py` | `MCPClient`：起子进程、`initialize`、`list_tools`、`call_tool`、`close` |
| `test_mcp.py` | 5 个用例：握手 / 列工具 / 调用 / 参数错误 / 未知工具 |

**说明**：生产环境直接用 FastMCP（见 C12-3 的写法），不必手写 JSON-RPC；这份代码的价值是让你看清「MCP 其实就是带约定的 JSON-RPC」。

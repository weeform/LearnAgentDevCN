"""C25 数据分析 Agent 的最小基线：schema 注入 → 生成 SQL → 安全校验 → 执行。

这是「先跑通再加固」的起点（C25-3 §1）。
升级路线（C25-2/3）：接真实 LLM 生成 SQL → 错误回传修正循环 → 独立数值校验 → 沙箱执行 Python。
"""
from __future__ import annotations

import csv
import os
import re
import sqlite3

BASE = os.path.dirname(os.path.abspath(__file__))

SCHEMA = """CREATE TABLE orders (
  order_id INTEGER PRIMARY KEY,
  order_date TEXT,   -- 'YYYY-MM-DD'
  region TEXT,       -- 华北 / 华东 / 华南 / 西部
  category TEXT,     -- 图书 / 文具 / 电子
  quantity INTEGER,
  amount REAL        -- 订单金额（元）
);"""

# 替身 LLM：把 8 道示例题映射成 SQL。
# 接真实模型时只替换 generate_sql()，prompt 用 build_prompt()（= C25-2 §2 的 schema 注入）。
STUB_PLANS = {
    "一共有多少笔订单？": "SELECT COUNT(*) FROM orders",
    "总销售额是多少？": "SELECT SUM(amount) FROM orders",
    "华北地区销售额是多少？": "SELECT SUM(amount) FROM orders WHERE region = '华北'",
    "图书类目的订单数是多少？": "SELECT COUNT(*) FROM orders WHERE category = '图书'",
    "平均每笔订单金额是多少？": "SELECT AVG(amount) FROM orders",
    "2026 年 3 月的销售额是多少？": "SELECT SUM(amount) FROM orders WHERE order_date LIKE '2026-03%'",
    "销售额最高的地区是哪个？": "SELECT region FROM orders GROUP BY region ORDER BY SUM(amount) DESC LIMIT 1",
    "电子类目一共卖了多少件？": "SELECT SUM(quantity) FROM orders WHERE category = '电子'",
}


class UnsafeSQLError(Exception):
    pass


def load_rows(path: str | None = None) -> list[dict]:
    path = path or os.path.join(BASE, "data", "orders.csv")
    with open(path, encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def build_db(rows: list[dict] | None = None) -> sqlite3.Connection:
    conn = sqlite3.connect(":memory:")
    conn.execute(SCHEMA)
    for r in rows if rows is not None else load_rows():
        conn.execute("INSERT INTO orders VALUES (?, ?, ?, ?, ?, ?)",
                     (int(r["order_id"]), r["order_date"], r["region"], r["category"],
                      int(r["quantity"]), float(r["amount"])))
    conn.commit()
    return conn


def build_prompt(question: str) -> str:
    return ("你是数据分析助手。根据下面的 SQLite 表结构写一条 SELECT 查询回答问题。\n"
            f"表结构：\n{SCHEMA}\n问题：{question}\n只输出一条 SQL，不要解释。")


def is_safe_sql(sql: str) -> bool:
    """只允许单条 SELECT：拒绝写操作、多语句、PRAGMA/ATTACH。"""
    s = sql.strip().rstrip(";").strip()
    if not s.lower().startswith("select"):
        return False
    if ";" in s:
        return False
    return not re.search(r"\b(insert|update|delete|drop|alter|create|replace|attach|detach|pragma|vacuum)\b",
                         s, flags=re.I)


def run_sql(conn: sqlite3.Connection, sql: str, max_rows: int = 100):
    if not is_safe_sql(sql):
        raise UnsafeSQLError(f"拒绝执行：{sql[:60]}")
    return conn.execute(sql).fetchmany(max_rows)


def generate_sql(question: str) -> str:
    if question in STUB_PLANS:
        return STUB_PLANS[question]
    raise ValueError(f"示例数据只覆盖 8 道题；接真实 LLM 后替换 generate_sql：{question}")


def answer(question: str, conn: sqlite3.Connection | None = None) -> dict:
    own = conn is None
    conn = conn or build_db()
    try:
        sql = generate_sql(question)
        rows = run_sql(conn, sql)
        value = rows[0][0] if rows else None
        return {"question": question, "sql": sql, "value": value}
    finally:
        if own:
            conn.close()


if __name__ == "__main__":
    conn = build_db()
    for q in STUB_PLANS:
        print(q, "→", answer(q, conn)["value"])

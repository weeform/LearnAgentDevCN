"""C25 验收脚本：8 道题的答案与「独立复算」（直接用 CSV 做 Python 聚合）比对。

运行：cd capstones/c25-data-analysis && python -m unittest discover -s tests -p "test_*.py" -v
"""
import csv
import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "starter"))

from data_analysis import (  # noqa: E402
    UnsafeSQLError, answer, build_db, build_prompt, generate_sql, is_safe_sql, load_rows, run_sql,
)

EVAL_SET = os.path.join(ROOT, "starter", "data", "eval_set.json")


def independent_gold() -> dict:
    """独立复算：不经过 SQL，只用 csv 模块 + Python 聚合（C25-2 §5 的「换一条路算」）。"""
    rows = load_rows()
    total = sum(float(r["amount"]) for r in rows)
    by_region, by_category = {}, {}
    for r in rows:
        by_region[r["region"]] = by_region.get(r["region"], 0.0) + float(r["amount"])
        by_category[r["category"]] = by_category.get(r["category"], 0.0) + float(r["amount"])
    return {
        "一共有多少笔订单？": float(len(rows)),
        "总销售额是多少？": total,
        "华北地区销售额是多少？": by_region.get("华北", 0.0),
        "图书类目的订单数是多少？": float(sum(1 for r in rows if r["category"] == "图书")),
        "平均每笔订单金额是多少？": total / len(rows),
        "2026 年 3 月的销售额是多少？": sum(float(r["amount"]) for r in rows if r["order_date"].startswith("2026-03")),
        "销售额最高的地区是哪个？": max(by_region, key=by_region.get),
        "电子类目一共卖了多少件？": float(sum(int(r["quantity"]) for r in rows if r["category"] == "电子")),
    }


class TestC25Acceptance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.conn = build_db()
        cls.gold = independent_gold()
        with open(EVAL_SET, encoding="utf-8") as fh:
            cls.eval_set = json.load(fh)
        cls.answers = {row["id"]: answer(row["question"], cls.conn) for row in cls.eval_set}

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    def test_all_sample_questions_match_independent_gold(self):
        for row in self.eval_set:
            got, expected = self.answers[row["id"]]["value"], self.gold[row["question"]]
            if row["kind"] == "text":
                self.assertEqual(str(got), expected, msg=row["question"])
            else:
                self.assertAlmostEqual(float(got), float(expected), delta=0.01, msg=row["question"])

    def test_every_generated_sql_passes_safety_policy(self):
        for row in self.eval_set:
            sql = generate_sql(row["question"])
            self.assertTrue(is_safe_sql(sql), msg=sql)

    def test_write_and_multi_statement_sql_are_blocked(self):
        bad = ["DELETE FROM orders", "UPDATE orders SET amount = 0",
               "SELECT * FROM orders; DROP TABLE orders", "PRAGMA table_info(orders)",
               "ATTACH DATABASE '/tmp/x.db' AS x"]
        for sql in bad:
            self.assertFalse(is_safe_sql(sql), msg=sql)
        with self.assertRaises(UnsafeSQLError):
            run_sql(self.conn, "DROP TABLE orders")
        self.assertEqual(self.conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0], 36)

    def test_prompt_contains_schema_and_question(self):
        prompt = build_prompt("华北地区销售额是多少？")
        self.assertIn("CREATE TABLE orders", prompt)
        self.assertIn("华北地区销售额是多少？", prompt)

    def test_unknown_question_raises_clear_error(self):
        with self.assertRaises(ValueError):
            generate_sql("明天北京天气怎么样？")


if __name__ == "__main__":
    unittest.main()

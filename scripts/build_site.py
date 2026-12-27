#!/usr/bin/env python3
"""生成静态阅读站到 site/（给 GitHub Pages 用）。

依赖：pip install markdown   （见 requirements-dev.txt）

用法：
    python scripts/build_site.py            # 输出到 site/
    python scripts/build_site.py --out site

生成内容：
    site/index.html                 首页（课程入口）
    site/00-curriculum-overview.html 总纲
    site/<stage>/index.html          阶段页
    site/<stage>/<course>/index.html 课程页
    site/<stage>/<course>/<file>.html 单篇
    site/90-glossary.html / 91-topic-index.html
    site/code/index.html / capstones/index.html（动手入口）
    site/search.html + search-index.json（全文搜索）
    site/assets/style.css / app.js

所有 .md 的相对链接会改写成 .html；指向站外（AGENTS.md、progress 等）的链接
自动改为 GitHub 链接。不依赖任何框架；site/ 是构建产物，不要提交。
"""
from __future__ import annotations

import argparse
import html
import json
import posixpath
import re
import shutil
import urllib.parse
from pathlib import Path

import markdown
from markdown.extensions.toc import slugify_unicode

ROOT = Path(__file__).resolve().parent.parent
REPO_URL = "https://github.com/weeform/LearnAgentDevCN"
BLOB_URL = REPO_URL + "/blob/main/"
TREE_URL = REPO_URL + "/tree/main/"
RAW_URL = "https://raw.githubusercontent.com/weeform/LearnAgentDevCN/main/"
SITE_TITLE = "大模型与 Agent 开发学习"
MD_EXT = ["tables", "fenced_code", "sane_lists", "toc"]

STYLE_CSS = """\
:root {
  --bg: #fbfaf7; --panel: #ffffff; --text: #1f2328; --muted: #667085;
  --line: #e5e1d8; --accent: #0f6b5c; --accent-soft: #e7f3f0;
  --code-bg: #f4f2ec; --mark: #fff1a8;
}
@media (prefers-color-scheme: dark) {
  :root {
    --bg: #15171a; --panel: #1c1f24; --text: #e6e2d8; --muted: #98a2b3;
    --line: #2e333b; --accent: #5fd3c0; --accent-soft: #17332f;
    --code-bg: #22262d; --mark: #5c4d12;
  }
}
* { box-sizing: border-box; }
html { scroll-behavior: smooth; }
body {
  margin: 0; background: var(--bg); color: var(--text);
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC",
    "Hiragino Sans GB", "Microsoft YaHei", "Noto Sans SC", sans-serif;
  font-size: 16px; line-height: 1.8;
}
a { color: var(--accent); text-decoration: none; }
a:hover { text-decoration: underline; }
header.top {
  position: sticky; top: 0; z-index: 20; display: flex; align-items: center; gap: 14px;
  padding: 10px 18px; background: color-mix(in srgb, var(--bg) 88%, transparent);
  backdrop-filter: blur(8px); border-bottom: 1px solid var(--line);
}
.brand { font-weight: 700; color: var(--text); white-space: nowrap; }
header.top form.search { flex: 1; max-width: 360px; }
header.top input[type=search] {
  width: 100%; padding: 6px 10px; border: 1px solid var(--line); border-radius: 8px;
  background: var(--panel); color: var(--text); font-size: 14px;
}
.toplinks { display: flex; gap: 10px; font-size: 14px; white-space: nowrap; }
.layout { display: grid; grid-template-columns: 250px minmax(0, 780px); gap: 34px; justify-content: center; padding: 26px 20px 60px; }
.sidebar { position: sticky; top: 64px; align-self: start; max-height: calc(100vh - 90px); overflow: auto; font-size: 14px; }
.sidebar .toc-title { font-size: 12px; letter-spacing: .08em; color: var(--muted); margin: 18px 0 6px; }
.sidebar a { display: block; padding: 3px 8px; border-radius: 6px; color: var(--text); line-height: 1.5; }
.sidebar a:hover { background: var(--accent-soft); text-decoration: none; }
.sidebar a.active { background: var(--accent-soft); color: var(--accent); font-weight: 600; }
.sidebar ol { list-style: none; padding: 0; margin: 0; }
.sidebar ul { list-style: none; padding-left: 14px; margin: 2px 0 8px; border-left: 1px dashed var(--line); }
.sidebar ul a { font-size: 13px; color: var(--muted); }
main { min-width: 0; }
.mobile-toc { display: none; margin: 0 0 18px; border: 1px solid var(--line); border-radius: 10px; padding: 8px 12px; background: var(--panel); }
.crumbs { font-size: 13px; color: var(--muted); margin-bottom: 14px; }
.crumbs a { color: var(--muted); }
article h1 { font-size: 1.75rem; line-height: 1.35; margin: 4px 0 14px; }
article h2 { font-size: 1.3rem; margin-top: 2.1em; padding-bottom: 4px; border-bottom: 1px solid var(--line); }
article h3 { font-size: 1.1rem; margin-top: 1.6em; }
article p, article li { overflow-wrap: break-word; }
article blockquote { margin: 1em 0; padding: 6px 16px; border-left: 3px solid var(--accent); background: var(--accent-soft); border-radius: 0 8px 8px 0; }
article blockquote p { margin: 6px 0; }
article code { background: var(--code-bg); padding: 1px 6px; border-radius: 5px; font-size: .9em; }
article pre { background: var(--code-bg); padding: 14px 16px; border-radius: 10px; overflow-x: auto; line-height: 1.55; }
article pre code { background: none; padding: 0; font-size: 13.5px; }
article img { max-width: 100%; }
.table-wrap { overflow-x: auto; margin: 1em 0; }
article table { border-collapse: collapse; width: 100%; font-size: 14.5px; }
article th, article td { border: 1px solid var(--line); padding: 7px 10px; text-align: left; vertical-align: top; }
article th { background: var(--accent-soft); white-space: nowrap; }
details.hint { margin: 14px 0; padding: 8px 14px; border: 1px solid var(--line); border-radius: 10px; background: var(--panel); }
details.hint summary { cursor: pointer; color: var(--accent); font-weight: 600; }
.pager { display: flex; justify-content: space-between; gap: 12px; margin-top: 40px; padding-top: 16px; border-top: 1px solid var(--line); font-size: 14px; }
.pager a { max-width: 48%; }
.foot { margin-top: 26px; color: var(--muted); font-size: 13px; }
.hero { padding: 18px 0 6px; }
.eyebrow { color: var(--accent); font-weight: 600; letter-spacing: .05em; font-size: 14px; margin: 0; }
.hero h1 { font-size: 2.2rem; line-height: 1.3; margin: 8px 0 10px; }
.lead { font-size: 1.05rem; color: var(--muted); margin: 0 0 18px; }
.cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); gap: 12px; margin: 18px 0 8px; }
.card { display: block; padding: 14px 16px; border: 1px solid var(--line); border-radius: 12px; background: var(--panel); color: var(--text); }
.card:hover { border-color: var(--accent); text-decoration: none; }
.card b { display: block; font-size: 1rem; margin-bottom: 2px; }
.card span { color: var(--muted); font-size: 13px; }
.btnrow { display: flex; gap: 10px; flex-wrap: wrap; margin: 16px 0 8px; }
.btn { display: inline-block; padding: 8px 16px; border-radius: 999px; border: 1px solid var(--line); color: var(--text); font-size: 14px; }
.btn.primary { background: var(--accent); border-color: var(--accent); color: #fff; }
@media (prefers-color-scheme: dark) { .btn.primary { color: #10201d; } }
.stages { display: grid; gap: 10px; margin: 16px 0; }
.stage-card { display: flex; justify-content: space-between; gap: 12px; align-items: baseline; padding: 12px 16px; border: 1px solid var(--line); border-radius: 12px; background: var(--panel); color: var(--text); }
.stage-card span { color: var(--muted); font-size: 13px; white-space: nowrap; }
.search-big { display: flex; gap: 8px; margin: 18px 0; }
.search-big input { flex: 1; padding: 10px 14px; border-radius: 10px; border: 1px solid var(--line); background: var(--panel); color: var(--text); font-size: 16px; }
.search-big button { padding: 10px 18px; border-radius: 10px; border: 0; background: var(--accent); color: #fff; font-size: 15px; cursor: pointer; }
.result { padding: 12px 0; border-bottom: 1px solid var(--line); }
.result h3 { margin: 0 0 4px; font-size: 1.05rem; }
.result p { margin: 0; color: var(--muted); font-size: 14px; }
mark { background: var(--mark); color: inherit; padding: 0 2px; border-radius: 3px; }
@media (max-width: 960px) {
  .layout { grid-template-columns: minmax(0, 1fr); padding: 14px 14px 50px; gap: 0; }
  .sidebar { display: none; }
  .mobile-toc { display: block; }
  header.top { flex-wrap: wrap; }
  header.top form.search { order: 3; flex-basis: 100%; max-width: none; }
  .hero h1 { font-size: 1.6rem; }
  .pager { flex-direction: column; }
  .pager a { max-width: none; }
}
"""

APP_JS = """\
(function () {
  // 手机端目录：默认收起
  document.querySelectorAll('details.mobile-toc').forEach(function (d) { d.open = false; });
})();
"""

SEARCH_JS = """\
(function () {
  var form = document.getElementById('search-form');
  var input = document.getElementById('search-input');
  var box = document.getElementById('results');
  var params = new URLSearchParams(location.search);
  var q = (params.get('q') || '').trim();
  if (input) input.value = q;
  function esc(s) { return s.replace(/[&<>"']/g, function (c) { return ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'})[c]; }); }
  function hl(text, terms) {
    var out = esc(text);
    terms.forEach(function (t) {
      if (!t) return;
      var re = new RegExp(t.replace(/[.*+?^${}()|[\\]\\\\]/g, '\\\\$&'), 'gi');
      out = out.replace(re, function (m) { return '<mark>' + m + '</mark>'; });
    });
    return out;
  }
  function run(query) {
    var terms = query.toLowerCase().split(/\\s+/).filter(Boolean);
    if (!terms.length) { box.innerHTML = '<p class="lead">输入关键词，搜 128 篇正文。</p>'; return; }
    box.innerHTML = '<p class="lead">加载索引…</p>';
    fetch('search-index.json').then(function (r) { return r.json(); }).then(function (docs) {
      var hits = [];
      docs.forEach(function (d) {
        var title = d.title.toLowerCase(), text = d.text.toLowerCase();
        var score = 0, first = -1;
        terms.forEach(function (t) {
          if (title.indexOf(t) >= 0) score += 20;
          var n = 0, i = 0;
          while ((i = text.indexOf(t, i)) >= 0 && n < 40) { n++; if (first < 0) first = i; i += t.length; }
          score += n;
        });
        if (score > 0) hits.push({ d: d, score: score, first: first });
      });
      hits.sort(function (a, b) { return b.score - a.score; });
      if (!hits.length) { box.innerHTML = '<p class="lead">没有找到「' + esc(query) + '」。试个短一点的词。</p>'; return; }
      box.innerHTML = '<p class="lead">找到 ' + hits.length + ' 篇，显示前 20 篇</p>' + hits.slice(0, 20).map(function (h) {
        var i = h.first < 0 ? 0 : Math.max(0, h.first - 50);
        var snip = h.d.text.slice(i, i + 140);
        return '<div class="result"><h3><a href="' + h.d.url + '">' + hl(h.d.title, terms) + '</a></h3><p>' + hl(snip, terms) + '…</p></div>';
      }).join('');
    }).catch(function (e) { box.innerHTML = '<p class="lead">加载失败：' + esc(String(e)) + '（请通过 http 访问，不要直接双击打开本地文件）</p>'; });
  }
  if (form) form.addEventListener('submit', function (ev) {
    ev.preventDefault();
    var v = (input.value || '').trim();
    history.replaceState(null, '', '?q=' + encodeURIComponent(v));
    run(v);
  });
  run(q);
})();
"""


# --------------------------------------------------------------------------
# 采集页面
# --------------------------------------------------------------------------
def first_heading(md_text: str, fallback: str) -> str:
    m = re.search(r"^#\s+(.+)$", md_text, flags=re.M)
    return m.group(1).strip() if m else fallback


def is_stage_dir(p: Path) -> bool:
    return p.is_dir() and re.match(r"^0\d-stage-", p.name) is not None


def collect():
    pages: dict[str, dict] = {}
    order: list[str] = []
    tree: list[dict] = []

    def add(src: str, out: str, kind: str, *, in_order: bool = True, **extra):
        text = (ROOT / src).read_text(encoding="utf-8")
        title = first_heading(text, Path(src).stem)
        pages[src] = {"src": src, "out": out, "kind": kind, "title": title, "text": text, **extra}
        if in_order:
            order.append(src)

    add("README.md", "readme.html", "page")
    add("00-curriculum-overview.md", "00-curriculum-overview.html", "overview")

    for s in sorted(p for p in ROOT.iterdir() if is_stage_dir(p)):
        s_src = f"{s.name}/README.md"
        add(s_src, f"{s.name}/index.html", "stage", stage=s.name)
        stage = {"name": s.name, "src": s_src, "out": f"{s.name}/index.html",
                 "title": pages[s_src]["title"], "courses": []}
        for c in sorted(p for p in s.iterdir() if p.is_dir()):
            c_src = f"{s.name}/{c.name}/README.md"
            add(c_src, f"{s.name}/{c.name}/index.html", "course", stage=s.name, course=c.name)
            course = {"name": c.name, "src": c_src, "out": f"{s.name}/{c.name}/index.html",
                      "title": pages[c_src]["title"], "articles": []}
            for f in sorted(c.glob("*.md")):
                if f.name == "README.md":
                    continue
                a_src = f"{s.name}/{c.name}/{f.name}"
                add(a_src, f"{s.name}/{c.name}/{f.stem}.html", "article",
                    stage=s.name, course=c.name)
                course["articles"].append({"src": a_src, "out": pages[a_src]["out"],
                                           "title": pages[a_src]["title"]})
            stage["courses"].append(course)
        tree.append(stage)

    add("90-glossary.md", "90-glossary.html", "page")
    add("91-topic-index.md", "91-topic-index.html", "page")
    # 额外页面：不进 prev/next 顺序
    if (ROOT / "code" / "README.md").exists():
        add("code/README.md", "code/index.html", "page", in_order=False)
    if (ROOT / "capstones" / "README.md").exists():
        add("capstones/README.md", "capstones/index.html", "page", in_order=False)
    return pages, order, tree


# --------------------------------------------------------------------------
# Markdown 渲染
# --------------------------------------------------------------------------
def _md_convert(text: str) -> str:
    md = markdown.Markdown(extensions=MD_EXT,
                           extension_configs={"toc": {"slugify": slugify_unicode}})
    return md.convert(text)


def render_markdown(text: str) -> str:
    """转换正文：<details> 里的 markdown 单独转，表格包一层可横向滚动。"""
    stashed: list[str] = []

    def stash(match: re.Match) -> str:
        inner = match.group(1)
        sm = re.search(r"<summary>(.*?)</summary>", inner, flags=re.S)
        summary = sm.group(1).strip() if sm else "展开"
        body = inner[sm.end():] if sm else inner
        body_html = _md_convert(body)
        stashed.append(f'<details class="hint"><summary>{summary}</summary>\n{body_html}\n</details>')
        return f"\n\n@@DETAILS_{len(stashed) - 1}@@\n\n"

    text = re.sub(r"<details>(.*?)</details>", stash, text, flags=re.S)
    out = _md_convert(text)
    for i, block in enumerate(stashed):
        out = out.replace(f"<p>@@DETAILS_{i}@@</p>", block).replace(f"@@DETAILS_{i}@@", block)
    out = out.replace("<table>", '<div class="table-wrap"><table>').replace("</table>", "</table></div>")
    return out


def rewrite_links(html_text: str, src: str, out: str, site_files: dict[str, str]) -> str:
    base_dir = posixpath.dirname(src)
    cur_dir = posixpath.dirname(out)

    def repl(match: re.Match) -> str:
        attr, raw = match.group(1), match.group(2)
        if raw.startswith(("http://", "https://", "mailto:", "#", "data:", "javascript:")):
            return match.group(0)
        path_part, _, anchor = raw.partition("#")
        path_part = urllib.parse.unquote(path_part)
        if not path_part:
            return match.group(0)
        target = posixpath.normpath(posixpath.join(base_dir, path_part))
        if target.startswith(".."):
            return match.group(0)
        if target in site_files:
            rel = posixpath.relpath(site_files[target], cur_dir or ".")
            return f'{attr}="{rel}{"#" + anchor if anchor else ""}"'
        dir_readme = target + "/README.md"
        if dir_readme in site_files:
            rel = posixpath.relpath(site_files[dir_readme], cur_dir or ".")
            return f'{attr}="{rel}{"#" + anchor if anchor else ""}"'
        is_dir = (ROOT / target).is_dir()
        if attr == "src":
            return f'{attr}="{RAW_URL}{target}{"#" + anchor if anchor else ""}"'
        base = TREE_URL if is_dir else BLOB_URL
        return f'{attr}="{base}{target}{"#" + anchor if anchor else ""}"'

    return re.sub(r'(href|src)="([^"]+)"', repl, html_text)


# --------------------------------------------------------------------------
# 模板片段
# --------------------------------------------------------------------------
def rel_root(out: str) -> str:
    d = posixpath.dirname(out)
    return "" if not d else "../" * len(d.split("/"))


def rel(from_out: str, to_out: str) -> str:
    return posixpath.relpath(to_out, posixpath.dirname(from_out) or ".")


def build_sidebar(pages, tree, current: str | None, root: str) -> str:
    cur = pages.get(current, {}) if current else {}
    cur_stage, cur_course = cur.get("stage"), cur.get("course")
    parts = ['<nav class="toc">']
    parts.append('<div class="toc-title">开始</div>')
    for src, label in (("00-curriculum-overview.md", "00 · 学习路径总纲"),
                       ("90-glossary.md", "90 · 术语表"),
                       ("91-topic-index.md", "91 · 主题索引")):
        cls = ' class="active"' if current == src else ""
        parts.append(f'<a{cls} href="{root}{pages[src]["out"]}">{label}</a>')
    parts.append('<div class="toc-title">阶段</div>')
    for st in tree:
        active = ' class="active"' if st["name"] == cur_stage else ""
        parts.append(f'<a{active} href="{root}{st["out"]}">{html.escape(st["title"])}</a>')
        if st["name"] == cur_stage:
            parts.append('<ol>')
            for c in st["courses"]:
                cactive = ' class="active"' if c["name"] == cur_course else ""
                parts.append(f'<li><a{cactive} href="{root}{c["out"]}">{html.escape(c["title"])}</a>')
                if c["name"] == cur_course:
                    parts.append('<ul>')
                    for a in c["articles"]:
                        aactive = ' class="active"' if a["src"] == current else ""
                        parts.append(f'<li><a{aactive} href="{root}{a["out"]}">{html.escape(a["title"])}</a></li>')
                    parts.append('</ul>')
                parts.append('</li>')
            parts.append('</ol>')
    parts.append("</nav>")
    return "\n".join(parts)


def build_crumbs(pages, current: str, root: str) -> str:
    p = pages.get(current)
    if not p:
        return ""
    parts = [f'<a href="{root}index.html">首页</a>']
    if p.get("stage"):
        st_title = next((x["title"] for x in pages.values()
                         if x.get("kind") == "stage" and x.get("stage") == p["stage"]), p["stage"])
        st_out = f'{p["stage"]}/index.html'
        parts.append(f'<a href="{root}{st_out}">{html.escape(st_title)}</a>')
        if p.get("course"):
            c_title = pages.get(f'{p["stage"]}/{p["course"]}/README.md', {}).get("title", p["course"])
            c_out = f'{p["stage"]}/{p["course"]}/index.html'
            parts.append(f'<a href="{root}{c_out}">{html.escape(c_title)}</a>')
    parts.append(html.escape(p["title"]))
    return " › ".join(parts)


def page_template(*, title: str, root: str, sidebar: str, crumbs: str, content: str,
                  pager: str, github_path: str) -> str:
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)} · {SITE_TITLE}</title>
<link rel="stylesheet" href="{root}assets/style.css">
</head>
<body>
<header class="top">
  <a class="brand" href="{root}index.html">{SITE_TITLE}</a>
  <form class="search" action="{root}search.html" method="get" role="search">
    <input type="search" name="q" placeholder="搜索 128 篇正文…" aria-label="搜索">
  </form>
  <nav class="toplinks">
    <a href="{root}00-curriculum-overview.html">总纲</a>
    <a href="{root}90-glossary.html">术语</a>
    <a href="{root}91-topic-index.html">索引</a>
    <a href="{REPO_URL}" rel="noopener">GitHub</a>
  </nav>
</header>
<div class="layout">
  <aside class="sidebar">{sidebar}</aside>
  <main>
    <details class="mobile-toc"><summary>目录</summary>{sidebar}</details>
    <nav class="crumbs">{crumbs}</nav>
    <article>{content}</article>
    {pager}
    <footer class="foot">取自 <a href="{BLOB_URL}{github_path}" rel="noopener">GitHub 原文</a> · 发现错误欢迎提 Issue · <a href="{root}00-curriculum-overview.html">回到总纲</a></footer>
  </main>
</div>
<script src="{root}assets/app.js"></script>
</body>
</html>
"""


def build_pager(order, pages, current: str, root: str) -> str:
    if current not in order:
        return ""
    i = order.index(current)
    cur_dir = posixpath.dirname(pages[current]["out"]) or "."
    left = right = ""
    if i > 0:
        prev = pages[order[i - 1]]
        href = posixpath.relpath(prev["out"], cur_dir)
        left = f'<a href="{href}">← {html.escape(prev["title"])}</a>'
    if i < len(order) - 1:
        nxt = pages[order[i + 1]]
        href = posixpath.relpath(nxt["out"], cur_dir)
        right = f'<a href="{href}" style="text-align:right">{html.escape(nxt["title"])} →</a>'
    return f'<nav class="pager">{left}{right}</nav>'


def build_landing(tree, pages) -> str:
    cards = [
        ("00-curriculum-overview.html", "课程总纲", "课程地图 · 依赖关系 · MVP 20 篇"),
        ("90-glossary.html", "术语表", "按名字查：一句话 + 最详细的一篇"),
        ("91-topic-index.html", "主题索引", "按现象查：我遇到这个问题读哪篇"),
        ("code/index.html", "可运行锚点", "7 个离线代码样例 · 测试秒过"),
        ("capstones/index.html", "三个项目 starter", "知识库 QA / 数据分析 / 自动化工作流"),
    ]
    cards_html = "\n".join(
        f'<a class="card" href="{href}"><b>{title}</b><span>{desc}</span></a>' for href, title, desc in cards)
    stages_html = []
    for st in tree:
        n_articles = sum(len(c["articles"]) for c in st["courses"])
        stages_html.append(
            f'<a class="stage-card" href="{st["out"]}"><b>{html.escape(st["title"])}</b>'
            f'<span>{len(st["courses"])} 门课 · {n_articles} 篇</span></a>')
    content = f"""
<div class="hero">
  <p class="eyebrow">7 阶段 · 27 门课 · 128 篇正文 · 离线可跑</p>
  <h1>{SITE_TITLE}</h1>
  <p class="lead">一套面向工程师的自学课程：从模型调用原理到多 Agent 编排与工程化实战。每篇 8–18 分钟，篇末 3 道思考题，读完知道接哪篇。</p>
  <div class="btnrow">
    <a class="btn primary" href="00-curriculum-overview.html">从总纲开始</a>
    <a class="btn" href="00-curriculum-overview.html#52-mvp-路径最短能用的-20-篇">赶时间？走 MVP 20 篇</a>
    <a class="btn" href="91-topic-index.html">我遇到一个问题…</a>
  </div>
</div>
<h2>入口</h2>
<div class="cards">{cards_html}</div>
<h2>七个阶段</h2>
<div class="stages">{''.join(stages_html)}</div>
<h2>关于</h2>
<p>本仓库全部本地化、离线可读；用 Markdown 写作，Git 管理，MIT 许可。手机上直接读本页即可，每页底部有「上一篇 / 下一篇」。</p>
"""
    return content


def build_search_page() -> str:
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>搜索 · {SITE_TITLE}</title>
<link rel="stylesheet" href="assets/style.css">
</head>
<body>
<header class="top">
  <a class="brand" href="index.html">{SITE_TITLE}</a>
  <nav class="toplinks">
    <a href="00-curriculum-overview.html">总纲</a>
    <a href="90-glossary.html">术语</a>
    <a href="91-topic-index.html">索引</a>
    <a href="{REPO_URL}" rel="noopener">GitHub</a>
  </nav>
</header>
<div class="layout">
  <main>
    <nav class="crumbs"><a href="index.html">首页</a> › 搜索</nav>
    <h1>搜索正文</h1>
    <form class="search-big" id="search-form">
      <input id="search-input" type="search" name="q" placeholder="试试：KV Cache / 缓存命中 / 评测集 / MCP" aria-label="搜索">
      <button type="submit">搜索</button>
    </form>
    <div id="results"></div>
    <footer class="foot"><a href="index.html">回到首页</a></footer>
  </main>
</div>
<script src="assets/search.js"></script>
</body>
</html>
"""


def strip_html(html_text: str) -> str:
    text = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", html_text, flags=re.S | re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    text = html.unescape(text)
    return re.sub(r"\s+", " ", text).strip()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="site")
    args = ap.parse_args()
    out_dir = (ROOT / args.out).resolve()
    if out_dir.exists():
        shutil.rmtree(out_dir)
    (out_dir / "assets").mkdir(parents=True)

    pages, order, tree = collect()
    site_files = {src: p["out"] for src, p in pages.items()}

    # 渲染每一页
    search_docs = []
    for src, p in pages.items():
        out = p["out"]
        root = rel_root(out)
        content = render_markdown(p["text"])
        content = rewrite_links(content, src, out, site_files)
        sidebar = build_sidebar(pages, tree, src, root)
        crumbs = build_crumbs(pages, src, root)
        pager = build_pager(order, pages, src, root)
        page_html = page_template(title=p["title"], root=root, sidebar=sidebar, crumbs=crumbs,
                                  content=content, pager=pager, github_path=src)
        target = out_dir / out
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(page_html, encoding="utf-8")
        search_docs.append({"title": p["title"], "url": out, "text": strip_html(content)[:6000]})

    # 首页 + 搜索页 + 资源
    landing = build_landing(tree, pages)
    (out_dir / "index.html").write_text(page_template(
        title="首页", root="", sidebar=build_sidebar(pages, tree, None, ""),
        crumbs="", content=landing, pager="", github_path="README.md"), encoding="utf-8")
    (out_dir / "search.html").write_text(build_search_page(), encoding="utf-8")
    (out_dir / "assets" / "style.css").write_text(STYLE_CSS, encoding="utf-8")
    (out_dir / "assets" / "app.js").write_text(APP_JS, encoding="utf-8")
    (out_dir / "assets" / "search.js").write_text(SEARCH_JS, encoding="utf-8")
    (out_dir / "search-index.json").write_text(
        json.dumps(search_docs, ensure_ascii=False), encoding="utf-8")
    (out_dir / ".nojekyll").write_text("", encoding="utf-8")

    print(f"built {len(pages)} pages + index + search -> {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

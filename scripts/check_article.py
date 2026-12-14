#!/usr/bin/env python3
"""記事原稿の機械的な検査（プロンプトチェーンの「ゲート」）。

  python3 scripts/check_article.py runs/2026-W51/drafts/foo.md [more.md ...]

失敗した項目を1行ずつ出し、1つでもあれば終了コード 1。
内容の正しさ（事実確認）は fact-checker エージェントの仕事で、ここでは形式だけを見る。
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import frontmatter  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
REQUIRED = ["title", "slug", "date", "description", "category", "tags", "sources", "verify_dir"]
REQUIRED_HEADINGS = ["## まず、ひとことで言うと", "## 何が起きたか", "## 実際に試してみた", "## まとめ", "## 参考リンク"]
MIN_CHARS = 2500
BANNED = ["TODO", "TBD", "lorem ipsum", "（ここに", "XXX"]


def check(path: Path) -> list[str]:
    problems = []
    meta, body = frontmatter.read(path)
    for key in REQUIRED:
        if not meta.get(key):
            problems.append(f"frontmatter に {key} がない")
    slug = meta.get("slug", "")
    if slug and not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", slug):
        problems.append(f"slug は英小文字・数字・ハイフンのみ: {slug}")
    if meta.get("date") and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", meta["date"]):
        problems.append("date は YYYY-MM-DD")
    import json
    cats = {c["slug"] for c in json.loads((ROOT / "config/site.json").read_text()).get("categories", [])}
    if meta.get("category") and meta["category"] not in cats:
        problems.append(f"category は {sorted(cats)} のどれか: {meta['category']}")
    desc = meta.get("description", "")
    if desc and not (50 <= len(desc) <= 160):
        problems.append(f"description は 50〜160 文字（今 {len(desc)} 文字）")
    if len(meta.get("title", "")) > 60:
        problems.append("title は 60 文字以内")

    for h in REQUIRED_HEADINGS:
        if h not in body:
            problems.append(f"見出し「{h}」がない")
    plain = re.sub(r"```.*?```", "", body, flags=re.S)
    if len(plain) < MIN_CHARS:
        problems.append(f"本文（コードを除く）が短い: {len(plain)} < {MIN_CHARS} 文字")
    if "> **この記事でわかること**" not in body:
        problems.append("導入のあとに「> **この記事でわかること**」の要点ボックスがない")
    if "```" not in body:
        problems.append("検証で使ったコードかコマンドのコードブロックがない")
    for word in BANNED:
        if word in body:
            problems.append(f"未完成の印「{word}」が残っている")

    sources = meta.get("sources") or []
    if isinstance(sources, str):
        sources = [sources]
    for url in sources:
        if not url.startswith("http"):
            problems.append(f"sources に URL でないもの: {url}")
        elif url not in body:
            problems.append(f"出典が本文（参考リンク）に出てこない: {url}")

    vdir = meta.get("verify_dir")
    if vdir:
        vpath = ROOT / vdir
        if not (vpath / "REPORT.md").exists():
            problems.append(f"検証レポートがない: {vdir}/REPORT.md")
    return problems


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    failed = False
    for arg in sys.argv[1:]:
        problems = check(Path(arg))
        if problems:
            failed = True
            print(f"NG {arg}")
            for p in problems:
                print(f"  - {p}")
        else:
            print(f"OK {arg}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

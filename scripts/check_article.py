#!/usr/bin/env python3
"""記事原稿の機械的な検査（プロンプトチェーンの「ゲート」）。

  python3 scripts/check_article.py runs/2026-W51/drafts/foo.md [more.md ...]

frontmatter に type: idea がある原稿は「事業アイデア」の形（研究 → 技術のしくみ → 市場 → ビジネスモデル → プロダクト → 検証）で見る。
図（![キャプション](fig:<名前>) → content/figures/<slug>/<名前>.svg）と用語（{{用語|説明}}）の書き方も検査する。

失敗した項目を1行ずつ出し、1つでもあれば終了コード 1。
内容の正しさ（事実確認）は fact-checker エージェントの仕事で、ここでは形式だけを見る。
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import frontmatter  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
REQUIRED = ["title", "slug", "date", "level", "description", "category", "tags", "sources", "verify_dir", "keyword", "stack"]
REQUIRED_HEADINGS = ["## 解説", "## 技術のしくみ", "## 実践", "### 環境と依存関係", "### 手順", "### 結果", "## まとめ", "## 参考リンク"]
MAX_CHARS = 5000
# 事業アイデア（type: idea）
IDEA_REQUIRED = ["title", "product", "slug", "date", "description", "scale", "tags", "sources", "analysis", "keyword", "stack"]
IDEA_H2 = ["## 研究", "## 技術のしくみ", "## 市場", "## ビジネスモデル", "## プロダクト", "## 検証", "## まとめ", "## 参考リンク"]
IDEA_HEADINGS = IDEA_H2 + ["### ここが新しい", "### 技術スタック", "### 使う人と場面", "### 主な機能", "### システム構成", "### MVP と開発の順番"]
IDEA_MIN_CHARS, IDEA_MAX_CHARS = 3500, 9000
# 図と用語
FIG_RE = re.compile(r"!\[([^\]]*)\]\(fig:([\w.-]+)\)")
TERM_RE = re.compile(r"\{\{([^{}|\n]+)\|([^{}\n]+)\}\}")
SVG_BAD = re.compile(r"<script|<foreignObject|\son\w+\s*=|javascript:|<image|href=\"https?:|gradient|<filter|blur|drop-shadow|text-shadow", re.I)
MIN_TERMS = 5
META_PHRASES = ["この記事では", "本記事では", "見ていきましょう", "説明しながら進めます", "解説していきます", "について解説します",
                "いかがでしたか", "いかがでしたでしょうか", "結論から言うと", "と言えるでしょう", "ではないでしょうか", "まとめると",
                "ぜひ試してみてください", "ぜひ試してみましょう"]
AI_WORDS = ["革新的", "画期的", "強力な", "シームレス", "包括的", "大きな一歩", "新たな可能性", "ゲームチェンジャー",
            "を実現します", "重要なポイント", "ことが重要です", "注目すべき", "を示しています", "を象徴しています",
            "を物語っています", "—", "――"]
MAX_BOLD = 3
# 2026-12-18 以降の原稿に求める見出し（応用・取り入れ方。ユーザーの方針 2026-12-17）。古い記事には求めない
APPLY_SINCE = "2026-12-18"
APPLY_HEADING = {"trial": ("## まとめ", "### 活かし方"), "idea": ("## プロダクト", "### 応用と取り入れ方")}
MIN_CHARS = 1800
BANNED = ["TODO", "TBD", "lorem ipsum", "（ここに", "XXX"]


def check(path: Path) -> list[str]:
    problems = []
    meta, body = frontmatter.read(path)
    idea = meta.get("type") == "idea"
    for key in (IDEA_REQUIRED if idea else REQUIRED):
        if not meta.get(key):
            problems.append(f"frontmatter に {key} がない")
    if idea and meta.get("product") and meta["product"] not in meta.get("title", ""):
        problems.append(f"title にビジネス名（product）「{meta['product']}」が入っていない")
    slug = meta.get("slug", "")
    if slug and not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", slug):
        problems.append(f"slug は英小文字・数字・ハイフンのみ: {slug}")
    if meta.get("date") and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", meta["date"]):
        problems.append("date は YYYY-MM-DD")
    import json
    cats = {c["slug"] for c in json.loads((ROOT / "config/site.json").read_text()).get("categories", [])}
    if idea and meta.get("scale") not in ("small", "large"):
        problems.append(f"scale は small か large: {meta.get('scale')}")
    if not idea and meta.get("category") and meta["category"] not in cats:
        problems.append(f"category は {sorted(cats)} のどれか: {meta['category']}")
    desc = meta.get("description", "")
    if desc and not (50 <= len(desc) <= 160):
        problems.append(f"description は 50〜160 文字（今 {len(desc)} 文字）")
    if len(meta.get("title", "")) > 60:
        problems.append("title は 60 文字以内")
    kw = meta.get("keyword", "")
    if kw and not all(w in meta.get("title", "").lower() for w in kw.lower().split()):
        problems.append(f"title に keyword「{kw}」の語がすべて入っていない")
    for m in re.finditer(r"\]\((/(articles|ideas)/[a-z0-9-]+)(\.html)?[)#]", body):
        if m.group(3):
            problems.append(f"内部リンクは .html を付けない: {m.group(0)}")
        if not list((ROOT / "content" / m.group(2)).glob(f"*-{m.group(1).split('/')[-1]}.md")):
            problems.append(f"内部リンクの先の記事がない: {m.group(1)}")

    h2s = IDEA_H2 if idea else ["## 解説", "## 技術のしくみ", "## 実践", "## まとめ", "## 参考リンク"]
    for h in (IDEA_HEADINGS if idea else REQUIRED_HEADINGS):
        if h not in body:
            problems.append(f"見出し「{h}」がない")
    if meta.get("date", "") >= APPLY_SINCE:
        parent, h3 = APPLY_HEADING["idea" if idea else "trial"]
        sec = re.search(rf"^{parent}.*?(?=^## |\Z)", body, flags=re.M | re.S)
        if not sec or h3 not in sec.group(0):
            problems.append(f"「{parent}」の中に「{h3}」がない（応用先・既存製品への取り入れ方・試し方を書く）")
    plain = re.sub(r"```.*?```", "", body, flags=re.S)
    plain = TERM_RE.sub(lambda m: m.group(1), plain)  # ホバーの説明文は数えない
    lo, hi = (IDEA_MIN_CHARS, IDEA_MAX_CHARS) if idea else (MIN_CHARS, MAX_CHARS)
    if len(plain) < lo:
        problems.append(f"本文（コードを除く）が短い: {len(plain)} < {lo} 文字")
    if len(plain) > hi:
        problems.append(f"本文（コードを除く）が長い: {len(plain)} > {hi} 文字。要点に絞って削る")
    if not body.lstrip().startswith("> **この記事のポイント**"):
        problems.append("本文の先頭が「> **この記事のポイント**」の要点ボックスになっていない")
    order = [body.find(h) for h in h2s]
    if -1 not in order and order != sorted(order):
        problems.append("h2 の順番は " + " → ".join(h[3:] for h in h2s))
    extra_h2 = [l for l in body.splitlines() if l.startswith("## ") and not l.startswith(tuple(h2s))]
    if extra_h2:
        problems.append(f"決められた以外の h2 がある: {extra_h2[:3]}")
    # 図: 技術のしくみに1つ以上（事業アイデアはプロダクトにも1つ以上）。ファイルがあり、使えない要素がない
    def section(name):
        m = re.search(rf"^## {name}.*?(?=^## |\Z)", body, flags=re.M | re.S)
        return m.group(0) if m else ""
    figs = FIG_RE.findall(body)
    need = [("技術のしくみ", 1)] + ([("プロダクト", 1)] if idea else [])
    for name, n in need:
        if len(FIG_RE.findall(section(name))) < n:
            problems.append(f"「## {name}」に図（![キャプション](fig:名前)）がない")
    for cap, name in figs:
        if not cap.strip():
            problems.append(f"図 {name} にキャプションがない")
        f = ROOT / "content/figures" / slug / (name if name.endswith(".svg") else name + ".svg")
        if not f.exists():
            problems.append(f"図のファイルがない: {f.relative_to(ROOT)}")
            continue
        svg = f.read_text(encoding="utf-8")
        bad = SVG_BAD.search(svg)
        if bad:
            problems.append(f"図 {name}.svg に使えないもの「{bad.group(0)}」（script・外部参照・グラデーション・ぼかし・影は不可）")
        if "viewBox" not in svg:
            problems.append(f"図 {name}.svg に viewBox がない")
        if "<title" not in svg:
            problems.append(f"図 {name}.svg に <title>（図の説明）がない")
    # 用語: 初心者がつまずく語に {{用語|説明}} を付ける。見出しの中には書かない
    tms = TERM_RE.findall(re.sub(r"```.*?```", "", body, flags=re.S))
    if len(tms) < MIN_TERMS:
        problems.append(f"ホバーで説明が出る用語（{{{{用語|説明}}}}）が {len(tms)} 個。{MIN_TERMS} 個以上にする")
    for t, d in tms:
        if len(d) > 90:
            problems.append(f"用語「{t}」の説明が長い（{len(d)} 文字、90 文字まで）")
    for l in body.splitlines():
        if l.startswith("#") and "{{" in l:
            problems.append(f"見出しに用語の書き方を入れない: {l[:40]}")
    if re.search(r"\{\{(?![^{}|\n]+\|[^{}\n]+\}\})", body):
        problems.append("{{ の書き方が崩れている（{{用語|説明}} の形にする）")

    for ph in META_PHRASES:
        if ph in body:
            problems.append(f"定型の前置き・締めを消す: 「{ph}」")
    prose = re.sub(r"```.*?```", "", body, flags=re.S)
    for w in AI_WORDS:
        if w in prose:
            problems.append(f"AIっぽい表現を言い換える: 「{w}」")
    bold = len(re.findall(r"\*\*[^*\n]+\*\*", prose)) - prose.count("**この記事のポイント**")
    if bold > MAX_BOLD:
        problems.append(f"太字が多い: {bold} か所（{MAX_BOLD} か所まで）")
    label_bullets = len(re.findall(r"^\s*[-*] \*\*[^*]+\*\*\s*[:：]", prose, flags=re.M))
    if label_bullets >= 2:
        problems.append(f"「- **項目**: 説明」形式の箇条書きが {label_bullets} 個。普通の文か表にする")
    if re.search(r"[！!]{1}(?![=\w])", FIG_RE.sub("", re.sub(r"`[^`]*`", "", prose))):
        problems.append("「！」を使わない")
    if meta.get("level") and meta["level"] not in ("初級", "中級"):
        problems.append("level は 初級 か 中級")
    if not idea and "```" not in body:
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

    if idea and meta.get("analysis") and not (ROOT / meta["analysis"]).exists():
        problems.append(f"事業性の検討メモがない: {meta['analysis']}")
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

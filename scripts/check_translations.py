#!/usr/bin/env python3
"""英語版の原稿と図が、日本語版とそろっているかを機械的に検査する。check_site.py からも呼ばれる。

  python3 scripts/check_translations.py            # 全記事
  python3 scripts/check_translations.py --stale    # 翻訳が無い・古い原稿のパスだけを1行ずつ出す（翻訳の作業リスト）
  python3 scripts/check_translations.py --stamp content/en/ideas/<name>.md   # 翻訳し終えた英語版に、今の日本語版の指紋を書く

見ること（日本語版 content/{ideas,articles,explore}/<name>.md ごとに）:
  - content/en/<同じ区分>/<name>.md がある
  - 英語版の frontmatter の source_sha が、今の日本語版の指紋（sha256 の先頭12桁）と一致する（古い翻訳でない）
  - slug・date・type・scale・category が同じ。sources の URL がすべて同じ
  - 図の参照（fig:<名前>）が同じで、content/figures/<slug>/en/<名前>.svg があり、日本語の文字が残っていない
  - ITを楽しむ の部品（widget:<名前>）が同じで、content/widgets/<slug>/en/<名前>.html があり、日本語の文字が残っていない
  - コードブロックの数が同じ。h2 の数が同じで、英語版の決まった見出し名を使っている
  - 本文（コードを除く）に日本語の文字がほとんど残っていない
問題を1行ずつ出し、1つでもあれば終了コード 1。
"""
import hashlib
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import frontmatter  # noqa: E402
from check_article import check_widget  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
FIG_RE = re.compile(r"!\[[^\]]*\]\(fig:([\w.-]+)\)")
JA_CHARS = re.compile(r"[\u3040-\u30ff\u3400-\u9fff\uff01-\uff60]")
H2_EN = {
    "trial": ["## Overview", "## How it works", "## Hands-on", "## Summary", "## References"],
    "idea": ["## Research", "## How it works", "## Market", "## Business model", "## Product", "## Validation",
             "## Summary", "## References"],
    # ITを楽しむ は見出しが自由。まとめと参考リンクだけ決まった名前にする
    "explore": ["## Summary", "## References"],
}
SAME_KEYS = ["slug", "date", "type", "scale", "category", "series"]
WIDGET_RE = re.compile(r"!\[[^\]]*\]\(widget:([\w-]+)\)")


def sha(p: Path) -> str:
    """日本語版の指紋。ITを楽しむ は部品（日本語版）も含めるので、部品だけを直した時も英語版が「古い」になる。"""
    h = hashlib.sha256(p.read_bytes())
    if p.parent.name == "explore":
        for w in sorted((ROOT / "content/widgets" / frontmatter.read(p)[0].get("slug", "")).glob("*.html")):
            h.update(w.read_bytes())
    return h.hexdigest()[:12]


def as_list(v) -> list:
    return [v] if isinstance(v, str) else list(v or [])


def check_pair(ja: Path, en: Path, kind: str) -> list[str]:
    rel = en.relative_to(ROOT)
    if not en.exists():
        return [f"{rel}: 英語版がない（{ja.relative_to(ROOT)} を翻訳する）"]
    problems = []
    jm, jb = frontmatter.read(ja)
    em, eb = frontmatter.read(en)
    if em.get("source_sha") != sha(ja):
        problems.append(f"{rel}: 翻訳が古い（source_sha {em.get('source_sha')} != 日本語版 {sha(ja)}）。日本語版の変更を反映する")
    for k in SAME_KEYS:
        if jm.get(k) != em.get(k):
            problems.append(f"{rel}: frontmatter の {k} が日本語版と違う（{em.get(k)} != {jm.get(k)}）")
    for k in ("title", "description", "keyword", "tags") + (() if kind == "explore" else ("stack",)):
        if not em.get(k):
            problems.append(f"{rel}: frontmatter に {k} がない")
    for k in ("title", "description", "keyword", "product", "level"):
        if em.get(k) and JA_CHARS.search(str(em[k])):
            problems.append(f"{rel}: frontmatter の {k} に日本語が残っている")
    d = em.get("description", "")
    if d and not (50 <= len(d) <= 160):
        problems.append(f"{rel}: description は 50〜160 文字（今 {len(d)} 文字）")
    if len(em.get("title", "")) > 70:
        problems.append(f"{rel}: title は 70 文字以内")
    if set(as_list(jm.get("sources"))) != set(as_list(em.get("sources"))):
        problems.append(f"{rel}: sources の URL が日本語版と違う")
    for u in as_list(em.get("sources")):
        if u not in eb:
            problems.append(f"{rel}: 出典が本文（References）に出てこない: {u}")
    jf, ef = FIG_RE.findall(jb), FIG_RE.findall(eb)
    if jf != ef:
        problems.append(f"{rel}: 図の参照が日本語版と違う（{ef} != {jf}）")
    slug = em.get("slug", "")
    for name in ef:
        f = ROOT / "content/figures" / slug / "en" / (name if name.endswith(".svg") else name + ".svg")
        if not f.exists():
            problems.append(f"{rel}: 英語版の図がない: {f.relative_to(ROOT)}")
            continue
        svg = f.read_text(encoding="utf-8")
        if JA_CHARS.search(re.sub(r"<!--.*?-->", "", svg, flags=re.S)):
            problems.append(f"{f.relative_to(ROOT)}: 図に日本語の文字が残っている")
        if "viewBox" not in svg or "<title" not in svg:
            problems.append(f"{f.relative_to(ROOT)}: viewBox か <title> がない")
    jw, ew = WIDGET_RE.findall(jb), WIDGET_RE.findall(eb)
    if jw != ew:
        problems.append(f"{rel}: 部品（widget）の参照が日本語版と違う（{ew} != {jw}）")
    for name in ew:
        f = ROOT / "content/widgets" / slug / "en" / f"{name}.html"
        if not f.exists():
            problems.append(f"{rel}: 英語版の部品がない: {f.relative_to(ROOT)}")
            continue
        problems += check_widget(f)
        if JA_CHARS.search(f.read_text(encoding="utf-8")):
            problems.append(f"{f.relative_to(ROOT)}: 部品に日本語の文字が残っている")
    if jb.count("```") != eb.count("```"):
        problems.append(f"{rel}: コードブロックの数が日本語版と違う")
    h2j = [l for l in jb.splitlines() if l.startswith("## ")]
    h2e = [l for l in eb.splitlines() if l.startswith("## ")]
    if len(h2j) != len(h2e):
        problems.append(f"{rel}: h2 の数が日本語版と違う（{len(h2e)} != {len(h2j)}）")
    if kind == "explore":
        for h in H2_EN[kind]:
            if h not in h2e:
                problems.append(f"{rel}: 見出し「{h}」がない")
    for l in h2e if kind != "explore" else []:
        if not l.startswith(tuple(H2_EN[kind])):
            problems.append(f"{rel}: 英語版で使えない h2: {l}（{', '.join(h[3:] for h in H2_EN[kind])} のどれかで始める）")
    if kind != "explore" and not eb.lstrip().startswith("> **Key points**"):
        problems.append(f"{rel}: 本文の先頭が「> **Key points**」の要点ボックスになっていない")
    prose = re.sub(r"```.*?```", "", eb, flags=re.S)
    prose = re.sub(r"`[^`]*`", "", prose)
    n = len(JA_CHARS.findall(prose))
    if n > max(10, len(prose) // 200):
        problems.append(f"{rel}: 本文（コードを除く）に日本語の文字が {n} 字残っている")
    return problems


def pairs():
    for folder, kind in (("ideas", "idea"), ("articles", "trial"), ("explore", "explore")):
        for ja in sorted((ROOT / "content" / folder).glob("*.md")):
            meta, _ = frontmatter.read(ja)
            if meta.get("draft") == "true":
                continue
            yield ja, ROOT / "content/en" / folder / ja.name, kind


def run() -> list[str]:
    out = []
    for ja, en, kind in pairs():
        out += check_pair(ja, en, kind)
    for folder in ("ideas", "articles", "explore"):
        for en in sorted((ROOT / "content/en" / folder).glob("*.md")):
            if not (ROOT / "content" / folder / en.name).exists():
                out.append(f"{en.relative_to(ROOT)}: 日本語版が無い英語版（日本語版を消したなら英語版も消す）")
    return out


def stamp(en: Path) -> None:
    """英語版の frontmatter の source_sha を、対応する日本語版の今の指紋に書き換える（無ければ足す）。"""
    folder = en.parent.name
    ja = ROOT / "content" / folder / en.name
    text = en.read_text(encoding="utf-8")
    head_end = text.index("\n---\n", 4)
    head, rest = text[:head_end], text[head_end:]
    line = f"source_sha: {sha(ja)}"
    head = re.sub(r"^source_sha:.*$", line, head, flags=re.M) if re.search(r"^source_sha:", head, flags=re.M) else head + "\n" + line
    en.write_text(head + rest, encoding="utf-8")
    print(f"{en.relative_to(ROOT)}: {line}")


def main() -> int:
    if "--stamp" in sys.argv:
        for a in sys.argv[sys.argv.index("--stamp") + 1:]:
            stamp(Path(a).resolve())
        return 0
    if "--stale" in sys.argv:
        for ja, en, kind in pairs():
            if not en.exists() or frontmatter.read(en)[0].get("source_sha") != sha(ja):
                print(ja.relative_to(ROOT))
        return 0
    problems = run()
    for p in problems:
        print(p)
    print(f"checked translations: {len(problems)} problems", file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())

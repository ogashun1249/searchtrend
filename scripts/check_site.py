#!/usr/bin/env python3
"""生成済みの site/ を機械的に検査する（SEO と内部リンク）。build_site.py の後に実行する。

  python3 scripts/check_site.py

問題を1行ずつ出し、1つでもあれば終了コード 1。
見ること:
  - 各ページ: <title>・description・h1 が1つ、canonical か noindex のどちらか、og:image、JSON-LD が JSON として読める
  - title は 70 文字以内、description は 50〜160 文字
  - サイト内リンクの先が存在する。.html 付きのサイト内リンクがない（Cloudflare でリダイレクトになるため）
  - sitemap.xml の URL がすべて存在し、canonical と一致し、noindex でない
  - 記事ページに BlogPosting と BreadcrumbList がある
  - style.css にグラデーション・ぼかし・文字の影がない（デザイン規約）
  - config/series.json（ITを楽しむ の企画）の形と上限
  - 英語版（content/en/）の原稿と図が日本語版とそろっている（check_translations.py）
"""
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
BASE = json.loads((ROOT / "config/site.json").read_text())["base_url"].rstrip("/")


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.title, self.in_title = "", False
        self.meta, self.links, self.hrefs, self.ld, self.h1 = {}, {}, [], [], 0
        self.in_ld, self.buf = False, ""

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "title" and not self.title:  # 図（SVG）の中の <title> は数えない
            self.in_title = True
        elif tag == "meta":
            k = a.get("name") or a.get("property")
            if k:
                self.meta[k] = a.get("content", "")
        elif tag == "link" and a.get("rel"):
            self.links[a["rel"]] = a.get("href", "")
        elif tag == "a" and a.get("href"):
            self.hrefs.append(a["href"])
        elif tag == "h1":
            self.h1 += 1
        elif tag == "script" and a.get("type") == "application/ld+json":
            self.in_ld, self.buf = True, ""

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False
        elif tag == "script" and self.in_ld:
            self.ld.append(self.buf)
            self.in_ld = False

    def handle_data(self, data):
        if self.in_title:
            self.title += data
        if self.in_ld:
            self.buf += data


def target(path: str) -> Path | None:
    """サイト内パス（/articles/foo）が配信される site/ 内のファイル。無ければ None。"""
    p = unquote(path).split("#")[0].split("?")[0].rstrip("/") or "/"
    if p == "/":
        return SITE / "index.html"
    for cand in (SITE / p.lstrip("/"), SITE / (p.lstrip("/") + ".html"), SITE / p.lstrip("/") / "index.html"):
        if cand.is_file():
            return cand
    return None


def check_series() -> list[str]:
    """会議が増やす企画の一覧が、決まった形と上限を守っているか。"""
    cfg = json.loads((ROOT / "config/series.json").read_text(encoding="utf-8"))
    out, items, lim = [], cfg["series"], cfg["limits"]
    slugs = [s.get("slug", "") for s in items]
    for s in items:
        w = f"config/series.json: {s.get('slug')}"
        for k in ("slug", "name", "name_en", "desc", "desc_en", "format", "status", "since", "review_on", "decision_id"):
            if not s.get(k):
                out.append(f"{w}: {k} がない")
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", s.get("slug", "")) or slugs.count(s.get("slug")) > 1:
            out.append(f"{w}: slug が英小文字・数字・ハイフンでないか、重なっている")
        if s.get("status") not in ("trial", "active", "ended"):
            out.append(f"{w}: status は trial / active / ended")
        if s.get("widget") not in ("required", "optional"):
            out.append(f"{w}: widget は required / optional")
        for k in ("since", "review_on"):
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", s.get(k) or ""):
                out.append(f"{w}: {k} は YYYY-MM-DD")
        if re.search(r"[\u3040-\u30ff\u3400-\u9fff]", s.get("name_en", "") + s.get("desc_en", "")):
            out.append(f"{w}: name_en・desc_en に日本語が残っている")
    trial = sum(s.get("status") == "trial" for s in items)
    opened = sum(s.get("status") in ("trial", "active") for s in items)
    if trial > lim["max_trial"] or opened > lim["max_open"]:
        out.append(f"config/series.json: 企画が多すぎる（試験中 {trial}/{lim['max_trial']}、続けている企画 {opened}/{lim['max_open']}）")
    return out


def main() -> int:
    problems: list[str] = []
    pages: dict[Path, Page] = {}
    for f in sorted(SITE.rglob("*.html")):
        pg = Page()
        pg.feed(f.read_text(encoding="utf-8"))
        pages[f] = pg
        rel = f.relative_to(SITE)
        noindex = "noindex" in pg.meta.get("robots", "")
        if not pg.title.strip():
            problems.append(f"{rel}: title が空")
        elif len(pg.title) > 70:
            problems.append(f"{rel}: title が長い（{len(pg.title)} 文字）")
        d = pg.meta.get("description", "")
        if not (50 <= len(d) <= 160) and not noindex:
            problems.append(f"{rel}: description は 50〜160 文字（今 {len(d)} 文字）")
        if pg.h1 != 1:
            problems.append(f"{rel}: h1 が {pg.h1} 個")
        if not noindex and not pg.links.get("canonical"):
            problems.append(f"{rel}: canonical がない")
        if not pg.meta.get("og:image"):
            problems.append(f"{rel}: og:image がない")
        types = []
        for raw in pg.ld:
            try:
                types.append(json.loads(raw).get("@type"))
            except json.JSONDecodeError as e:
                problems.append(f"{rel}: JSON-LD が壊れている ({e})")
        if (rel.parts[1] if rel.parts[0] == "en" and len(rel.parts) > 2 else rel.parts[0]) in ("articles", "ideas", "explore"):
            for t in ("BlogPosting", "BreadcrumbList"):
                if t not in types:
                    problems.append(f"{rel}: JSON-LD の {t} がない")
        for h in pg.hrefs:
            if h.startswith(("#", "mailto:")) or urlparse(h).scheme in ("http", "https"):
                if h.startswith(BASE):
                    problems.append(f"{rel}: サイト内リンクは / から始める相対パスにする: {h}")
                continue
            if not h.startswith("/"):
                problems.append(f"{rel}: サイト内リンクは / から始める: {h}")
                continue
            if re.search(r"\.html($|[#?])", h):
                problems.append(f"{rel}: .html 付きのサイト内リンク（リダイレクトになる）: {h}")
            if target(h) is None:
                problems.append(f"{rel}: リンク切れ: {h}")

    sm = (SITE / "sitemap.xml").read_text(encoding="utf-8") if (SITE / "sitemap.xml").exists() else ""
    if not sm:
        problems.append("sitemap.xml がない")
    for loc in re.findall(r"<loc>(.*?)</loc>", sm):
        f = target(urlparse(loc).path)
        if f is None:
            problems.append(f"sitemap: 存在しない URL {loc}")
            continue
        pg = pages.get(f)
        if pg and "noindex" in pg.meta.get("robots", ""):
            problems.append(f"sitemap: noindex のページが入っている {loc}")
        elif pg and pg.links.get("canonical") != loc:
            problems.append(f"sitemap: canonical と一致しない {loc} != {pg.links.get('canonical')}")
    if "Sitemap:" not in (SITE / "robots.txt").read_text() if (SITE / "robots.txt").exists() else True:
        problems.append("robots.txt に Sitemap: がない")

    css = (SITE / "style.css").read_text() if (SITE / "style.css").exists() else ""
    if re.search(r"gradient|blur\(|text-shadow", css):
        problems.append("style.css にデザイン規約違反（gradient / blur / text-shadow）")

    problems += check_series()

    # 英語版の原稿と図が日本語版とそろっているか（翻訳がない・古いも問題として数える）
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import check_translations  # noqa: E402
    problems += check_translations.run()

    for p in problems:
        print(p)
    print(f"checked {len(pages)} pages: {len(problems)} problems", file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())

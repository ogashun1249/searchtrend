#!/usr/bin/env python3
"""content/articles/*.md と config/site.json から site/ を丸ごと作り直す。

  pip install -r requirements.txt
  python3 scripts/build_site.py

記事の本文は次の h2 で区切られている前提で、それぞれを色分けしたブロックにする:
  ## 解説 / ## 技術のしくみ / ## 実践 / ## まとめ / ## 参考リンク
冒頭の「> **この記事のポイント**」の引用は要点ボックスになる。
コードブロックは ```{ .go title="app/route.go" } でファイル名つきの枠になる。
「### 環境と依存関係」の直後の表は依存関係ボックスになる。

出力: index.html, articles.html, articles/<slug>.html, category/<slug>.html, tags/<tag>.html,
      about.html, privacy.html, style.css, site.js, feed.xml, sitemap.xml, robots.txt, ads.txt（AdSense 設定時のみ）
"""
import datetime as dt
import html
import json
import re
import shutil
import sys
from pathlib import Path

import markdown

sys.path.insert(0, str(Path(__file__).resolve().parent))
import frontmatter  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "site"
CFG = json.loads((ROOT / "config/site.json").read_text())
BASE = CFG["base_url"].rstrip("/")
CATS = CFG.get("categories", [])
CAT = {c["slug"]: c for c in CATS}
E = html.escape
TODAY = dt.date.today()

# 本文の区分（h2 の見出し → 表示名と色のクラス）
PARTS = [
    ("解説", "explain", "解説"),
    ("技術のしくみ", "tech", "技術のしくみ"),
    ("実践", "practice", "実践"),
    ("まとめ", "summary", "まとめ"),
    ("参考リンク", "refs", "参考リンク"),
]


# ---------- 共通レイアウト ----------

def adsense_head() -> str:
    c = CFG.get("adsense_client", "").strip()
    if not c:
        return ""
    return (f'<meta name="google-adsense-account" content="{E(c)}">\n'
            f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={E(c)}" '
            f'crossorigin="anonymous"></script>')


def page(title: str, body: str, *, desc: str = "", path: str = "", root: str = "", og_type: str = "website",
         extra_head: str = "", body_class: str = "") -> str:
    full_title = title if title == CFG["title"] else f"{title} | {CFG['title']}"
    url = f"{BASE}/{path}"
    nav = "".join(f'<a href="{root}category/{E(c["slug"])}.html">{E(c["name"])}</a>' for c in CATS)
    return f"""<!DOCTYPE html>
<html lang="{CFG.get('language', 'ja')}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(full_title)}</title>
<meta name="description" content="{E(desc or CFG['tagline'])}">
<link rel="canonical" href="{E(url)}">
<meta property="og:title" content="{E(full_title)}">
<meta property="og:description" content="{E(desc or CFG['tagline'])}">
<meta property="og:type" content="{og_type}">
<meta property="og:url" content="{E(url)}">
<meta property="og:site_name" content="{E(CFG['title'])}">
<meta name="twitter:card" content="summary">
<link rel="alternate" type="application/atom+xml" title="{E(CFG['title'])}" href="{root}feed.xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@400;500;700;900&family=BIZ+UDGothic:wght@400;700&display=swap">
<link rel="stylesheet" href="{root}style.css">
{extra_head}
{adsense_head()}
</head>
<body class="{body_class}">
<header class="hd">
  <div class="wrap hd-in">
    <a class="logo" href="{root}index.html">{E(CFG['title'])}</a>
    <nav class="gnav" aria-label="カテゴリー">{nav}</nav>
    <a class="hd-all" href="{root}articles.html">記事一覧</a>
  </div>
</header>
<main class="wrap">
{body}
</main>
<footer class="ft">
  <div class="wrap ft-in">
    <div><p class="ft-logo">{E(CFG['title'])}</p><p>{E(CFG['tagline'])}</p></div>
    <div><p class="ft-h">カテゴリー</p>{nav}</div>
    <div><p class="ft-h">サイト情報</p><a href="{root}articles.html">記事一覧</a><a href="{root}about.html">運営者情報</a>
    <a href="{root}privacy.html">プライバシーポリシー</a><a href="{root}feed.xml">RSS</a></div>
  </div>
  <p class="wrap ft-copy">© {TODAY.year} {E(CFG['author'])}</p>
</footer>
<script src="{root}site.js" defer></script>
</body>
</html>
"""


# ---------- 記事の読み込みと変換 ----------

LIST_RE = re.compile(r"^(>\s?)?\s*([-*+]|\d+\.)\s")


def fix_lists(md_text: str) -> str:
    """Python-Markdown は段落の直後の箇条書きを認識しないので、間に空行を入れる（コード内は触らない）。"""
    out, in_code, prev = [], False, ""
    for line in md_text.split("\n"):
        if line.lstrip().startswith("```"):
            in_code = not in_code
        if not in_code and LIST_RE.match(line) and prev.strip() not in ("", ">") \
                and not LIST_RE.match(prev) and not prev.lstrip().startswith("```"):
            out.append(">" if line.startswith(">") else "")
        out.append(line)
        prev = line
    return "\n".join(out)


LANG_NAME = {"go": "Go", "ts": "TypeScript", "typescript": "TypeScript", "js": "JavaScript", "javascript": "JavaScript",
             "py": "Python", "python": "Python", "bash": "ターミナル", "sh": "ターミナル", "shell": "ターミナル",
             "console": "ターミナル", "json": "JSON", "yaml": "YAML", "toml": "TOML", "rust": "Rust", "html": "HTML",
             "css": "CSS", "sql": "SQL", "text": "出力", "txt": "出力", "diff": "差分"}


def code_blocks(h: str) -> str:
    """<pre><code> をファイル名・言語・コピーボタンつきの枠にする。"""
    def repl(m):
        attrs, code = m.group(1), m.group(2)
        lang = re.search(r'class="language-([\w+#.-]+)"', attrs)
        title = re.search(r'title="([^"]*)"', attrs)
        lang_s = lang.group(1).lower() if lang else ""
        label = title.group(1) if title else LANG_NAME.get(lang_s, lang_s.upper() or "コード")
        kind = "out" if lang_s in ("text", "txt") else ("term" if lang_s in ("bash", "sh", "shell", "console") else "src")
        return (f'<figure class="code {kind}"><figcaption><span class="fname">{label}</span>'
                f'<button type="button" class="copy" aria-label="コードをコピー">コピー</button></figcaption>'
                f'<pre><code{attrs}>{code}</code></pre></figure>')
    return re.sub(r'<pre><code([^>]*)>(.*?)</code></pre>', repl, h, flags=re.S)


def keypoints(h: str) -> str:
    m = re.search(r'<blockquote>\s*<p><strong>この記事のポイント</strong></p>(.*?)</blockquote>', h, flags=re.S)
    if not m:
        return h
    inner = re.sub(r'<li><strong>(.*?)</strong>\s*[:：]\s*', r'<li><span class="k">\1</span><span class="v">', m.group(1))
    inner = re.sub(r'(<span class="v">.*?)</li>', r'\1</span></li>', inner, flags=re.S)
    box = f'<section class="points" aria-label="この記事のポイント"><h2 class="points-h">この記事のポイント</h2>{inner}</section>'
    return h[:m.start()] + box + h[m.end():]


def deps_box(h: str) -> str:
    h = re.sub(r'(<h3 id="[^"]*">環境と依存関係</h3>\s*)<table>', r'\1<table class="deps">', h)
    # 表は横にはみ出さないよう枠で包む
    return re.sub(r'(<table[^>]*>.*?</table>)', r'<div class="tbl">\1</div>', h, flags=re.S)


def split_parts(h: str) -> tuple[str, str, list[tuple[str, str]]]:
    """本文を「最初の h2 より前」と、PARTS ごとの <section> に分ける。"""
    chunks = re.split(r'(?=<h2 id="[^"]*">)', h)
    head, sections, toc = chunks[0], [], []
    for ch in chunks[1:]:
        m = re.match(r'<h2 id="([^"]*)">(.*?)</h2>', ch, flags=re.S)
        heading = re.sub(r"<[^>]+>", "", m.group(2)).strip()
        cls, label = "other", heading
        for prefix, c, lab in PARTS:
            if heading.startswith(prefix):
                cls, label = c, lab
                break
        sub = heading[len(label):].lstrip("：: ") if heading.startswith(label) else ""
        inner = ch[m.end():]
        title = f'<h2 id="{m.group(1)}"><span class="part-label">{E(label)}</span>' + \
                (f'<span class="part-sub">{E(sub)}</span>' if sub else "") + "</h2>"
        sections.append(f'<section class="part part-{cls}">{title}{inner}</section>')
        toc.append((m.group(1), label, cls))
    return head, "".join(sections), toc


def load_articles() -> list[dict]:
    arts = []
    for p in sorted((ROOT / "content/articles").glob("*.md")):
        meta, body = frontmatter.read(p)
        if meta.get("draft") == "true":
            continue
        tags = meta.get("tags") or []
        if isinstance(tags, str):
            tags = [tags]
        md = markdown.Markdown(extensions=["fenced_code", "attr_list", "tables", "toc", "sane_lists"],
                               extension_configs={"toc": {"permalink": False}})
        h = md.convert(fix_lists(body))
        h = re.sub(r'<a href="(https?://[^"]+)"', r'<a href="\1" target="_blank" rel="noopener"', h)
        h = keypoints(deps_box(code_blocks(h)))
        head, parts, toc = split_parts(h)
        plain = re.sub(r"```.*?```", "", body, flags=re.S)
        arts.append({**meta, "tags": tags, "head": head, "parts": parts, "toc": toc,
                     "minutes": max(1, round(len(re.sub(r"\s", "", plain)) / 500))})
    arts.sort(key=lambda a: (a.get("date", ""), a.get("slug", "")), reverse=True)
    return arts


# ---------- 部品 ----------

def is_new(a: dict) -> bool:
    try:
        return (TODAY - dt.date.fromisoformat(a.get("date", ""))).days <= 7
    except ValueError:
        return False


def slugify(t: str) -> str:
    s = re.sub(r"[^\w\-]+", "-", t.strip().lower()).strip("-")
    return s or "tag"


def tag_links(tags: list[str], root: str) -> str:
    return "".join(f'<a class="tag" href="{root}tags/{E(slugify(t))}.html">{E(t)}</a>' for t in tags)


def cat_badge(a: dict, root: str) -> str:
    cat = CAT.get(a.get("category", ""))
    return f'<a class="badge" href="{root}category/{E(cat["slug"])}.html">{E(cat["name"])}</a>' if cat else ""


def card(a: dict, root: str, big: bool = False) -> str:
    new = '<span class="new">NEW</span>' if is_new(a) else ""
    level = f'<span class="level">{E(a["level"])}</span>' if a.get("level") else ""
    return (f'<article class="card{" big" if big else ""}">'
            f'<div class="card-meta">{cat_badge(a, root)}{level}{new}</div>'
            f'<h3><a href="{root}articles/{E(a["slug"])}.html">{E(a["title"])}</a></h3>'
            f'<p>{E(a.get("description", ""))}</p>'
            f'<div class="card-foot"><time>{E(a.get("date", ""))}</time><span>約{a["minutes"]}分</span></div></article>')


def affiliate_block(a: dict) -> str:
    text = (" ".join(a["tags"]) + " " + a["parts"]).lower()
    items = [f for f in CFG.get("affiliates", [])
             if f.get("url") and any(k.lower() in text for k in f.get("keywords", []))]
    if not items:
        return ""
    lis = "".join(f'<li><a href="{E(f["url"])}" target="_blank" rel="sponsored noopener">{E(f["text"])}</a>'
                  f'<span>{E(f["name"])}</span></li>' for f in items)
    return f'<aside class="aff"><p class="aff-h">関連リンク（PR）</p><ul>{lis}</ul></aside>'


def ad_slot() -> str:
    if not CFG.get("adsense_client"):
        return ""
    return ('<div class="ad"><ins class="adsbygoogle" style="display:block" '
            f'data-ad-client="{E(CFG["adsense_client"])}" data-ad-format="auto" data-full-width-responsive="true"></ins>'
            '<script>(adsbygoogle = window.adsbygoogle || []).push({});</script></div>')


def share(a: dict) -> str:
    from urllib.parse import quote
    url = f"{BASE}/articles/{a['slug']}.html"
    return (f'<div class="share"><span>シェア</span>'
            f'<a href="https://x.com/intent/post?text={quote(a["title"])}&url={quote(url)}" target="_blank" rel="noopener">X</a>'
            f'<a href="https://b.hatena.ne.jp/entry/{quote(url.split("://", 1)[1])}" target="_blank" rel="noopener">はてなブックマーク</a></div>')


# ---------- ページ ----------

def article_page(a: dict, arts: list[dict]) -> str:
    cat = CAT.get(a.get("category", ""))
    crumb = ('<nav class="crumb" aria-label="パンくずリスト"><a href="../index.html">ホーム</a>'
             + (f'<a href="../category/{E(cat["slug"])}.html">{E(cat["name"])}</a>' if cat else "")
             + f'<span aria-current="page">{E(a["title"])}</span></nav>')
    toc = "".join(f'<li class="toc-{c}"><a href="#{E(i)}">{E(lab)}</a></li>' for i, lab, c in a["toc"])
    others = sorted([o for o in arts if o is not a],
                    key=lambda o: (o.get("category") != a.get("category"), -len(set(o["tags"]) & set(a["tags"]))))
    related = "".join(card(o, "../") for o in others[:3])
    level = f'<span class="level">{E(a["level"])}</span>' if a.get("level") else ""
    return f"""{crumb}
<div class="art">
<article class="post">
  <header class="post-hd">
    <div class="card-meta">{cat_badge(a, '../')}{level}</div>
    <h1>{E(a['title'])}</h1>
    <p class="post-meta"><time>{E(a.get('date', ''))}</time><span>約{a['minutes']}分で読めます</span></p>
    <div class="tags">{tag_links(a['tags'], '../')}</div>
    <p class="pr">{E(CFG['affiliate_disclosure'])}</p>
  </header>
  <div class="body">
  {a['head']}
  {ad_slot()}
  {a['parts']}
  </div>
  {ad_slot()}
  {affiliate_block(a)}
  {share(a)}
</article>
<aside class="side"><nav class="toc" aria-label="目次"><p class="toc-h">目次</p><ol>{toc}</ol></nav></aside>
</div>
{('<section class="more"><h2 class="sec-h">次に読む</h2><div class="grid">' + related + '</div></section>') if related else ''}"""


def build() -> None:
    if OUT.exists():
        shutil.rmtree(OUT)
    for d in ["articles", "tags", "category"]:
        (OUT / d).mkdir(parents=True)
    shutil.copy(ROOT / "scripts/style.css", OUT / "style.css")
    shutil.copy(ROOT / "scripts/site.js", OUT / "site.js")
    (OUT / ".nojekyll").write_text("")

    arts = load_articles()

    for a in arts:
        ld = {"@context": "https://schema.org", "@type": "BlogPosting", "headline": a["title"],
              "datePublished": a.get("date"), "dateModified": a.get("updated", a.get("date")),
              "description": a.get("description", ""), "author": {"@type": "Organization", "name": CFG["author"]},
              "mainEntityOfPage": f"{BASE}/articles/{a['slug']}.html"}
        extra = f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>'
        (OUT / "articles" / f"{a['slug']}.html").write_text(
            page(a["title"], article_page(a, arts), desc=a.get("description", ""), path=f"articles/{a['slug']}.html",
                 root="../", og_type="article", extra_head=extra, body_class="is-article"), encoding="utf-8")

    def count(slug):
        return sum(1 for a in arts if a.get("category") == slug)

    if arts:
        latest = "".join(card(a, "") for a in arts[1:7])
        cats = "".join(f'<a class="cat" href="category/{E(c["slug"])}.html"><b>{E(c["name"])}</b>'
                       f'<span>{count(c["slug"])}本</span></a>' for c in CATS if count(c["slug"]))
        home = f"""<section class="top">
  <div class="top-main"><h2 class="sec-h">最新記事</h2>{card(arts[0], "", big=True)}</div>
  <div class="top-side"><h2 class="sec-h">カテゴリー</h2><div class="cats">{cats}</div>
  <a class="btn" href="articles.html">すべての記事を見る</a></div>
</section>
{('<section><h2 class="sec-h">新着記事</h2><div class="grid">' + latest + '</div></section>') if latest else ''}"""
    else:
        home = '<p class="empty">記事はまだありません。</p>'
    (OUT / "index.html").write_text(page(CFG["title"], f'<h1 class="sr">{E(CFG["title"])}</h1>{home}', path=""),
                                    encoding="utf-8")

    allcards = "".join(card(a, "") for a in arts)
    (OUT / "articles.html").write_text(page("記事一覧", f'<h1 class="pg-h">記事一覧<span>{len(arts)}本</span></h1>'
                                       f'<div class="grid">{allcards}</div>', path="articles.html"), encoding="utf-8")
    for c in CATS:
        items = [a for a in arts if a.get("category") == c["slug"]]
        inner = "".join(card(a, "../") for a in items) or '<p class="empty">このカテゴリーの記事はまだありません。</p>'
        (OUT / "category" / f"{c['slug']}.html").write_text(
            page(c["name"], f'<nav class="crumb"><a href="../index.html">ホーム</a><span aria-current="page">{E(c["name"])}</span></nav>'
                 f'<h1 class="pg-h">{E(c["name"])}<span>{len(items)}本</span></h1><p class="pg-sub">{E(c["desc"])}</p>'
                 f'<div class="grid">{inner}</div>', desc=c["desc"], path=f"category/{c['slug']}.html", root="../"),
            encoding="utf-8")

    tags: dict[str, list] = {}
    for a in arts:
        for t in a["tags"]:
            tags.setdefault(t, []).append(a)
    for t, items in tags.items():
        body = f'<h1 class="pg-h">#{E(t)}<span>{len(items)}本</span></h1><div class="grid">{"".join(card(a, "../") for a in items)}</div>'
        (OUT / "tags" / f"{slugify(t)}.html").write_text(
            page(f"#{t} の記事", body, path=f"tags/{slugify(t)}.html", root="../"), encoding="utf-8")

    about = f"""<article class="doc"><h1 class="pg-h">運営者情報</h1>
<table><tr><th>サイト名</th><td>{E(CFG['title'])}</td></tr><tr><th>運営</th><td>{E(CFG['author'])}</td></tr>
<tr><th>内容</th><td>ソフトウェアの公式アップデート、ITニュース、Qiita、Reddit で話題の技術を実際に動かし、日本語で解説しています。</td></tr>
<tr><th>記事の作り方</th><td>AI（Claude）を使って調査・検証・執筆し、出典と検証記録に照らして確認しています。</td></tr></table>
</article>"""
    (OUT / "about.html").write_text(page("運営者情報", about, path="about.html"), encoding="utf-8")

    notfound = ('<article class="doc"><h1 class="pg-h">ページが見つかりません</h1>'
                '<p>URL が変わったか、削除された可能性があります。</p><a class="btn" href="/articles.html">記事一覧へ</a></article>')
    (OUT / "404.html").write_text(page("ページが見つかりません", notfound, path="404.html", root="/"), encoding="utf-8")

    privacy = f"""<article class="doc"><h1 class="pg-h">プライバシーポリシー</h1>
<h2>広告について</h2>
<p>当サイトでは第三者配信の広告サービス（Google AdSense）を利用する場合があります。広告配信事業者は、ユーザーの興味に応じた広告を表示するために Cookie を使用することがあります。詳しくは<a href="https://policies.google.com/technologies/ads?hl=ja" target="_blank" rel="noopener">Google の広告に関するポリシー</a>をご覧ください。</p>
<h2>アフィリエイトについて</h2>
<p>当サイトはアフィリエイトプログラムに参加しており、記事内のリンクを経由して商品が購入された場合に紹介料を受け取ることがあります。</p>
<h2>アクセス解析について</h2>
<p>当サイトはアクセス解析ツールを利用する場合があります。データは匿名で収集され、個人を特定するものではありません。</p>
<h2>免責事項</h2>
<p>掲載内容は執筆時点の情報に基づきます。正確性には努めていますが、その内容を保証するものではありません。</p>
<p>制定日：{TODAY.isoformat()}</p></article>"""
    (OUT / "privacy.html").write_text(page("プライバシーポリシー", privacy, path="privacy.html"), encoding="utf-8")

    now = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    entries = "".join(
        f"<entry><title>{E(a['title'])}</title><link href=\"{BASE}/articles/{E(a['slug'])}.html\"/>"
        f"<id>{BASE}/articles/{E(a['slug'])}.html</id><updated>{E(a.get('date', ''))}T00:00:00Z</updated>"
        f"<summary>{E(a.get('description', ''))}</summary></entry>" for a in arts[:30])
    (OUT / "feed.xml").write_text(
        f'<?xml version="1.0" encoding="utf-8"?><feed xmlns="http://www.w3.org/2005/Atom">'
        f'<title>{E(CFG["title"])}</title><link href="{BASE}/"/><id>{BASE}/</id><updated>{now}</updated>'
        f'{entries}</feed>', encoding="utf-8")
    urls = [f"{BASE}/", f"{BASE}/articles.html", f"{BASE}/about.html", f"{BASE}/privacy.html"] + \
           [f"{BASE}/category/{c['slug']}.html" for c in CATS] + \
           [f"{BASE}/articles/{a['slug']}.html" for a in arts]
    (OUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="utf-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' +
        "".join(f"<url><loc>{E(u)}</loc></url>" for u in urls) + "</urlset>", encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
    client = CFG.get("adsense_client", "").strip()
    if client:
        (OUT / "ads.txt").write_text(f"google.com, {client.replace('ca-', '')}, DIRECT, f08c47fec0942fa0\n")

    print(f"built {len(arts)} articles, {len(tags)} tags -> {OUT.relative_to(ROOT)}/")


if __name__ == "__main__":
    build()

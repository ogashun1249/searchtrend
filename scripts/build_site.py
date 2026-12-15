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
      about.html, privacy.html, 404.html, style.css, site.js, scripts/assets/*（og.png など）,
      feed.xml, sitemap.xml, robots.txt, ads.txt（AdSense 設定時のみ）

URL は拡張子なし（/articles/<slug>）。Cloudflare が /foo.html を /foo へリダイレクトするため、
canonical・sitemap・内部リンクはすべてこの形にそろえる。
"""
import datetime as dt
import html
import json
import re
import shutil
import sys
from pathlib import Path

import markdown
from markdown.extensions.toc import slugify_unicode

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
# URL は拡張子なしで扱う。Cloudflare の html_handling（auto-trailing-slash）は /foo.html を
# /foo へ 307 リダイレクトするので、canonical・sitemap・内部リンクはすべて /foo の形にそろえる。

OG_IMAGE = f"{BASE}/og.png"


def url(path: str) -> str:
    """サイト内パス（"" / "articles/foo" など）を正規の絶対 URL にする。"""
    return f"{BASE}/{path}" if path else f"{BASE}/"


def clean_links(h: str) -> str:
    """サイト内リンクの .html を取り、/index を / にする（原稿に .html 付きで書かれていても直す）。"""
    h = re.sub(r'href="(/[^"#?]*?)\.html([#?][^"]*)?"', lambda m: f'href="{m.group(1)}{m.group(2) or ""}"', h)
    return re.sub(r'href="/index([#?][^"]*)?"', lambda m: f'href="/{m.group(1) or ""}"', h)


def ld(obj) -> str:
    return f'<script type="application/ld+json">{json.dumps(obj, ensure_ascii=False)}</script>'


def breadcrumb_ld(items: list[tuple[str, str]]) -> dict:
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": url(p)}
                                for i, (n, p) in enumerate(items)]}


def adsense_head() -> str:
    c = CFG.get("adsense_client", "").strip()
    if not c:
        return ""
    return (f'<meta name="google-adsense-account" content="{E(c)}">\n'
            f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={E(c)}" '
            f'crossorigin="anonymous"></script>')


def gtm_head() -> str:
    """Google タグマネージャーの公式スニペット（head の先頭に置く）。"""
    g = CFG.get("gtm_id", "").strip()
    if not g:
        return ""
    return ("<!-- Google Tag Manager -->\n<script>(function(w,d,s,l,i){w[l]=w[l]||[];w[l].push({'gtm.start':\n"
            "new Date().getTime(),event:'gtm.js'});var f=d.getElementsByTagName(s)[0],\n"
            "j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src=\n"
            "'https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);\n"
            f"}})(window,document,'script','dataLayer','{E(g)}');</script>\n<!-- End Google Tag Manager -->")


def gtm_body() -> str:
    g = CFG.get("gtm_id", "").strip()
    if not g:
        return ""
    return (f'<!-- Google Tag Manager (noscript) -->\n<noscript><iframe src="https://www.googletagmanager.com/ns.html?id={E(g)}" '
            'height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>\n'
            '<!-- End Google Tag Manager (noscript) -->')


def verification_head() -> str:
    v = CFG.get("site_verification", {})
    out = []
    if v.get("google"):
        out.append(f'<meta name="google-site-verification" content="{E(v["google"])}">')
    if v.get("bing"):
        out.append(f'<meta name="msvalidate.01" content="{E(v["bing"])}">')
    return "\n".join(out)


def page(title: str, body: str, *, desc: str = "", path: str = "", og_type: str = "website",
         extra_head: str = "", body_class: str = "", noindex: bool = False, full_title: str = "") -> str:
    full_title = full_title or (title if title == CFG["title"] else f"{title} | {CFG['title']}")
    desc = desc or CFG.get("description") or CFG["tagline"]
    nav = "".join(f'<a href="/category/{E(c["slug"])}">{E(c["name"])}</a>' for c in CATS)
    head_url = (f'<meta name="robots" content="noindex,follow">' if noindex
                else f'<link rel="canonical" href="{E(url(path))}">')
    return clean_links(f"""<!DOCTYPE html>
<html lang="{CFG.get('language', 'ja')}">
<head>
<meta charset="utf-8">
{gtm_head()}
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(full_title)}</title>
<meta name="description" content="{E(desc)}">
{head_url}
<meta property="og:title" content="{E(full_title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:type" content="{og_type}">
<meta property="og:url" content="{E(url(path))}">
<meta property="og:site_name" content="{E(CFG['title'])}">
<meta property="og:locale" content="ja_JP">
<meta property="og:image" content="{OG_IMAGE}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/icon.png">
<link rel="alternate" type="application/atom+xml" title="{E(CFG['title'])}" href="/feed.xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@400;500;700;900&family=BIZ+UDGothic:wght@400;700&display=swap">
<link rel="stylesheet" href="/style.css">
{extra_head}
{verification_head()}
{adsense_head()}
</head>
<body class="{body_class}">
{gtm_body()}
<header class="hd">
  <div class="wrap hd-in">
    <a class="logo" href="/">{E(CFG['title'])}</a>
    <nav class="gnav" aria-label="カテゴリー">{nav}</nav>
    <a class="hd-all" href="/articles">記事一覧</a>
  </div>
</header>
<main class="wrap">
{body}
</main>
<footer class="ft">
  <div class="wrap ft-in">
    <div><p class="ft-logo">{E(CFG['title'])}</p><p>{E(CFG['tagline'])}</p></div>
    <div><p class="ft-h">カテゴリー</p>{nav}</div>
    <div><p class="ft-h">サイト情報</p><a href="/articles">記事一覧</a><a href="/about">運営者情報</a>
    <a href="/privacy">プライバシーポリシー</a><a href="/feed.xml">RSS</a></div>
  </div>
  <p class="wrap ft-copy">© {TODAY.year} {E(CFG['author'])}</p>
</footer>
<script src="/site.js" defer></script>
</body>
</html>
""")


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
                               extension_configs={"toc": {"permalink": False, "slugify": slugify_unicode}})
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


def tag_links(tags: list[str]) -> str:
    return "".join(f'<a class="tag" href="/tags/{E(slugify(t))}">{E(t)}</a>' for t in tags)


def cat_badge(a: dict) -> str:
    cat = CAT.get(a.get("category", ""))
    return f'<a class="badge" href="/category/{E(cat["slug"])}">{E(cat["name"])}</a>' if cat else ""


def card(a: dict, big: bool = False) -> str:
    new = '<span class="new">NEW</span>' if is_new(a) else ""
    level = f'<span class="level">{E(a["level"])}</span>' if a.get("level") else ""
    return (f'<article class="card{" big" if big else ""}">'
            f'<div class="card-meta">{cat_badge(a)}{level}{new}</div>'
            f'<h3><a href="/articles/{E(a["slug"])}">{E(a["title"])}</a></h3>'
            f'<p>{E(a.get("description", ""))}</p>'
            f'<div class="card-foot"><time datetime="{E(a.get("date", ""))}">{E(a.get("date", ""))}</time>'
            f'<span>約{a["minutes"]}分</span></div></article>')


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
    url = f"{BASE}/articles/{a['slug']}"
    return (f'<div class="share"><span>シェア</span>'
            f'<a href="https://x.com/intent/post?text={quote(a["title"])}&url={quote(url)}" target="_blank" rel="noopener">X</a>'
            f'<a href="https://b.hatena.ne.jp/entry/{quote(url.split("://", 1)[1])}" target="_blank" rel="noopener">はてなブックマーク</a></div>')


# ---------- ページ ----------

def article_page(a: dict, arts: list[dict]) -> str:
    cat = CAT.get(a.get("category", ""))
    crumb = ('<nav class="crumb" aria-label="パンくずリスト"><a href="/">ホーム</a>'
             + (f'<a href="/category/{E(cat["slug"])}">{E(cat["name"])}</a>' if cat else "")
             + f'<span aria-current="page">{E(a["title"])}</span></nav>')
    toc = "".join(f'<li class="toc-{c}"><a href="#{E(i)}">{E(lab)}</a></li>' for i, lab, c in a["toc"])
    others = sorted([o for o in arts if o is not a],
                    key=lambda o: (o.get("category") != a.get("category"), -len(set(o["tags"]) & set(a["tags"]))))
    related = "".join(card(o) for o in others[:3])
    level = f'<span class="level">{E(a["level"])}</span>' if a.get("level") else ""
    updated = (f'<span>更新 <time datetime="{E(a["updated"])}">{E(a["updated"])}</time></span>'
               if a.get("updated") and a.get("updated") != a.get("date") else "")
    return f"""{crumb}
<div class="art">
<article class="post">
  <header class="post-hd">
    <div class="card-meta">{cat_badge(a)}{level}</div>
    <h1>{E(a['title'])}</h1>
    <p class="post-meta"><time datetime="{E(a.get('date', ''))}">{E(a.get('date', ''))}</time>{updated}<span>約{a['minutes']}分で読めます</span></p>
    <div class="tags">{tag_links(a['tags'])}</div>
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


def article_ld(a: dict) -> list[dict]:
    cat = CAT.get(a.get("category", ""))
    org = {"@type": "Organization", "name": CFG["author"], "url": url("about")}
    post = {"@context": "https://schema.org", "@type": "BlogPosting", "headline": a["title"],
            "description": a.get("description", ""), "image": [OG_IMAGE],
            "datePublished": a.get("date"), "dateModified": a.get("updated") or a.get("date"),
            "inLanguage": CFG.get("language", "ja"), "author": org,
            "publisher": {**org, "logo": {"@type": "ImageObject", "url": f"{BASE}/icon.png"}},
            "mainEntityOfPage": url(f"articles/{a['slug']}"),
            "keywords": ([a["keyword"]] if a.get("keyword") else []) + a["tags"]}
    if cat:
        post["articleSection"] = cat["name"]
    crumbs = [("ホーム", "")] + ([(cat["name"], f"category/{cat['slug']}")] if cat else []) + \
             [(a["title"], f"articles/{a['slug']}")]
    return [post, breadcrumb_ld(crumbs)]


def build() -> None:
    if OUT.exists():
        shutil.rmtree(OUT)
    for d in ["articles", "tags", "category"]:
        (OUT / d).mkdir(parents=True)
    shutil.copy(ROOT / "scripts/style.css", OUT / "style.css")
    shutil.copy(ROOT / "scripts/site.js", OUT / "site.js")
    for f in (ROOT / "scripts/assets").glob("*"):
        shutil.copy(f, OUT / f.name)

    arts = load_articles()
    sitemap: list[tuple[str, str]] = []  # (path, lastmod)

    def lastmod(items):
        return max((a.get("updated") or a.get("date", "") for a in items), default=TODAY.isoformat())

    def write(rel: str, text: str):
        (OUT / rel).write_text(text, encoding="utf-8")

    for a in arts:
        extra = "".join(ld(o) for o in article_ld(a)) + \
            f'<meta property="article:published_time" content="{E(a.get("date", ""))}">' + \
            f'<meta property="article:modified_time" content="{E(a.get("updated") or a.get("date", ""))}">'
        write(f"articles/{a['slug']}.html",
              page(a["title"], article_page(a, arts), desc=a.get("description", ""), path=f"articles/{a['slug']}",
                   og_type="article", extra_head=extra, body_class="is-article"))
        sitemap.append((f"articles/{a['slug']}", a.get("updated") or a.get("date", "")))

    def count(slug):
        return sum(1 for a in arts if a.get("category") == slug)

    if arts:
        latest = "".join(card(a) for a in arts[1:7])
        cats = "".join(f'<a class="cat" href="/category/{E(c["slug"])}"><b>{E(c["name"])}</b>'
                       f'<span>{count(c["slug"])}本</span></a>' for c in CATS if count(c["slug"]))
        home = f"""<section class="top">
  <div class="top-main"><h2 class="sec-h">最新記事</h2>{card(arts[0], big=True)}</div>
  <div class="top-side"><h2 class="sec-h">カテゴリー</h2><div class="cats">{cats}</div>
  <a class="btn" href="/articles">すべての記事を見る</a></div>
</section>
{('<section><h2 class="sec-h">新着記事</h2><div class="grid">' + latest + '</div></section>') if latest else ''}"""
    else:
        home = '<p class="empty">記事はまだありません。</p>'
    site_ld = {"@context": "https://schema.org", "@type": "WebSite", "name": CFG["title"], "url": url(""),
               "inLanguage": CFG.get("language", "ja"), "description": CFG.get("description") or CFG["tagline"],
               "publisher": {"@type": "Organization", "name": CFG["author"], "url": url("about")}}
    write("index.html", page(CFG["title"], f'<h1 class="sr">{E(CFG["title"])}</h1>{home}', path="",
                             full_title=f"{CFG['title']}｜{CFG['tagline']}", extra_head=ld(site_ld),
                             desc=CFG.get("description", "")))
    sitemap.append(("", lastmod(arts)))

    allcards = "".join(card(a) for a in arts)
    write("articles.html", page("記事一覧", f'<h1 class="pg-h">記事一覧<span>{len(arts)}本</span></h1>'
                                f'<div class="grid">{allcards}</div>', path="articles",
                                desc=f"{CFG['title']}の全記事の一覧です。{CFG.get('description', '')}"))
    sitemap.append(("articles", lastmod(arts)))
    for c in CATS:
        items = [a for a in arts if a.get("category") == c["slug"]]
        inner = "".join(card(a) for a in items) or '<p class="empty">このカテゴリーの記事はまだありません。</p>'
        path = f"category/{c['slug']}"
        write(f"{path}.html", page(
            f"{c['name']}の記事一覧",
            f'<nav class="crumb" aria-label="パンくずリスト"><a href="/">ホーム</a><span aria-current="page">{E(c["name"])}</span></nav>'
            f'<h1 class="pg-h">{E(c["name"])}<span>{len(items)}本</span></h1><p class="pg-sub">{E(c["desc"])}</p>'
            f'<div class="grid">{inner}</div>',
            desc=f"{c['name']}（{c['desc']}）の新しい技術を、実際に動かして解説した記事の一覧です。", path=path,
            noindex=not items, extra_head=ld(breadcrumb_ld([("ホーム", ""), (c["name"], path)]))))
        if items:
            sitemap.append((path, lastmod(items)))

    # タグページは記事が2本以上あるものだけ検索に出す（1本だけのページは中身が薄い）
    tags: dict[str, list] = {}
    for a in arts:
        for t in a["tags"]:
            tags.setdefault(t, []).append(a)
    for t, items in tags.items():
        path = f"tags/{slugify(t)}"
        body = f'<h1 class="pg-h">#{E(t)}<span>{len(items)}本</span></h1><div class="grid">{"".join(card(a) for a in items)}</div>'
        write(f"{path}.html", page(f"{t} の記事一覧", body, path=path, noindex=len(items) < 2,
                                   desc=f"{t} に関する記事の一覧です。{CFG['tagline']}。"))
        if len(items) >= 2:
            sitemap.append((path, lastmod(items)))

    about = f"""<article class="doc"><h1 class="pg-h">運営者情報</h1>
<table><tr><th>サイト名</th><td>{E(CFG['title'])}</td></tr><tr><th>運営</th><td>{E(CFG['author'])}</td></tr>
<tr><th>内容</th><td>ソフトウェアの公式アップデート、ITニュース、Qiita、Reddit で話題の技術を実際に動かし、日本語で解説しています。</td></tr>
<tr><th>記事の作り方</th><td>AI（Claude）を使って調査・検証・執筆し、出典と検証記録に照らして確認しています。</td></tr></table>
</article>"""
    write("about.html", page("運営者情報", about, path="about", desc=f"{CFG['title']}の運営者情報です。話題の技術をどのように選び、実際に動かして検証し、出典を確かめて記事にしているかをまとめています。"))
    sitemap.append(("about", ""))

    notfound = ('<article class="doc"><h1 class="pg-h">ページが見つかりません</h1>'
                '<p>URL が変わったか、削除された可能性があります。</p><a class="btn" href="/articles">記事一覧へ</a></article>')
    write("404.html", page("ページが見つかりません", notfound, path="404", noindex=True))

    privacy = f"""<article class="doc"><h1 class="pg-h">プライバシーポリシー</h1>
<h2>広告について</h2>
<p>当サイトでは第三者配信の広告サービス（Google AdSense）を利用する場合があります。広告配信事業者は、ユーザーの興味に応じた広告を表示するために Cookie を使用することがあります。詳しくは<a href="https://policies.google.com/technologies/ads?hl=ja" target="_blank" rel="noopener">Google の広告に関するポリシー</a>をご覧ください。</p>
<h2>アフィリエイトについて</h2>
<p>当サイトはアフィリエイトプログラムに参加しており、記事内のリンクを経由して商品が購入された場合に紹介料を受け取ることがあります。</p>
<h2>アクセス解析について</h2>
<p>当サイトでは、Google が提供するアクセス解析ツール「Google アナリティクス」と、タグを管理する「Google タグマネージャー」を利用しています。Google アナリティクスはトラフィックデータの収集のために Cookie を使用しています。このデータは匿名で収集されており、個人を特定するものではありません。Cookie を無効にすることで収集を拒否できますので、お使いのブラウザの設定をご確認ください。詳しくは<a href="https://marketingplatform.google.com/about/analytics/terms/jp/" target="_blank" rel="noopener">Google アナリティクス利用規約</a>と<a href="https://policies.google.com/technologies/partner-sites?hl=ja" target="_blank" rel="noopener">Google のサービスを使用するサイトやアプリから収集した情報の Google による使用</a>をご覧ください。</p>
<h2>免責事項</h2>
<p>掲載内容は執筆時点の情報に基づきます。正確性には努めていますが、その内容を保証するものではありません。</p>
<p>制定日：{E(CFG.get('privacy_date', TODAY.isoformat()))}</p></article>"""
    write("privacy.html", page("プライバシーポリシー", privacy, path="privacy",
                               desc=f"{CFG['title']}のプライバシーポリシー（広告、アフィリエイト、アクセス解析）です。"))

    now = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    entries = "".join(
        f"<entry><title>{E(a['title'])}</title><link href=\"{url('articles/' + a['slug'])}\"/>"
        f"<id>{url('articles/' + a['slug'])}</id><updated>{E(a.get('updated') or a.get('date', ''))}T00:00:00Z</updated>"
        f"<summary>{E(a.get('description', ''))}</summary></entry>" for a in arts[:30])
    write("feed.xml",
          f'<?xml version="1.0" encoding="utf-8"?><feed xmlns="http://www.w3.org/2005/Atom">'
          f'<title>{E(CFG["title"])}</title><link href="{BASE}/"/><id>{BASE}/</id><updated>{now}</updated>'
          f'{entries}</feed>')
    write("sitemap.xml",
          '<?xml version="1.0" encoding="utf-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
          "".join(f"<url><loc>{E(url(p))}</loc>" + (f"<lastmod>{E(m)}</lastmod>" if m else "") + "</url>\n"
                  for p, m in sitemap) + "</urlset>\n")
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n")
    client = CFG.get("adsense_client", "").strip()
    if client:
        write("ads.txt", f"google.com, {client.replace('ca-', '')}, DIRECT, f08c47fec0942fa0\n")

    print(f"built {len(arts)} articles, {len(tags)} tags, {len(sitemap)} urls in sitemap -> {OUT.relative_to(ROOT)}/")


if __name__ == "__main__":
    build()

#!/usr/bin/env python3
"""content/articles/*.md と config/site.json から site/ を丸ごと作り直す。

  pip install -r requirements.txt
  python3 scripts/build_site.py

出力: index.html, articles/<slug>.html, tags/<tag>.html, about.html, privacy.html,
      style.css, feed.xml, sitemap.xml, robots.txt, ads.txt（AdSense 設定時のみ）, .nojekyll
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


def adsense_head() -> str:
    c = CFG.get("adsense_client", "").strip()
    if not c:
        return ""
    return (f'<meta name="google-adsense-account" content="{E(c)}">\n'
            f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={E(c)}" '
            f'crossorigin="anonymous"></script>')


def page(title: str, body: str, *, desc: str = "", path: str = "", root: str = "", og_type: str = "website",
         extra_head: str = "") -> str:
    full_title = title if title == CFG["title"] else f"{title} | {CFG['title']}"
    url = f"{BASE}/{path}"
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
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600&family=Noto+Sans+JP:wght@400;500;700&family=Space+Grotesk:wght@500;700&display=swap">
<link rel="stylesheet" href="{root}style.css">
{extra_head}
{adsense_head()}
</head>
<body>
<div class="progress" aria-hidden="true"></div>
<header class="site-header"><div class="wrap">
  <a class="brand" href="{root}index.html">{E(CFG['title'])}</a>
  <nav class="gnav" aria-label="メインメニュー">
    <a href="{root}index.html">ホーム</a>
    <a href="{root}articles.html">記事一覧</a>
    {"".join(f'<a href="{root}category/{E(c["slug"])}.html">{E(c["name"])}</a>' for c in CATS)}
    <a href="{root}about.html">このサイトについて</a>
  </nav>
</div></header>
<main class="wrap">
{body}
</main>
<footer class="site-footer"><div class="wrap fgrid">
  <div><p class="fbrand">{E(CFG['title'])}</p><p>{E(CFG['tagline'])}。話題の技術を毎週ひとつずつ、実際に動かして確かめています。</p></div>
  <div><p class="fh">カテゴリー</p>{"".join(f'<a href="{root}category/{E(c["slug"])}.html">{E(c["name"])}</a>' for c in CATS)}</div>
  <div><p class="fh">サイト情報</p><a href="{root}articles.html">記事一覧</a><a href="{root}about.html">このサイトについて</a>
  <a href="{root}privacy.html">プライバシーポリシー</a><a href="{root}feed.xml">RSS</a></div>
</div><div class="wrap copy">© {dt.date.today().year} {E(CFG['author'])}</div></footer>
</body>
</html>
"""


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


def load_articles() -> list[dict]:
    arts = []
    for p in sorted((ROOT / "content/articles").glob("*.md")):
        meta, body = frontmatter.read(p)
        if meta.get("draft") == "true":
            continue
        tags = meta.get("tags") or []
        if isinstance(tags, str):
            tags = [tags]
        md = markdown.Markdown(extensions=["fenced_code", "tables", "toc", "sane_lists"],
                               extension_configs={"toc": {"permalink": False}})
        body_html = md.convert(fix_lists(body))
        # 外部リンクは別タブ + nofollow ではなく noopener のみ（出典は信頼して張る）
        body_html = re.sub(r'<a href="(https?://[^"]+)"', r'<a href="\1" target="_blank" rel="noopener"', body_html)
        # 「この記事でわかること」の引用ブロックを要点カードにする
        body_html = re.sub(r'<blockquote>\s*<p><strong>この記事でわかること</strong></p>',
                           '<aside class="keypoints"><p>この記事でわかること</p>', body_html, count=1)
        if '<aside class="keypoints">' in body_html:
            i = body_html.index('<aside class="keypoints">')
            j = body_html.index('</blockquote>', i)
            body_html = body_html[:j] + '</aside>' + body_html[j + len('</blockquote>'):]
        # 上級者向けの小見出しに印を付ける
        body_html = re.sub(r'<h3 id="([^"]*)">(もう一歩くわしく[^<]*)</h3>', r'<h3 class="deep" id="\1">\2</h3>', body_html)
        arts.append({**meta, "tags": tags, "html": body_html, "toc": re.sub(r'^<div class="toc">\s*|\s*</div>\s*$', "", md.toc.strip()),
                     "chars": len(re.sub(r"\s", "", body))})
    arts.sort(key=lambda a: (a.get("date", ""), a.get("slug", "")), reverse=True)
    return arts


def affiliate_block(a: dict) -> str:
    text = (" ".join(a["tags"]) + " " + a["html"]).lower()
    items = [f for f in CFG.get("affiliates", [])
             if f.get("url") and any(k.lower() in text for k in f.get("keywords", []))]
    if not items:
        return ""
    lis = "".join(f'<li><a href="{E(f["url"])}" target="_blank" rel="sponsored noopener">{E(f["text"])}</a>'
                  f'<span class="aff-name">{E(f["name"])}</span></li>' for f in items)
    return f'<aside class="affiliate"><h2>関連リンク（PR）</h2><ul>{lis}</ul></aside>'


def ad_slot() -> str:
    if not CFG.get("adsense_client"):
        return ""
    return ('<div class="ad"><ins class="adsbygoogle" style="display:block" '
            f'data-ad-client="{E(CFG["adsense_client"])}" data-ad-format="auto" data-full-width-responsive="true"></ins>'
            '<script>(adsbygoogle = window.adsbygoogle || []).push({});</script></div>')


def tag_links(tags: list[str], root: str) -> str:
    return " ".join(f'<a class="tag" href="{root}tags/{E(slugify(t))}.html">#{E(t)}</a>' for t in tags)


def slugify(t: str) -> str:
    s = re.sub(r"[^\w\-]+", "-", t.strip().lower()).strip("-")
    return s or "tag"


def card(a: dict, root: str, featured: bool = False) -> str:
    cls = "card featured" if featured else "card"
    cat = CAT.get(a.get("category", ""))
    label = f'<a class="cat" href="{root}category/{E(cat["slug"])}.html">{E(cat["name"])}</a>' if cat else ""
    return (f'<article class="{cls}"><div class="cmeta">{label}<time>{E(a.get("date", ""))}</time></div>'
            f'<h2><a href="{root}articles/{E(a["slug"])}.html">{E(a["title"])}</a></h2>'
            f'<p>{E(a.get("description", ""))}</p><div class="tags">{tag_links(a["tags"], root)}</div></article>')


def build() -> None:
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "articles").mkdir(parents=True)
    (OUT / "tags").mkdir()
    (OUT / "category").mkdir()
    shutil.copy(ROOT / "scripts/style.css", OUT / "style.css")
    (OUT / ".nojekyll").write_text("")

    arts = load_articles()

    for a in arts:
        minutes = max(1, round(a["chars"] / 600))
        keypoints, rest = "", a["html"]
        if '<aside class="keypoints">' in rest:
            i = rest.index('<aside class="keypoints">')
            j = rest.index('</aside>', i) + len('</aside>')
            # 導入文 + 要点カードを目次より前に、本文を目次の後に置く（視線: タイトル→要点→目次→本文）
            keypoints, rest = rest[:j], rest[j:]
        ld = {"@context": "https://schema.org", "@type": "BlogPosting", "headline": a["title"],
              "datePublished": a.get("date"), "dateModified": a.get("updated", a.get("date")),
              "description": a.get("description", ""), "author": {"@type": "Organization", "name": CFG["author"]},
              "mainEntityOfPage": f"{BASE}/articles/{a['slug']}.html"}
        cat = CAT.get(a.get("category", ""))
        crumb = ('<nav class="crumb" aria-label="パンくずリスト"><a href="../index.html">ホーム</a><span>/</span>'
                 + (f'<a href="../category/{E(cat["slug"])}.html">{E(cat["name"])}</a><span>/</span>' if cat else "")
                 + f'<span aria-current="page">{E(a["title"])}</span></nav>')
        others = [o for o in arts if o is not a]
        others.sort(key=lambda o: (o.get("category") != a.get("category"), -len(set(o["tags"]) & set(a["tags"]))))
        related = "".join(card(o, "../") for o in others[:3])
        next_html = (f'<section class="next"><h2 class="sec">次に読む</h2><div class="cards grid">{related}</div></section>'
                     if related else
                     '<section class="next"><h2 class="sec">次に読む</h2><p class="empty">関連する記事は来週以降に追加されます。'
                     '<a href="../articles.html">記事一覧</a>からほかの記事も探せます。</p></section>')
        body = f"""{crumb}<article class="post">
<p class="disclosure">{E(CFG['affiliate_disclosure'])}</p>
<h1>{E(a['title'])}</h1>
<p class="meta">{(f'<a class="cat" href="../category/{E(cat["slug"])}.html">{E(cat["name"])}</a>') if cat else ''}<time>{E(a.get('date', ''))}</time> · 約{minutes}分で読めます · {tag_links(a['tags'], '../')}</p>
<p class="lead">{E(a.get('description', ''))}</p>
<div class="content">
{keypoints}
</div>
{('<nav class="toc"><p>CONTENTS</p>' + a['toc'] + '</nav>') if a['toc'].count('<li>') >= 3 else ''}
{ad_slot()}
<div class="content">
{rest}
</div>
{ad_slot()}
{affiliate_block(a)}
</article>
{next_html}"""
        extra = f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>'
        (OUT / "articles" / f"{a['slug']}.html").write_text(
            page(a["title"], body, desc=a.get("description", ""), path=f"articles/{a['slug']}.html",
                 root="../", og_type="article", extra_head=extra), encoding="utf-8")

    def count(slug):
        return sum(1 for a in arts if a.get("category") == slug)
    featured = card(arts[0], "", featured=True) if arts else '<p class="empty">まだ記事がありません。</p>'
    latest = "".join(card(a, "") for a in arts[1:7])
    cats = "".join(f'<a class="catcard" href="category/{E(c["slug"])}.html"><span class="cn">{E(c["name"])}</span>'
                   f'<span class="cd">{E(c["desc"])}</span><span class="cc">{(str(count(c["slug"])) + " 本の記事") if count(c["slug"]) else "近日公開"}</span></a>' for c in CATS)
    home = f"""<section class="hero">
  <div class="hero-text">
    <p class="eyebrow">毎週更新 · 実際に動かして解説</p>
    <h1>まだ誰も書いていない<br>新しい技術を、<span class="hl">いち早く。</span></h1>
    <p>OSS の公式リリース、IT ニュース、Qiita、Reddit を毎週チェック。話題になり始めた技術を実際に動かして、初心者にもわかる言葉で解説します。</p>
    <a class="btn" href="articles.html">記事一覧を見る</a>
  </div>
  <div class="hero-feature"><p class="label">今週の注目記事</p>{featured}</div>
</section>
{('<section><h2 class="sec">新着記事</h2><div class="cards grid">' + latest + '</div></section>') if latest else ''}
<section><h2 class="sec">カテゴリーから探す</h2><div class="catgrid">{cats}</div></section>
<section class="how"><h2 class="sec">この記事ができるまで</h2><ol class="steps">
<li><b>集める</b><span>公式リリースやニュース、Qiita、Reddit から今週の話題を集めます</span></li>
<li><b>選ぶ</b><span>日本語の解説がまだ少ない、新しい題材を選びます</span></li>
<li><b>動かす</b><span>実際にインストールして試し、結果をそのまま記録します</span></li>
<li><b>確かめる</b><span>出典と記録に照らして、内容を一つずつ確認します</span></li>
</ol></section>"""
    (OUT / "index.html").write_text(page(CFG["title"], home, path=""), encoding="utf-8")

    allcards = "".join(card(a, "") for a in arts) or '<p class="empty">まだ記事がありません。</p>'
    (OUT / "articles.html").write_text(page("記事一覧", f'<h1 class="ptitle">記事一覧</h1><p class="psub">{len(arts)} 本の記事</p>'
                                       f'<div class="cards">{allcards}</div>', path="articles.html"), encoding="utf-8")
    for c in CATS:
        items = [a for a in arts if a.get("category") == c["slug"]]
        inner = "".join(card(a, "../") for a in items) or '<p class="empty">このカテゴリーの記事は準備中です。</p>'
        (OUT / "category" / f"{c['slug']}.html").write_text(
            page(c["name"], f'<nav class="crumb"><a href="../index.html">ホーム</a><span>/</span><span>{E(c["name"])}</span></nav>'
                 f'<h1 class="ptitle">{E(c["name"])}</h1><p class="psub">{E(c["desc"])}</p><div class="cards">{inner}</div>',
                 desc=c["desc"], path=f"category/{c['slug']}.html", root="../"), encoding="utf-8")

    tags: dict[str, list] = {}
    for a in arts:
        for t in a["tags"]:
            tags.setdefault(t, []).append(a)
    for t, items in tags.items():
        body = f'<h1>#{E(t)}</h1><section class="cards">{"".join(card(a, "../") for a in items)}</section>'
        (OUT / "tags" / f"{slugify(t)}.html").write_text(
            page(f"#{t} の記事", body, path=f"tags/{slugify(t)}.html", root="../"), encoding="utf-8")

    about = f"""<article class="post"><h1>このサイトについて</h1><div class="content">
<p>{E(CFG['title'])} は、毎週ソフトウェアやOSSの公式アップデート、ITニュース、Qiita、Reddit などの公開情報を確認し、
その週に話題になった技術を実際に動かして確かめたうえで解説するサイトです。</p>
<p>記事は AI（Claude）を使った調査・検証・執筆の仕組みで作成し、事実には出典を明記しています。
誤りに気づいた場合は、記事の公開日とあわせてお知らせいただければ確認して訂正します。</p>
</div></article>"""
    (OUT / "about.html").write_text(page("このサイトについて", about, path="about.html"), encoding="utf-8")

    privacy = f"""<article class="post"><h1>プライバシーポリシー</h1><div class="content">
<h2>広告について</h2>
<p>当サイトでは第三者配信の広告サービス（Google AdSense）を利用する場合があります。広告配信事業者は、
ユーザーの興味に応じた広告を表示するために Cookie を使用することがあります。Cookie を無効にする方法や
Google AdSense に関する詳細は<a href="https://policies.google.com/technologies/ads?hl=ja" target="_blank" rel="noopener">Google の広告に関するポリシー</a>をご覧ください。</p>
<h2>アフィリエイトについて</h2>
<p>当サイトはアフィリエイトプログラムに参加しており、記事内のリンクを経由して商品が購入された場合に紹介料を受け取ることがあります。</p>
<h2>アクセス解析について</h2>
<p>当サイトはアクセス解析ツールを利用する場合があります。データは匿名で収集され、個人を特定するものではありません。</p>
<h2>免責事項</h2>
<p>掲載内容は執筆時点の情報に基づきます。正確性には努めていますが、その内容を保証するものではありません。</p>
<p>制定日：{dt.date.today().isoformat()}</p>
</div></article>"""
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

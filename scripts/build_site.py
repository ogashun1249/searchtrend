#!/usr/bin/env python3
"""content/ と config/site.json から site/ を丸ごと作り直す（日本語版と英語版）。

  pip install -r requirements.txt
  python3 scripts/build_site.py

サイトは3つの区分からなる:
  事業アイデア  content/ideas/*.md    -> /ideas/<slug>   （type: idea、scale: small / large）
  試してみた    content/articles/*.md -> /articles/<slug>
  ITを楽しむ    content/explore/*.md  -> /explore/<slug>  （type: explore、series: config/series.json の slug）
                企画（シリーズ）ごとの一覧は /series/<slug>。1本も無い言語では、入口も一覧もどこにも出さない
英語版は同じファイル名で content/en/ideas/*.md・content/en/articles/*.md に置き、/en/ideas/<slug> などになる。
英語版の図は content/figures/<slug>/en/<名前>.svg。英語版の原稿が無い記事は、英語版のサイトに出さない
（check_site.py が「翻訳がない・古い」と報告する）。

本文は次の h2 で区切られている前提で、それぞれを色分けしたブロックにする:
  試してみた:   ## 解説 / ## 技術のしくみ / ## 実践 / ## まとめ / ## 参考リンク
  事業アイデア: ## 研究 / ## 技術のしくみ / ## 市場 / ## ビジネスモデル / ## プロダクト / ## 検証 / ## まとめ / ## 参考リンク
  英語版:       ## Overview / ## How it works / ## Hands-on / ## Summary / ## References
                ## Research / ## How it works / ## Market / ## Business model / ## Product / ## Validation / ## Summary / ## References
冒頭の「> **この記事のポイント**」（英語版は「> **Key points**」）の引用は要点ボックスになる。
コードブロックは ```{ .go title="app/route.go" } でファイル名つきの枠になる。
図は ![キャプション](fig:<名前>) と書くと content/figures/<slug>/<名前>.svg をページに埋め込む。
操作できる部品は ![説明](widget:<名前>) と書くと content/widgets/<slug>/[en/]<名前>.html をページに埋め込む（ITを楽しむ だけ）。
用語は {{用語|初心者向けの短い説明}} と書くと、ホバー・タップで説明が出る用語になる。
frontmatter の stack: [...] はタイトルの下に「使用技術」として表示する。
「### 環境と依存関係」（英語版は「### Environment and dependencies」）の直後の表は依存関係ボックスになる。
一覧ページとトップには、config/site.json の schedule から計算した次回の更新予定を出す（site.js が表示時にも計算し直す）。

URL は拡張子なし（/articles/<slug>）。Cloudflare が /foo.html を /foo へリダイレクトするため、
canonical・sitemap・内部リンクはすべてこの形にそろえる。
"""
import datetime as dt
import hashlib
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
CFG_ALL = json.loads((ROOT / "config/site.json").read_text())
BASE = CFG_ALL["base_url"].rstrip("/")
SERIES_ALL = json.loads((ROOT / "config/series.json").read_text())["series"]
E = html.escape
JST = dt.timezone(dt.timedelta(hours=9))
NOW = dt.datetime.now(JST)
TODAY = NOW.date()
LANGS = ["ja", "en"]

# ---------- 言語ごとの文言 ----------
STR = {
    "ja": {
        "ideas": "事業アイデア", "trials": "試してみた", "explore": "ITを楽しむ", "home": "ホーム", "menu": "メニュー", "crumb": "パンくずリスト",
        "toc": "目次", "keypoints": "この記事のポイント", "deps": "環境と依存関係", "stack": "使用技術",
        "minutes": "約{n}分", "read_minutes": "約{n}分で読めます", "updated": "更新", "next_read": "次に読む",
        "count": "{n}本", "none_yet": "まだありません。", "share": "シェア", "aff": "関連リンク（PR）",
        "copy": "コピー", "copy_label": "コードをコピー", "terminal": "ターミナル", "output": "出力", "code": "コード",
        "site_info": "サイト情報", "about": "運営者情報", "privacy": "プライバシーポリシー", "list_of": "{x}の一覧",
        "see_all": "{x}をすべて見る", "new_of": "新着の{x}", "lang_name": "日本語",
        "route_idea": "新しい研究から、次の事業を考える", "route_trial": "公開されたばかりの技術を、実際に動かす",
        "route_explore": "さわって、比べて、ITをもっと知る",
        "next_up": "次回更新", "next_up_fmt": "{m}月{d}日（{w}）{h}:00ごろ", "weekdays": "月火水木金土日",
        "trials_title": "試してみた：新しい技術を動かした記事の一覧",
        "trials_desc": "公開されたばかりのOSS、API、開発ツールを実際にインストールして動かし、手順と結果を初心者にもわかる日本語でまとめた記事の一覧です。",
        "ideas_title": "事業アイデア：最新の研究から考えた新規事業の一覧",
        "ideas_desc": "公的機関や日米の企業・研究機関が発表した新しい研究をもとに、市場規模、競合、ビジネスモデル、提供形態まで検討した新規事業アイデアの一覧です。",
        "explore_title": "ITを楽しむ：ツール・クイズなどの一覧",
        "explore_desc": "ITの計算や診断ができるミニツール、話題の技術のクイズなど、読むだけでなく自分でさわって楽しめるコンテンツの一覧です。登録なしで、すべて無料で使えます。",
        "series_title": "{x}の一覧",
        "series_desc": "「{x}」の一覧です。{d}。登録なしで、すべて無料で使えます。スマートフォンでもパソコンでも利用できます。",
        "cat_title": "{x}の記事一覧", "cat_empty": "このカテゴリーの記事はまだありません。",
        "cat_desc": "{x}（{d}）の新しい技術を、実際に動かして解説した記事の一覧です。",
        "tag_title": "{x} の記事一覧", "tag_desc": "{x} に関する解説記事、事業アイデア、ツールの一覧です。{t}。",
        "nf_title": "ページが見つかりません", "nf_body": "URL が変わったか、削除された可能性があります。", "nf_btn": "記事一覧へ",
        "scales": {
            "small": {"name": "小資本で始められる", "desc": "少人数・小さな初期投資で始められる事業"},
            "large": {"name": "大規模投資が必要", "desc": "設備・データ・資金が大きく、大企業向きの事業"},
        },
        "parts": [
            ("解説", "explain", "解説"), ("技術のしくみ", "tech", "技術のしくみ"), ("実践", "practice", "実践"),
            ("まとめ", "summary", "まとめ"), ("参考リンク", "refs", "参考リンク"), ("研究", "research", "研究"),
            ("市場", "market", "市場"), ("ビジネスモデル", "model", "ビジネスモデル"), ("プロダクト", "product", "プロダクト"),
            ("検証", "check", "検証"),
        ],
    },
    "en": {
        "ideas": "Business Ideas", "trials": "Hands-on", "explore": "Explore", "home": "Home", "menu": "Menu", "crumb": "Breadcrumb",
        "toc": "Contents", "keypoints": "Key points", "deps": "Environment and dependencies", "stack": "Tech stack",
        "minutes": "{n} min", "read_minutes": "{n} min read", "updated": "Updated", "next_read": "Read next",
        "count": "{n} posts", "none_yet": "Nothing here yet.", "share": "Share", "aff": "Related links (PR)",
        "copy": "Copy", "copy_label": "Copy code", "terminal": "Terminal", "output": "Output", "code": "Code",
        "site_info": "About this site", "about": "About", "privacy": "Privacy policy", "list_of": "All {x}",
        "see_all": "See all {x}", "new_of": "Latest {x}", "lang_name": "English",
        "route_idea": "Turning new research into the next business", "route_trial": "Running brand-new tech for real",
        "route_explore": "Play with tech, compare it, learn it",
        "next_up": "Next update", "next_up_fmt": "{w}, {mon} {d}, around {h}:00 JST", "weekdays": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
        "trials_title": "Hands-on: articles where we run new tech",
        "trials_desc": "We install and run newly released open source software, APIs and developer tools, then write up the steps and the measured results in plain English.",
        "ideas_title": "Business Ideas: new ventures built on recent research",
        "ideas_desc": "New business ideas built on recent research from institutions and labs in Japan and the US, checked for market size, competitors and business model.",
        "explore_title": "Explore: tech tools, quizzes and more",
        "explore_desc": "Mini tools that answer everyday tech questions, quizzes on trending technology and other things you can try yourself. Free, with no sign-up.",
        "series_title": "{x}: full list",
        "series_desc": "{x}: {d}. Free to use on your phone or computer, with no sign-up needed.",
        "cat_title": "{x} articles", "cat_empty": "No articles in this category yet.",
        "cat_desc": "Hands-on articles on new {x} tech, each tested on a real machine: {d}.",
        "tag_title": "Articles tagged {x}", "tag_desc": "Articles about {x}. {t}.",
        "nf_title": "Page not found", "nf_body": "The URL may have changed or the page was removed.", "nf_btn": "Go to articles",
        "scales": {
            "small": {"name": "Small budget", "desc": "Businesses a small team can start with little capital"},
            "large": {"name": "Large investment", "desc": "Businesses that need big facilities, data or funding, suited to large companies"},
        },
        "parts": [
            ("Overview", "explain", "Overview"), ("How it works", "tech", "How it works"), ("Hands-on", "practice", "Hands-on"),
            ("Summary", "summary", "Summary"), ("References", "refs", "References"), ("Research", "research", "Research"),
            ("Market", "market", "Market"), ("Business model", "model", "Business model"), ("Product", "product", "Product"),
            ("Validation", "check", "Validation"),
        ],
    },
}
MONTHS_EN = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

# 言語ごとに set_lang() で切り替えるグローバル
LANG = "ja"
PFX = ""        # URL の前に付ける部分（英語版は "en/"）
T = STR["ja"]
CFG: dict = {}
CATS: list = []
CAT: dict = {}
SCALES: dict = {}
IDEAS_NAME = TRIALS_NAME = EXPLORE_NAME = ""
SERIES: dict = {}          # 企画（config/series.json）。slug -> 今の言語の名前と説明
HAS_EXPLORE = False        # 今の言語に「ITを楽しむ」のページが1本以上あるか
OG_IMAGE = f"{BASE}/og.png"


def set_lang(lang: str) -> None:
    global LANG, PFX, T, CFG, CATS, CAT, SCALES, IDEAS_NAME, TRIALS_NAME, EXPLORE_NAME, SERIES
    LANG, PFX, T = lang, ("" if lang == "ja" else f"{lang}/"), STR[lang]
    CFG = {**CFG_ALL, **(CFG_ALL.get(lang) or {}), "language": lang} if lang != "ja" else dict(CFG_ALL)
    CATS = [{**c, "name": c.get(f"name_{lang}", c["name"]), "desc": c.get(f"desc_{lang}", c["desc"])}
            if lang != "ja" else c for c in CFG_ALL.get("categories", [])]
    CAT = {c["slug"]: c for c in CATS}
    SCALES, IDEAS_NAME, TRIALS_NAME, EXPLORE_NAME = T["scales"], T["ideas"], T["trials"], T["explore"]
    SERIES = {s["slug"]: {**s, "name": s["name"] if lang == "ja" else s[f"name_{lang}"],
                          "desc": s["desc"] if lang == "ja" else s[f"desc_{lang}"]} for s in SERIES_ALL}


def cnt(n: int) -> str:
    """記事数の表示（日本語は「3本」、英語は「3 posts」「1 post」）。"""
    return T["count"].format(n=n) if LANG == "ja" or n != 1 else "1 post"


# ---------- 次回の更新予定 ----------

def next_update(section: str) -> dt.datetime:
    """config/site.json の schedule（日付のルールと時刻、日本時間）から、今より後の最初の実行日時を返す。"""
    s = (CFG_ALL.get("schedule") or {}).get(section) or {}
    rule, hour = s.get("days", "odd"), int(s.get("hour", 8))
    d = TODAY
    for _ in range(40):
        ok = (d.day % 2 == 1) if rule == "odd" else (d.day % 2 == 0) if rule == "even" else True
        at = dt.datetime(d.year, d.month, d.day, hour, tzinfo=JST)
        if ok and at > NOW:
            return at
        d += dt.timedelta(days=1)
    return NOW


def next_up(section: str) -> str:
    at = next_update(section)
    s = (CFG_ALL.get("schedule") or {}).get(section) or {}
    w = T["weekdays"][at.weekday()]
    text = T["next_up_fmt"].format(m=at.month, d=at.day, w=w, h=at.hour, mon=MONTHS_EN[at.month - 1])
    return (f'<p class="next-up" data-next-up data-days="{E(s.get("days", "odd"))}" data-hour="{at.hour}">'
            f'<span class="next-k">{T["next_up"]}</span><time datetime="{at.isoformat()}">{E(text)}</time></p>')


# ---------- 共通レイアウト ----------

def url(path: str) -> str:
    """サイト内パス（"" / "articles/foo" など、言語の前置きなし）を、今の言語の正規の絶対 URL にする。"""
    return f"{BASE}/{PFX}{path}"


def url_in(lang: str, path: str) -> str:
    pfx = "" if lang == "ja" else f"{lang}/"
    return f"{BASE}/{pfx}{path}"


def clean_links(h: str) -> str:
    """サイト内リンクの .html を取り、/index を / にする（原稿に .html 付きで書かれていても直す）。"""
    h = re.sub(r'href="(/[^"#?]*?)\.html([#?][^"]*)?"', lambda m: f'href="{m.group(1)}{m.group(2) or ""}"', h)
    return re.sub(r'href="/index([#?][^"]*)?"', lambda m: f'href="/{m.group(1) or ""}"', h)


def localize_links(h: str) -> str:
    """英語版では、サイト内リンク（<a href="/...">）を /en/... にする。言語切り替えのリンク（hreflang 付き）は触らない。"""
    if not PFX:
        return h

    def tag(m):
        t = m.group(0)
        if "hreflang=" in t:
            return t
        return re.sub(r'href="/(?!/)([^"]*)"', lambda n: f'href="/{PFX}{n.group(1)}"', t, count=1)
    return re.sub(r"<a\s[^>]*>", tag, h)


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


def lang_switch(alt: dict[str, str]) -> str:
    """ヘッダーの言語切り替え。alt は {言語: そのページの言語の前置きなしパス}。無い言語はその言語のトップへ。"""
    out = []
    for lg in LANGS:
        pfx = "" if lg == "ja" else f"{lg}/"
        href = "/" + pfx + alt.get(lg, "")
        cur = ' aria-current="true"' if lg == LANG else ""
        out.append(f'<a hreflang="{lg}" lang="{lg}" href="{E(href)}"{cur}><span class="ln-l">{STR[lg]["lang_name"]}</span>'
                   f'<span class="ln-s">{lg.upper()}</span></a>')
    return f'<nav class="lang" aria-label="Language">{"".join(out)}</nav>'


def page(title: str, body: str, *, desc: str = "", path: str = "", og_type: str = "website",
         extra_head: str = "", body_class: str = "", noindex: bool = False, full_title: str = "",
         alt: dict | None = None, hreflang: bool = True) -> str:
    """1ページを組み立てる。alt は言語切り替えの行き先（{言語: パス}）。省略時はどちらの言語にも同じ path がある前提。"""
    full_title = full_title or (title if title == CFG["title"] else f"{title} | {CFG['title']}")
    if len(full_title) > 70:
        full_title = title
    desc = desc or CFG.get("description") or CFG["tagline"]
    alt = {lg: path for lg in LANGS} if alt is None else {**alt, LANG: path}
    nav = "".join(f'<a href="/category/{E(c["slug"])}">{E(c["name"])}</a>' for c in CATS)
    gnav = f'<a href="/ideas">{IDEAS_NAME}</a><a href="/articles">{TRIALS_NAME}</a>' + \
        (f'<a href="/explore">{EXPLORE_NAME}</a>' if HAS_EXPLORE else "")
    explore_ft = f'<a href="/explore">{T["list_of"].format(x=EXPLORE_NAME)}</a>' if HAS_EXPLORE else ""
    head_url = (f'<meta name="robots" content="noindex,follow">' if noindex
                else f'<link rel="canonical" href="{E(url(path))}">')
    links = ""
    if hreflang and not noindex:
        links = "".join(f'<link rel="alternate" hreflang="{lg}" href="{E(url_in(lg, alt[lg]))}">' for lg in LANGS) + \
            f'<link rel="alternate" hreflang="x-default" href="{E(url_in("ja", alt["ja"]))}">'
    locale = "ja_JP" if LANG == "ja" else "en_US"
    font = ("family=Noto+Sans+JP:wght@400;500;700;900&family=BIZ+UDGothic:wght@400;700" if LANG == "ja"
            else "family=Noto+Sans+JP:wght@400;500;700;900")
    feed = "/feed.xml" if LANG == "ja" else f"/{PFX}feed.xml"
    head = clean_links(f"""<!DOCTYPE html>
<html lang="{LANG}">
<head>
<meta charset="utf-8">
{gtm_head()}
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(full_title)}</title>
<meta name="description" content="{E(desc)}">
{head_url}
{links}
<meta property="og:title" content="{E(full_title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:type" content="{og_type}">
<meta property="og:url" content="{E(url(path))}">
<meta property="og:site_name" content="{E(CFG['title'])}">
<meta property="og:locale" content="{locale}">
<meta property="og:image" content="{OG_IMAGE}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/icon.png">
<link rel="alternate" type="application/atom+xml" title="{E(CFG['title'])}" href="{feed}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?{font}&display=swap">
<link rel="stylesheet" href="/style.css">
{extra_head}
{verification_head()}
{adsense_head()}
</head>
""")
    rest = localize_links(clean_links(f"""<body class="{body_class} lang-{LANG}">
{gtm_body()}
<header class="hd">
  <div class="wrap hd-in">
    <a class="logo" href="/">{E(CFG['title'])}</a>
    <nav class="gnav" aria-label="{T['menu']}">{gnav}</nav>
    {lang_switch(alt)}
  </div>
</header>
<main class="wrap">
{body}
</main>
<footer class="ft">
  <div class="wrap ft-in">
    <div><p class="ft-logo">{E(CFG['title'])}</p><p>{E(CFG['tagline'])}</p></div>
    <div><p class="ft-h">{IDEAS_NAME}</p><a href="/ideas#small">{SCALES["small"]["name"]}</a><a href="/ideas#large">{SCALES["large"]["name"]}</a>
    <p class="ft-h ft-h2">{TRIALS_NAME}</p>{nav}</div>
    <div><p class="ft-h">{T['site_info']}</p><a href="/ideas">{T['list_of'].format(x=IDEAS_NAME)}</a><a href="/articles">{T['list_of'].format(x=TRIALS_NAME)}</a>{explore_ft}<a href="/about">{T['about']}</a>
    <a href="/privacy">{T['privacy']}</a><a href="/feed.xml">RSS</a></div>
  </div>
  <p class="wrap ft-copy">© {TODAY.year} {E(CFG['author'])}</p>
</footer>
<script src="/site.js" defer></script>
</body>
</html>
"""))
    return head + rest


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
             "py": "Python", "python": "Python", "json": "JSON", "yaml": "YAML", "toml": "TOML", "rust": "Rust",
             "html": "HTML", "css": "CSS", "sql": "SQL", "diff": "Diff"}
TERM_KINDS = {"bash": "terminal", "sh": "terminal", "shell": "terminal", "console": "terminal", "text": "output", "txt": "output"}

TERM_RE = re.compile(r"\{\{([^{}|\n]+)\|([^{}\n]+)\}\}")


def terms(md_text: str) -> str:
    """{{用語|説明}} を、ホバー・フォーカスで説明が出る用語にする（コードブロックとインラインコードの中は触らない）。"""
    out, in_code = [], False
    for line in md_text.split("\n"):
        if line.lstrip().startswith("```"):
            in_code = not in_code
        if not in_code and "{{" in line:
            parts = re.split(r"(`[^`]*`)", line)
            line = "".join(
                pt if pt.startswith("`") else TERM_RE.sub(
                    lambda m: (f'<span class="term" tabindex="0">{E(m.group(1).strip())}'
                               f'<span class="tip" role="tooltip">{E(m.group(2).strip())}</span></span>'), pt)
                for pt in parts)
        out.append(line)
    return "\n".join(out)


SVG_BAD = re.compile(r"<script|<foreignObject|\son\w+\s*=|javascript:|<image|href=\"https?:|xlink:href=\"https?:", re.I)


def fig_path(slug: str, name: str, lang: str) -> Path:
    fn = name if name.endswith(".svg") else name + ".svg"
    d = ROOT / "content/figures" / slug
    return d / fn if lang == "ja" else d / lang / fn


def figures(h: str, slug: str) -> str:
    """<img src="fig:name"> を content/figures/<slug>/[en/]<name>.svg のインライン SVG と figcaption に置き換える。"""
    def repl(tag):
        name = re.search(r'src="fig:([\w.-]+)"', tag).group(1)
        alt = re.search(r'alt="([^"]*)"', tag)
        cap = alt.group(1) if alt else ""
        f = fig_path(slug, name, LANG)
        if not f.exists():
            raise SystemExit(f"図がない: {f.relative_to(ROOT)}（{slug}）")
        svg = f.read_text(encoding="utf-8")
        svg = re.sub(r"<\?xml[^>]*\?>|<!DOCTYPE[^>]*>|<!--.*?-->", "", svg, flags=re.S).strip()
        if SVG_BAD.search(svg):
            raise SystemExit(f"図に使えない要素がある（script・外部参照など）: {f.relative_to(ROOT)}")
        svg = re.sub(r"<svg\b", f'<svg role="img" aria-label="{cap}"', svg, count=1)
        return (f'<figure class="fig"><div class="fig-svg">{svg}</div>'
                f'<figcaption>{cap}</figcaption></figure>')
    return re.sub(r'<p>\s*(<img[^>]*src="fig:[^"]+"[^>]*>)\s*</p>', lambda m: repl(m.group(1)), h)


WIDGET_RE = re.compile(r'<p>\s*<img[^>]*src="widget:([\w-]+)"[^>]*>\s*</p>')


def widget_path(slug: str, name: str, lang: str) -> Path:
    d = ROOT / "content/widgets" / slug
    return (d if lang == "ja" else d / lang) / f"{name}.html"


def widgets(h: str, slug: str) -> str:
    """<img src="widget:name"> を content/widgets/<slug>/[en/]<name>.html の中身に置き換える（ほかの変換が終わった後に呼ぶ）。"""
    def repl(m):
        alt = re.search(r'alt="([^"]*)"', m.group(0))
        f = widget_path(slug, m.group(1), LANG)
        if not f.exists():
            raise SystemExit(f"部品がない: {f.relative_to(ROOT)}（{slug}）")
        label = alt.group(1) if alt else ""
        return f'<div class="widget" role="group" aria-label="{label}">{f.read_text(encoding="utf-8").strip()}</div>'
    return WIDGET_RE.sub(repl, h)


def stack_row(a: dict) -> str:
    st = a.get("stack") or []
    if isinstance(st, str):
        st = [st]
    if not st:
        return ""
    return (f'<div class="stack-row"><span class="stack-h">{T["stack"]}</span>'
            + "".join(f'<span class="stk">{E(x)}</span>' for x in st) + '</div>')


def code_blocks(h: str) -> str:
    """<pre><code> をファイル名・言語・コピーボタンつきの枠にする。"""
    def repl(m):
        attrs, code = m.group(1), m.group(2)
        lang = re.search(r'class="language-([\w+#.-]+)"', attrs)
        title = re.search(r'title="([^"]*)"', attrs)
        lang_s = lang.group(1).lower() if lang else ""
        default = T[TERM_KINDS[lang_s]] if lang_s in TERM_KINDS else LANG_NAME.get(lang_s, lang_s.upper() or T["code"])
        label = title.group(1) if title else default
        kind = "out" if lang_s in ("text", "txt") else ("term" if lang_s in ("bash", "sh", "shell", "console") else "src")
        return (f'<figure class="code {kind}"><figcaption><span class="fname">{label}</span>'
                f'<button type="button" class="copy" aria-label="{T["copy_label"]}">{T["copy"]}</button></figcaption>'
                f'<pre><code{attrs}>{code}</code></pre></figure>')
    return re.sub(r'<pre><code([^>]*)>(.*?)</code></pre>', repl, h, flags=re.S)


def keypoints(h: str) -> str:
    kp = re.escape(T["keypoints"])
    m = re.search(rf'<blockquote>\s*<p><strong>{kp}</strong></p>(.*?)</blockquote>', h, flags=re.S)
    if not m:
        return h
    inner = re.sub(r'<li><strong>(.*?)</strong>\s*[:：]\s*', r'<li><span class="k">\1</span><span class="v">', m.group(1))
    inner = re.sub(r'(<span class="v">.*?)</li>', r'\1</span></li>', inner, flags=re.S)
    box = f'<section class="points" aria-label="{T["keypoints"]}"><h2 class="points-h">{T["keypoints"]}</h2>{inner}</section>'
    return h[:m.start()] + box + h[m.end():]


def deps_box(h: str) -> str:
    h = re.sub(rf'(<h3 id="[^"]*">{re.escape(T["deps"])}</h3>\s*)<table>', r'\1<table class="deps">', h)
    # 表は横にはみ出さないよう枠で包む
    return re.sub(r'(<table[^>]*>.*?</table>)', r'<div class="tbl">\1</div>', h, flags=re.S)


def split_parts(h: str) -> tuple[str, str, list[tuple[str, str, str]]]:
    """本文を「最初の h2 より前」と、区分ごとの <section> に分ける。"""
    chunks = re.split(r'(?=<h2 id="[^"]*">)', h)
    head, sections, toc = chunks[0], [], []
    for ch in chunks[1:]:
        m = re.match(r'<h2 id="([^"]*)">(.*?)</h2>', ch, flags=re.S)
        heading = re.sub(r"<[^>]+>", "", m.group(2)).strip()
        cls, label = "other", heading
        for prefix, c, lab in T["parts"]:
            if heading.startswith(prefix):
                cls, label = c, lab
                break
        sub = heading[len(label):].lstrip("：: ") if heading.startswith(label) else ""
        inner = ch[m.end():]
        # 決まった区分でない見出し（ITを楽しむ の自由な見出し）は、色のラベルにせず普通の見出しで出す
        lab_cls = "part-sub" if cls == "other" else "part-label"
        title = f'<h2 id="{m.group(1)}"><span class="{lab_cls}">{E(label)}</span>' + \
                (f'<span class="part-sub">{E(sub)}</span>' if sub else "") + "</h2>"
        sections.append(f'<section class="part part-{cls}">{title}{inner}</section>')
        toc.append((m.group(1), label, cls))
    return head, "".join(sections), toc


KIND = {"ideas": "idea", "articles": "trial", "explore": "explore"}
FOLDER = {v: k for k, v in KIND.items()}


def content_dir(folder: str, lang: str) -> Path:
    return ROOT / "content" / folder if lang == "ja" else ROOT / "content" / lang / folder


def source_sha(p: Path) -> str:
    """日本語の原稿の指紋。英語版の frontmatter の source_sha と比べて、翻訳が古くないかを確かめる。"""
    return hashlib.sha256(p.read_bytes()).hexdigest()[:12]


def load_articles(folder: str = "articles") -> list[dict]:
    """今の言語の content/[en/]<folder>/*.md を読む。folder は articles（試してみた）・ideas（事業アイデア）・explore（ITを楽しむ）。"""
    arts = []
    for p in sorted(content_dir(folder, LANG).glob("*.md")):
        meta, body = frontmatter.read(p)
        if meta.get("draft") == "true":
            continue
        tags = meta.get("tags") or []
        if isinstance(tags, str):
            tags = [tags]
        md = markdown.Markdown(extensions=["fenced_code", "attr_list", "tables", "toc", "sane_lists"],
                               extension_configs={"toc": {"permalink": False, "slugify": slugify_unicode}})
        h = md.convert(fix_lists(terms(body)))
        h = figures(h, meta.get("slug", ""))
        h = re.sub(r'<a href="(https?://[^"]+)"', r'<a href="\1" target="_blank" rel="noopener"', h)
        h = keypoints(deps_box(code_blocks(h)))
        head, parts, toc = split_parts(h)
        if folder == "explore":
            if meta.get("series") not in SERIES:
                raise SystemExit(f"config/series.json に無い series: {meta.get('series')}（{p.relative_to(ROOT)}）")
            head, parts = widgets(head, meta.get("slug", "")), widgets(parts, meta.get("slug", ""))
        plain = re.sub(r"```.*?```", "", body, flags=re.S)
        minutes = (len(re.sub(r"\s", "", plain)) / 500) if LANG == "ja" else (len(plain.split()) / 220)
        arts.append({**meta, "tags": tags, "head": head, "parts": parts, "toc": toc, "file": p.name,
                     "kind": KIND[folder], "path": f"{folder}/{meta.get('slug', '')}",
                     "minutes": max(1, round(minutes))})
    arts.sort(key=lambda a: (a.get("date", ""), a.get("slug", "")), reverse=True)
    return arts


def translated(folder: str, name: str, lang: str) -> bool:
    return (content_dir(folder, lang) / name).exists()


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


def scale_badge(a: dict) -> str:
    s = a.get("scale", "")
    return (f'<a class="badge scale scale-{E(s)}" href="/ideas#{E(s)}">{E(SCALES[s]["name"])}</a>'
            if s in SCALES else "")


def series_badge(a: dict) -> str:
    s = SERIES[a["series"]]
    return f'<a class="badge badge-explore" href="/series/{E(s["slug"])}">{E(s["name"])}</a>'


def badge_of(a: dict) -> str:
    return {"idea": scale_badge, "explore": series_badge}.get(a.get("kind"), cat_badge)(a)


def card(a: dict, big: bool = False) -> str:
    new = '<span class="new">NEW</span>' if is_new(a) else ""
    level = f'<span class="level">{E(a["level"])}</span>' if a.get("level") else ""
    badge = badge_of(a)
    kind = f' card-{a.get("kind", "trial")}'
    return (f'<article class="card{kind}{" big" if big else ""}">'
            f'<div class="card-meta">{badge}{level}{new}</div>'
            f'<h3><a href="/{E(a["path"])}">{E(a["title"])}</a></h3>'
            f'<p>{E(a.get("description", ""))}</p>'
            f'<div class="card-foot"><time datetime="{E(a.get("date", ""))}">{E(a.get("date", ""))}</time>'
            f'<span>{T["minutes"].format(n=a["minutes"])}</span></div></article>')


def affiliate_block(a: dict) -> str:
    text = (" ".join(a["tags"]) + " " + a["parts"]).lower()
    items = [f for f in CFG.get("affiliates", [])
             if f.get("url") and any(k.lower() in text for k in f.get("keywords", []))]
    if not items:
        return ""
    lis = "".join(f'<li><a href="{E(f["url"])}" target="_blank" rel="sponsored noopener">{E(f["text"])}</a>'
                  f'<span>{E(f["name"])}</span></li>' for f in items)
    return f'<aside class="aff"><p class="aff-h">{T["aff"]}</p><ul>{lis}</ul></aside>'


def ad_slot() -> str:
    if not CFG.get("adsense_client"):
        return ""
    return ('<div class="ad"><ins class="adsbygoogle" style="display:block" '
            f'data-ad-client="{E(CFG["adsense_client"])}" data-ad-format="auto" data-full-width-responsive="true"></ins>'
            '<script>(adsbygoogle = window.adsbygoogle || []).push({});</script></div>')


def share(a: dict) -> str:
    from urllib.parse import quote
    u = url(a["path"])
    links = f'<a href="https://x.com/intent/post?text={quote(a["title"])}&url={quote(u)}" target="_blank" rel="noopener">X</a>'
    if LANG == "ja":
        links += f'<a href="https://b.hatena.ne.jp/entry/{quote(u.split("://", 1)[1])}" target="_blank" rel="noopener">はてなブックマーク</a>'
    else:
        links += (f'<a href="https://www.linkedin.com/sharing/share-offsite/?url={quote(u)}" target="_blank" rel="noopener">LinkedIn</a>'
                  f'<a href="https://news.ycombinator.com/submitlink?u={quote(u)}&t={quote(a["title"])}" target="_blank" rel="noopener">Hacker News</a>')
    return f'<div class="share"><span>{T["share"]}</span>{links}</div>'


# ---------- ページ ----------

def article_page(a: dict, arts: list[dict]) -> str:
    idea, explore = a.get("kind") == "idea", a.get("kind") == "explore"
    cat = None if idea or explore else CAT.get(a.get("category", ""))
    group = "scale" if idea else "series" if explore else "category"
    mid = (f'<a href="/ideas">{IDEAS_NAME}</a>' if idea else
           f'<a href="/explore">{EXPLORE_NAME}</a><a href="/series/{E(a["series"])}">{E(SERIES[a["series"]]["name"])}</a>' if explore else
           f'<a href="/articles">{TRIALS_NAME}</a>' + (f'<a href="/category/{E(cat["slug"])}">{E(cat["name"])}</a>' if cat else ""))
    crumb = (f'<nav class="crumb" aria-label="{T["crumb"]}"><a href="/">{T["home"]}</a>' + mid
             + f'<span aria-current="page">{E(a["title"])}</span></nav>')
    toc = "".join(f'<li class="toc-{c}"><a href="#{E(i)}">{E(lab)}</a></li>' for i, lab, c in a["toc"])
    others = sorted([o for o in arts if o is not a],
                    key=lambda o: (o.get("kind") != a.get("kind"),
                                   o.get(group) != a.get(group),
                                   -len(set(o["tags"]) & set(a["tags"]))))
    related = "".join(card(o) for o in others[:3])
    level = f'<span class="level">{E(a["level"])}</span>' if a.get("level") else ""
    updated = (f'<span>{T["updated"]} <time datetime="{E(a["updated"])}">{E(a["updated"])}</time></span>'
               if a.get("updated") and a.get("updated") != a.get("date") else "")
    return f"""{crumb}
<div class="art">
<article class="post{' post-idea' if idea else ''}">
  <header class="post-hd">
    <div class="card-meta">{badge_of(a)}{level}</div>
    <h1>{E(a['title'])}</h1>
    {stack_row(a)}
    <p class="post-meta"><time datetime="{E(a.get('date', ''))}">{E(a.get('date', ''))}</time>{updated}<span>{T['read_minutes'].format(n=a['minutes'])}</span></p>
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
<aside class="side"><nav class="toc" aria-label="{T['toc']}"><p class="toc-h">{T['toc']}</p><ol>{toc}</ol></nav></aside>
</div>
{('<section class="more"><h2 class="sec-h">' + T['next_read'] + '</h2><div class="grid">' + related + '</div></section>') if related else ''}"""


def article_ld(a: dict) -> list[dict]:
    idea, explore = a.get("kind") == "idea", a.get("kind") == "explore"
    cat = None if idea or explore else CAT.get(a.get("category", ""))
    org = {"@type": "Organization", "name": CFG["author"], "url": url("about")}
    post = {"@context": "https://schema.org", "@type": "BlogPosting", "headline": a["title"],
            "description": a.get("description", ""), "image": [OG_IMAGE],
            "datePublished": a.get("date"), "dateModified": a.get("updated") or a.get("date"),
            "inLanguage": LANG, "author": org,
            "publisher": {**org, "logo": {"@type": "ImageObject", "url": f"{BASE}/icon.png"}},
            "mainEntityOfPage": url(a["path"]),
            "keywords": ([a["keyword"]] if a.get("keyword") else []) + a["tags"]}
    if idea:
        post["articleSection"] = IDEAS_NAME
        mid = [(IDEAS_NAME, "ideas")]
    elif explore:
        s = SERIES[a["series"]]
        post["articleSection"] = s["name"]
        mid = [(EXPLORE_NAME, "explore"), (s["name"], f"series/{s['slug']}")]
    else:
        if cat:
            post["articleSection"] = cat["name"]
        mid = [(TRIALS_NAME, "articles")] + ([(cat["name"], f"category/{cat['slug']}")] if cat else [])
    crumbs = [(T["home"], "")] + mid + [(a["title"], a["path"])]
    return [post, breadcrumb_ld(crumbs)]


ABOUT = {
    "ja": lambda: f"""<article class="doc"><h1 class="pg-h">運営者情報</h1>
<table><tr><th>サイト名</th><td>{E(CFG['title'])}</td></tr><tr><th>運営</th><td>{E(CFG['author'])}</td></tr>
<tr><th>内容</th><td>公的機関や日米の企業・研究機関が発表した新しい研究をもとに、市場とビジネスモデルを調べた新規事業アイデアを紹介しています。あわせて、世界的に大きな影響を持つOSSやAIの新しい技術を実際に動かし、日本語と英語で解説しています。</td></tr>
<tr><th>記事の作り方</th><td>AI（Claude）を使って調査・検証・執筆し、出典と検証記録に照らして確認しています。英語版は日本語版を翻訳したものです。</td></tr>
<tr><th>事業アイデアについて</th><td>市場規模や競合などの数値は、記事に示した出典の公開情報にもとづく執筆時点のものです。投資や事業の判断は、ご自身の調査にもとづいて行ってください。</td></tr></table>
</article>""",
    "en": lambda: f"""<article class="doc"><h1 class="pg-h">About</h1>
<table><tr><th>Site</th><td>{E(CFG['title'])}</td></tr><tr><th>Run by</th><td>{E(CFG['author'])}</td></tr>
<tr><th>What we publish</th><td>Business ideas built on recent research from public institutions, companies and labs in Japan and the US, with market and business model checks. We also run new open source software and AI technology with global impact, and explain what we found.</td></tr>
<tr><th>How articles are made</th><td>Research, testing and writing are done with AI (Claude), and every claim is checked against its sources and our test logs. The English pages are translations of the Japanese originals.</td></tr>
<tr><th>About the business ideas</th><td>Market sizes, competitors and other figures come from the public sources cited in each article and reflect the time of writing. Please make investment and business decisions based on your own research.</td></tr></table>
</article>""",
}

PRIVACY = {
    "ja": lambda: f"""<article class="doc"><h1 class="pg-h">プライバシーポリシー</h1>
<h2>広告について</h2>
<p>当サイトでは第三者配信の広告サービス（Google AdSense）を利用する場合があります。広告配信事業者は、ユーザーの興味に応じた広告を表示するために Cookie を使用することがあります。詳しくは<a href="https://policies.google.com/technologies/ads?hl=ja" target="_blank" rel="noopener">Google の広告に関するポリシー</a>をご覧ください。</p>
<h2>アフィリエイトについて</h2>
<p>当サイトはアフィリエイトプログラムに参加しており、記事内のリンクを経由して商品が購入された場合に紹介料を受け取ることがあります。</p>
<h2>アクセス解析について</h2>
<p>当サイトでは、Google が提供するアクセス解析ツール「Google アナリティクス」と、タグを管理する「Google タグマネージャー」を利用しています。Google アナリティクスはトラフィックデータの収集のために Cookie を使用しています。このデータは匿名で収集されており、個人を特定するものではありません。Cookie を無効にすることで収集を拒否できますので、お使いのブラウザの設定をご確認ください。詳しくは<a href="https://marketingplatform.google.com/about/analytics/terms/jp/" target="_blank" rel="noopener">Google アナリティクス利用規約</a>と<a href="https://policies.google.com/technologies/partner-sites?hl=ja" target="_blank" rel="noopener">Google のサービスを使用するサイトやアプリから収集した情報の Google による使用</a>をご覧ください。</p>
<h2>免責事項</h2>
<p>掲載内容は執筆時点の情報に基づきます。正確性には努めていますが、その内容を保証するものではありません。</p>
<p>制定日：{E(CFG.get('privacy_date', TODAY.isoformat()))}</p></article>""",
    "en": lambda: f"""<article class="doc"><h1 class="pg-h">Privacy policy</h1>
<h2>Advertising</h2>
<p>This site may use a third-party advertising service (Google AdSense). Ad providers may use cookies to show ads based on your interests. See <a href="https://policies.google.com/technologies/ads?hl=en" target="_blank" rel="noopener">Google's advertising policies</a> for details.</p>
<h2>Affiliate links</h2>
<p>This site takes part in affiliate programs and may receive a referral fee when a product is bought through a link in an article.</p>
<h2>Analytics</h2>
<p>This site uses Google Analytics and Google Tag Manager. Google Analytics uses cookies to collect traffic data. The data is collected anonymously and does not identify individuals. You can refuse collection by disabling cookies in your browser. See the <a href="https://marketingplatform.google.com/about/analytics/terms/us/" target="_blank" rel="noopener">Google Analytics terms</a> and <a href="https://policies.google.com/technologies/partner-sites?hl=en" target="_blank" rel="noopener">how Google uses information from sites that use its services</a>.</p>
<h2>Disclaimer</h2>
<p>Content reflects information available at the time of writing. We try to keep it accurate but cannot guarantee it.</p>
<p>Effective: {E(CFG.get('privacy_date', TODAY.isoformat()))}</p></article>""",
}


def build_lang(lang: str, sitemap: list[str]) -> dict:
    """1つの言語のページをすべて書き出す。sitemap に絶対 URL と lastmod を足していく。"""
    global HAS_EXPLORE
    set_lang(lang)
    out = OUT / PFX if PFX else OUT
    for d in ["articles", "ideas", "explore", "series", "tags", "category"]:
        (out / d).mkdir(parents=True, exist_ok=True)

    arts = load_articles()
    ideas = load_articles("ideas")
    explore = load_articles("explore")
    HAS_EXPLORE = bool(explore)
    everything = arts + ideas + explore
    other = "en" if lang == "ja" else "ja"

    def lastmod(items):
        return max((a.get("updated") or a.get("date", "") for a in items), default=TODAY.isoformat())

    def write(rel: str, text: str):
        (out / rel).write_text(text, encoding="utf-8")

    def add(path: str, mod: str):
        sitemap.append((url(path), mod))

    for a in everything:
        folder = FOLDER[a["kind"]]
        has = translated(folder, a["file"], other)
        # 相手の言語に記事が無い時は、hreflang を出さず、言語の切り替えは相手の言語の一覧へ
        alt = {other: a["path"] if has else ("" if folder == "explore" else folder)}
        extra = "".join(ld(o) for o in article_ld(a)) + \
            f'<meta property="article:published_time" content="{E(a.get("date", ""))}">' + \
            f'<meta property="article:modified_time" content="{E(a.get("updated") or a.get("date", ""))}">'
        write(f"{a['path']}.html",
              page(a["title"], article_page(a, everything), desc=a.get("description", ""), path=a["path"],
                   og_type="article", extra_head=extra, body_class="is-article", alt=alt, hreflang=has))
        add(a["path"], a.get("updated") or a.get("date", ""))

    def count(slug):
        return sum(1 for a in arts if a.get("category") == slug)

    by_scale = {k: [i for i in ideas if i.get("scale") == k] for k in SCALES}
    cats = "".join(f'<a class="cat" href="/category/{E(c["slug"])}"><b>{E(c["name"])}</b>'
                   f'<span>{cnt(count(c["slug"]))}</span></a>' for c in CATS if count(c["slug"]))

    def scale_col(k: str, n: int) -> str:
        items = "".join(card(i) for i in by_scale[k][:n]) or f'<p class="empty">{T["none_yet"]}</p>'
        return (f'<div class="scale-col scale-col-{k}"><h3 class="scale-h"><a href="/ideas#{k}">{E(SCALES[k]["name"])}</a>'
                f'<span>{cnt(len(by_scale[k]))}</span></h3><div class="stack">{items}</div></div>')

    explore_route = f"""
  <div class="route-box"><a class="route route-explore" href="/explore"><span class="route-k">{EXPLORE_NAME}</span>
    <b>{T['route_explore']}</b><span class="route-n">{cnt(len(explore))}</span></a>{next_up('explore')}</div>""" if explore else ""
    routes = f"""<section class="routes{' routes-3' if explore else ''}" aria-label="{T['menu']}">
  <div class="route-box"><a class="route route-idea" href="/ideas"><span class="route-k">{IDEAS_NAME}</span>
    <b>{T['route_idea']}</b><span class="route-n">{cnt(len(ideas))}</span></a>{next_up('ideas')}</div>
  <div class="route-box"><a class="route route-trial" href="/articles"><span class="route-k">{TRIALS_NAME}</span>
    <b>{T['route_trial']}</b><span class="route-n">{cnt(len(arts))}</span></a>{next_up('articles')}</div>{explore_route}
</section>"""
    idea_sec = (f'<section class="home-sec"><h2 class="sec-h sec-idea">{T["new_of"].format(x=IDEAS_NAME)}</h2>'
                f'<div class="scales">{scale_col("small", 3)}{scale_col("large", 3)}</div>'
                f'<a class="btn" href="/ideas">{T["see_all"].format(x=IDEAS_NAME)}</a></section>') if ideas else ""
    trial_sec = (f'<section class="home-sec"><h2 class="sec-h sec-trial">{T["new_of"].format(x=TRIALS_NAME)}</h2>'
                 f'<div class="top"><div class="top-main"><div class="grid">{"".join(card(a) for a in arts[:4])}</div></div>'
                 f'<div class="top-side"><div class="cats">{cats}</div>'
                 f'<a class="btn" href="/articles">{T["see_all"].format(x=TRIALS_NAME)}</a></div></div></section>') if arts else ""
    explore_sec = (f'<section class="home-sec"><h2 class="sec-h sec-explore">{T["new_of"].format(x=EXPLORE_NAME)}</h2>'
                   f'<div class="grid">{"".join(card(a) for a in explore[:3])}</div>'
                   f'<a class="btn" href="/explore">{T["see_all"].format(x=EXPLORE_NAME)}</a></section>') if explore else ""
    home = routes + idea_sec + explore_sec + trial_sec
    site_ld = {"@context": "https://schema.org", "@type": "WebSite", "name": CFG["title"], "url": url(""),
               "inLanguage": LANG, "description": CFG.get("description") or CFG["tagline"],
               "publisher": {"@type": "Organization", "name": CFG["author"], "url": url("about")}}
    sep = "｜" if LANG == "ja" else " | "
    write("index.html", page(CFG["title"], f'<h1 class="sr">{E(CFG["title"])}</h1>{home}', path="",
                             full_title=f"{CFG['title']}{sep}{CFG['tagline']}", extra_head=ld(site_ld),
                             desc=CFG.get("description", "")))
    add("", lastmod(everything))

    allcards = "".join(card(a) for a in arts)
    chips = "".join(f'<a class="tag" href="/category/{E(c["slug"])}">{E(c["name"])}</a>' for c in CATS if count(c["slug"]))
    write("articles.html", page(
        T["trials_title"],
        f'<nav class="crumb" aria-label="{T["crumb"]}"><a href="/">{T["home"]}</a><span aria-current="page">{TRIALS_NAME}</span></nav>'
        f'<h1 class="pg-h">{TRIALS_NAME}<span>{cnt(len(arts))}</span></h1>{next_up("articles")}'
        f'<div class="tags chips">{chips}</div><div class="grid">{allcards}</div>', path="articles",
        desc=T["trials_desc"], noindex=not arts,
        extra_head=ld(breadcrumb_ld([(T["home"], ""), (TRIALS_NAME, "articles")]))))
    if arts:
        add("articles", lastmod(arts))

    groups = "".join(
        f'<section class="idea-group" id="{k}"><h2 class="sec-h scale-h-{k}">{E(v["name"])}<span class="sec-n">{cnt(len(by_scale[k]))}</span></h2>'
        f'<p class="pg-sub">{E(v["desc"])}</p>'
        f'<div class="grid">{"".join(card(i) for i in by_scale[k]) or "<p class=empty>" + T["none_yet"] + "</p>"}</div></section>'
        for k, v in SCALES.items())
    write("ideas.html", page(
        T["ideas_title"],
        f'<nav class="crumb" aria-label="{T["crumb"]}"><a href="/">{T["home"]}</a><span aria-current="page">{IDEAS_NAME}</span></nav>'
        f'<h1 class="pg-h">{IDEAS_NAME}<span>{cnt(len(ideas))}</span></h1>{next_up("ideas")}{groups}', path="ideas",
        desc=T["ideas_desc"], noindex=not ideas,
        extra_head=ld(breadcrumb_ld([(T["home"], ""), (IDEAS_NAME, "ideas")]))))
    if ideas:
        add("ideas", lastmod(ideas))
    for c in CATS:
        items = [a for a in arts if a.get("category") == c["slug"]]
        inner = "".join(card(a) for a in items) or f'<p class="empty">{T["cat_empty"]}</p>'
        path = f"category/{c['slug']}"
        write(f"{path}.html", page(
            T["cat_title"].format(x=c["name"]),
            f'<nav class="crumb" aria-label="{T["crumb"]}"><a href="/">{T["home"]}</a><span aria-current="page">{E(c["name"])}</span></nav>'
            f'<h1 class="pg-h">{E(c["name"])}<span>{cnt(len(items))}</span></h1><p class="pg-sub">{E(c["desc"])}</p>'
            f'<div class="grid">{inner}</div>',
            desc=T["cat_desc"].format(x=c["name"], d=c["desc"]), path=path,
            noindex=not items, extra_head=ld(breadcrumb_ld([(T["home"], ""), (c["name"], path)]))))
        if items:
            add(path, lastmod(items))

    # ITを楽しむ: 1本以上ある企画だけを出す。日英どちらかにしか無い時は hreflang を付けない
    if explore:
        def in_other(slug: str = "") -> bool:
            return any(translated("explore", a["file"], other) for a in explore if not slug or a["series"] == slug)
        used = [s for s in SERIES.values() if any(a["series"] == s["slug"] for a in explore)]
        groups = ""
        for s in used:
            items = [a for a in explore if a["series"] == s["slug"]]
            path = f"series/{s['slug']}"
            groups += (f'<section class="idea-group"><h2 class="sec-h sec-explore"><a href="/{path}">{E(s["name"])}</a>'
                       f'<span class="sec-n">{cnt(len(items))}</span></h2><p class="pg-sub">{E(s["desc"])}</p>'
                       f'<div class="grid">{"".join(card(a) for a in items[:6])}</div></section>')
            has = in_other(s["slug"])
            write(f"{path}.html", page(
                T["series_title"].format(x=s["name"]),
                f'<nav class="crumb" aria-label="{T["crumb"]}"><a href="/">{T["home"]}</a><a href="/explore">{EXPLORE_NAME}</a>'
                f'<span aria-current="page">{E(s["name"])}</span></nav>'
                f'<h1 class="pg-h">{E(s["name"])}<span>{cnt(len(items))}</span></h1><p class="pg-sub">{E(s["desc"])}</p>'
                f'<div class="grid">{"".join(card(a) for a in items)}</div>',
                desc=T["series_desc"].format(x=s["name"], d=s["desc"]), path=path,
                alt={other: path if has else ""}, hreflang=has,
                extra_head=ld(breadcrumb_ld([(T["home"], ""), (EXPLORE_NAME, "explore"), (s["name"], path)]))))
            add(path, lastmod(items))
        has = in_other()
        write("explore.html", page(
            T["explore_title"],
            f'<nav class="crumb" aria-label="{T["crumb"]}"><a href="/">{T["home"]}</a><span aria-current="page">{EXPLORE_NAME}</span></nav>'
            f'<h1 class="pg-h">{EXPLORE_NAME}<span>{cnt(len(explore))}</span></h1>{next_up("explore")}{groups}', path="explore",
            desc=T["explore_desc"], alt={other: "explore" if has else ""}, hreflang=has,
            extra_head=ld(breadcrumb_ld([(T["home"], ""), (EXPLORE_NAME, "explore")]))))
        add("explore", lastmod(explore))

    # タグページは記事が2本以上あるものだけ検索に出す（1本だけのページは中身が薄い）。タグ名は言語ごとに違うので切り替えはトップへ
    tags: dict[str, list] = {}
    for a in everything:
        for t in a["tags"]:
            tags.setdefault(t, []).append(a)
    for t, items in tags.items():
        path = f"tags/{slugify(t)}"
        body = (f'<h1 class="pg-h">#{E(t)}<span>{cnt(len(items))}</span></h1>'
                f'<div class="grid">{"".join(card(a) for a in items)}</div>')
        write(f"{path}.html", page(T["tag_title"].format(x=t), body, path=path, noindex=len(items) < 2,
                                   desc=T["tag_desc"].format(x=t, t=CFG["tagline"]), alt={other: ""}, hreflang=False))
        if len(items) >= 2:
            add(path, lastmod(items))

    write("about.html", page(T["about"], ABOUT[lang](), path="about",
                             desc=(f"{CFG['title']}の運営者情報です。話題の技術をどのように選び、実際に動かして検証し、出典を確かめて記事にしているかをまとめています。"
                                   if lang == "ja" else
                                   f"About {CFG['title']}: how we pick topics, run new technology for real, and check every claim against its sources before publishing.")))
    add("about", "")

    notfound = (f'<article class="doc"><h1 class="pg-h">{T["nf_title"]}</h1>'
                f'<p>{T["nf_body"]}</p><a class="btn" href="/articles">{T["nf_btn"]}</a></article>')
    write("404.html", page(T["nf_title"], notfound, path="404", noindex=True))

    write("privacy.html", page(T["privacy"], PRIVACY[lang](), path="privacy",
                               desc=(f"{CFG['title']}のプライバシーポリシー（広告、アフィリエイト、アクセス解析）です。" if lang == "ja"
                                     else f"Privacy policy of {CFG['title']}: advertising, affiliate links and analytics, and how cookies are used on this site.")))

    now = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    recent = sorted(everything, key=lambda a: a.get("date", ""), reverse=True)
    entries = "".join(
        f"<entry><title>{E(a['title'])}</title><link href=\"{url(a['path'])}\"/>"
        f"<id>{url(a['path'])}</id><updated>{E(a.get('updated') or a.get('date', ''))}T00:00:00Z</updated>"
        f"<summary>{E(a.get('description', ''))}</summary></entry>" for a in recent[:30])
    write("feed.xml",
          f'<?xml version="1.0" encoding="utf-8"?><feed xmlns="http://www.w3.org/2005/Atom" xml:lang="{LANG}">'
          f'<title>{E(CFG["title"])}</title><link href="{url("")}"/><id>{url("")}</id><updated>{now}</updated>'
          f'{entries}</feed>')
    return {"ideas": len(ideas), "articles": len(arts), "explore": len(explore), "tags": len(tags)}


def build() -> None:
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    shutil.copy(ROOT / "scripts/style.css", OUT / "style.css")
    shutil.copy(ROOT / "scripts/site.js", OUT / "site.js")
    for f in (ROOT / "scripts/assets").glob("*"):
        shutil.copy(f, OUT / f.name)

    sitemap: list[tuple[str, str]] = []
    stats = {lg: build_lang(lg, sitemap) for lg in LANGS}

    (OUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
        "".join(f"<url><loc>{E(u)}</loc>" + (f"<lastmod>{E(m)}</lastmod>" if m else "") + "</url>\n"
                for u, m in sitemap) + "</urlset>\n", encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n", encoding="utf-8")
    client = CFG_ALL.get("adsense_client", "").strip()
    if client:
        (OUT / "ads.txt").write_text(f"google.com, {client.replace('ca-', '')}, DIRECT, f08c47fec0942fa0\n", encoding="utf-8")

    s = ", ".join(f"{lg}: {v['ideas']} ideas / {v['articles']} articles / {v['explore']} explore" for lg, v in stats.items())
    print(f"built {s}; {len(sitemap)} urls in sitemap -> {OUT.relative_to(ROOT)}/")


if __name__ == "__main__":
    build()

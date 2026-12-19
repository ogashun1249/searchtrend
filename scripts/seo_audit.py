#!/usr/bin/env python3
"""公開済み記事の SEO を点検し、今回直す候補を優先度順に出す（seo-editor エージェントの入力）。

  python3 scripts/seo_audit.py [--gsc runs/<日付>/seo/gsc.json] [--out runs/<日付>/seo/audit.json]

見ること（記事ごと）:
  - title の長さ（検索結果で切れにくい 25〜40 文字）、狙う検索語（frontmatter の keyword）が title の前半にあるか
  - description の長さ（80〜120 文字）と keyword を含むか
  - 本文からの内部リンク（/articles/<slug>）の数、ほかの記事から張られているリンクの数（0 なら孤立）
  - まだリンクしていない関連記事の候補（タグ・カテゴリーが重なる順）
  - 同じ keyword を狙う記事どうしの重複（共食い）
  - Search Console のデータがあれば: 表示回数に対してクリック率が低い（title / description の書き直し候補）、
    平均掲載順位 8〜20 位（もう一押しで1ページ目に届く候補）、title / description に無い検索語
  - data/seo/history.jsonl の過去の変更と、その前後の数値（変更から 14 日以上たったものだけ）

直してから 14 日たっていない記事は候補にしない（効果を測るため、何度もいじらない）。
標準出力に人が読める要約、--out に JSON を書く。
"""
import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import frontmatter  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
HISTORY = ROOT / "data/seo/history.jsonl"
TODAY = dt.datetime.now(dt.timezone(dt.timedelta(hours=9))).date()  # 日本時間
COOLDOWN_DAYS = 14
# 掲載順位ごとのクリック率の目安（これの半分を下回ると title / description の書き直し候補）
EXPECTED_CTR = {1: 0.28, 2: 0.15, 3: 0.10, 4: 0.07, 5: 0.05, 6: 0.04, 7: 0.03, 8: 0.025, 9: 0.02, 10: 0.02}
LINK_RE = re.compile(r"\]\(/articles/([a-z0-9-]+)(?:\.html)?(?:#[^)]*)?\)")


def load_articles() -> list[dict]:
    arts = []
    for p in sorted((ROOT / "content/articles").glob("*.md")):
        meta, body = frontmatter.read(p)
        if meta.get("draft") == "true":
            continue
        tags = meta.get("tags") or []
        arts.append({**meta, "tags": [tags] if isinstance(tags, str) else tags, "path": str(p.relative_to(ROOT)),
                     "body": body, "links_out": sorted(set(LINK_RE.findall(body)) - {meta.get("slug")})})
    return arts


def load_history() -> list[dict]:
    if not HISTORY.exists():
        return []
    return [json.loads(line) for line in HISTORY.read_text(encoding="utf-8").splitlines() if line.strip()]


def contains(text: str, kw: str) -> bool:
    """keyword の語（空白区切り）がすべて text に含まれるか。「Next.js 16.5 Go」は「Next.js 16.5のGo」に一致する。"""
    t = text.lower()
    return all(w in t for w in kw.lower().split())


def days_since(d: str) -> int:
    try:
        return (TODAY - dt.date.fromisoformat(d[:10])).days
    except ValueError:
        return 9999


def audit(arts: list[dict], gsc: dict | None, history: list[dict]) -> list[dict]:
    by_slug = {a["slug"]: a for a in arts}
    inbound = {a["slug"]: [] for a in arts}
    for a in arts:
        for s in a["links_out"]:
            if s in inbound:
                inbound[s].append(a["slug"])
    kw_owner: dict[str, list[str]] = {}
    for a in arts:
        if a.get("keyword"):
            kw_owner.setdefault(a["keyword"].lower(), []).append(a["slug"])
    pages = (gsc or {}).get("pages", {})

    report = []
    for a in arts:
        slug, title, desc, kw = a["slug"], a.get("title", ""), a.get("description", ""), a.get("keyword", "")
        issues, score = [], 0
        if not kw:
            issues.append("keyword（狙う検索語）が未設定")
            score += 3
        else:
            words = kw.lower().split()
            if not contains(title, kw):
                issues.append(f"title に keyword「{kw}」がない")
                score += 3
            elif title.lower().find(words[0]) > len(title) / 2:
                issues.append(f"keyword「{kw}」が title の後半にある")
                score += 1
            if not contains(desc, kw):
                issues.append(f"description に keyword「{kw}」がない")
                score += 1
            if len(kw_owner.get(kw.lower(), [])) > 1:
                issues.append(f"同じ keyword を狙う記事が他にもある: {kw_owner[kw.lower()]}")
                score += 2
        if not 25 <= len(title) <= 40:
            issues.append(f"title が {len(title)} 文字（目安 25〜40）")
            score += 1
        if not 80 <= len(desc) <= 120:
            issues.append(f"description が {len(desc)} 文字（目安 80〜120）")
            score += 1
        candidates = sorted(
            (o for o in arts if o is not a and o["slug"] not in a["links_out"]),
            key=lambda o: (-len(set(o["tags"]) & set(a["tags"])), o.get("category") != a.get("category")))
        candidates = [o["slug"] for o in candidates
                      if set(o["tags"]) & set(a["tags"]) or o.get("category") == a.get("category")][:5]
        if len(arts) > 1 and not inbound[slug]:
            issues.append("ほかの記事から内部リンクが張られていない（孤立）")
            score += 2
        if candidates and len(a["links_out"]) < 2:
            issues.append(f"本文の内部リンクが {len(a['links_out'])} 本。候補: {candidates}")
            score += 1

        g = pages.get(f"/articles/{slug}")
        gsc_info = None
        if g:
            gsc_info = {k: g.get(k) for k in ("clicks", "impressions", "ctr", "position")}
            gsc_info["top_queries"] = g.get("queries", [])[:10]
            p = g.get("position") or 99
            exp = EXPECTED_CTR.get(max(1, min(10, round(p))), 0.01)
            if g["impressions"] >= 50 and g["ctr"] < exp / 2:
                issues.append(f"表示 {g['impressions']} 回でクリック率 {g['ctr']:.1%}（{p} 位の目安 {exp:.0%} の半分未満）。"
                              "title / description を検索語に合わせて書き直す候補")
                score += 5
            if 8 <= p <= 20 and g["impressions"] >= 20:
                issues.append(f"平均 {p} 位。本文の補強と内部リンクで1ページ目を狙える")
                score += 4
            text = (title + desc).lower()
            missing = [q["query"] for q in g.get("queries", [])[:10]
                       if q["impressions"] >= 10 and not all(w in text for w in q["query"].lower().split())]
            if missing:
                issues.append(f"表示が多いのに title / description に無い検索語: {missing[:5]}")
                score += 2

        past = [h for h in history if h.get("slug") == slug]
        last_edit = max((h["date"] for h in past), default="")
        cooling = bool(last_edit) and days_since(last_edit) < COOLDOWN_DAYS
        if days_since(a.get("date", "")) < 3:
            cooling = True  # 公開したばかりの記事はまだ触らない
        effects = []
        for h in past:
            if days_since(h["date"]) >= COOLDOWN_DAYS and h.get("metrics_before") and gsc_info:
                effects.append({"date": h["date"], "field": h.get("field"), "before": h["metrics_before"],
                                "now": {k: gsc_info[k] for k in ("clicks", "impressions", "ctr", "position")}})
        report.append({"slug": slug, "path": a["path"], "title": title, "keyword": kw, "description": desc,
                       "score": 0 if cooling else score, "cooling_down": cooling, "last_seo_edit": last_edit,
                       "links_out": a["links_out"], "links_in": inbound[slug], "link_candidates": candidates,
                       "issues": issues, "gsc": gsc_info, "past_effects": effects})
    report.sort(key=lambda r: -r["score"])
    return report


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--gsc", help="fetch_search_console.py の出力")
    ap.add_argument("--out", help="JSON の出力先")
    a = ap.parse_args()
    gsc = None
    if a.gsc and Path(a.gsc).is_file():
        gsc = json.loads(Path(a.gsc).read_text(encoding="utf-8"))
    report = audit(load_articles(), gsc, load_history())
    result = {"date": TODAY.isoformat(), "has_gsc": gsc is not None,
              "gsc_range": [gsc.get("start"), gsc.get("end")] if gsc else None, "articles": report}
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"SEO audit {TODAY}  articles={len(report)}  search_console={'あり' if gsc else 'なし'}")
    for r in report:
        state = "（直後のため今回は対象外）" if r["cooling_down"] else ""
        print(f"\n[{r['score']}] {r['slug']}{state}\n  title: {r['title']}\n  keyword: {r['keyword'] or '-'}")
        if r["gsc"]:
            g = r["gsc"]
            print(f"  search: 表示 {g['impressions']} / クリック {g['clicks']} / CTR {g['ctr']:.1%} / 平均 {g['position']} 位")
        for i in r["issues"]:
            print(f"  - {i}")
        for e in r["past_effects"]:
            print(f"  * {e['date']} の変更（{e['field']}）: 前 {e['before']} → 今 {e['now']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

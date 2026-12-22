#!/usr/bin/env python3
"""自己改善の会議（/meeting）の材料をまとめる。会議の参加者（ideator・critic・approver）はこのファイルを最初に読む。

  python3 scripts/meeting_brief.py --out runs/<日付>/meeting/brief.json [--days 14]

集めるもの（すべてリポジトリの中から機械的に）:
  - published: 公開済みの記事（事業アイデア・試してみた・ITを楽しむ）の題名・日付・タグ・規模/カテゴリー、英語版の有無
  - series: ITを楽しむ の企画ごとの公開本数・最後の公開日・検索での見られ方、評価日が来た企画、企画を増やせる残りの数
  - audience: 区分ごと・ページごとの表示回数とクリック数（Search Console の数値がある時だけ。無ければ available: false）
  - runs: 直近 --days 日の実行ごとの工程の状態とメモ、選んだ題材と見送った題材、review の差し戻し回数と主な指摘、SUMMARY の申し送り
  - seo: 直近の seo/audit.json の要約と、Search Console の数値（runs/*/seo/gsc.json があれば。無ければ null）
  - decisions: data/meeting/decisions.jsonl の全件と、今日までに評価日（review_on）が来た未評価の決定
  - agenda: data/meeting/agenda.json の現在の項目と、各 run の agenda_used（採用されたか）
  - rules: 会議が変えてはいけないもの（CLAUDE.md の「守ること」など）の場所
判断や要約の文章は作らない（それは会議の参加者の仕事）。
"""
import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

JST = dt.timezone(dt.timedelta(hours=9))  # 日付は日本時間で決める

sys.path.insert(0, str(Path(__file__).resolve().parent))
import frontmatter  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
MEET = ROOT / "data/meeting"


def read_json(p: Path):
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


def published() -> list[dict]:
    out = []
    for folder in ("ideas", "articles", "explore"):
        for p in sorted((ROOT / "content" / folder).glob("*.md")):
            m, body = frontmatter.read(p)
            out.append({
                "kind": {"ideas": "idea", "articles": "trial"}.get(folder, "explore"), "series": m.get("series"), "file": f"content/{folder}/{p.name}",
                "title": m.get("title"), "date": m.get("date"), "updated": m.get("updated"),
                "scale": m.get("scale"), "category": m.get("category"), "tags": m.get("tags"), "keyword": m.get("keyword"),
                "url": f"/{folder}/{m.get('slug')}", "en": (ROOT / "content/en" / folder / p.name).exists(),
                "has_apply_section": ("### 活かし方" in body) or ("### 応用と取り入れ方" in body),
            })
    return out


def review_summary(folder: Path) -> list[dict]:
    out = []
    for f in sorted(folder.glob("*.json")) if folder.exists() else []:
        r = read_json(f) or {}
        issues = r.get("issues") or []
        out.append({"file": str(f.relative_to(ROOT)), "verdict": r.get("verdict"), "scores": r.get("scores"),
                    "issues": [{"severity": i.get("severity"), "problem": (i.get("problem") or "")[:200]} for i in issues[:6]]})
    return out


def summary_tail(p: Path, n: int = 1500) -> str | None:
    if not p.exists():
        return None
    t = p.read_text(encoding="utf-8")
    m = re.search(r"(申し送り|次回)[\s\S]*", t)
    return (m.group(0) if m else t)[-n:]


def runs(days: int) -> list[dict]:
    today = dt.datetime.now(JST).date()
    out = []
    for d in sorted((ROOT / "runs").glob("20??-??-??")):
        try:
            day = dt.date.fromisoformat(d.name)
        except ValueError:
            continue
        if (today - day).days > days:
            continue
        prog = read_json(d / "progress.json") or {}
        topics = read_json(d / "topics.json") or {}
        sel = read_json(d / "ideas/selected.json") or {}
        exp = read_json(d / "explore/selected.json") or {}
        out.append({
            "date": d.name,
            "stages": {k: {"status": v.get("status"), "note": v.get("note")} for k, v in (prog.get("stages") or {}).items()},
            "topics": [{"slug": t.get("slug"), "title_idea": t.get("title_idea"), "impact": t.get("impact"), "buzz": t.get("buzz"),
                        "value": t.get("value")} for t in topics.get("topics") or []],
            "runner_up": topics.get("runner_up"),
            "agenda_used": (topics.get("agenda_used") or []) + (sel.get("agenda_used") or []) + (exp.get("agenda_used") or []),
            "explore_selected": exp.get("selected"), "explore_runner_up": exp.get("runner_up"),
            "ideas_selected": [{"id": s.get("id"), "research_title": s.get("research_title"), "org": s.get("org"),
                                "scale_guess": s.get("scale_guess"), "value": s.get("value")} for s in sel.get("selected") or []],
            "ideas_rejected": sel.get("rejected"),
            "analysis_verdicts": {f.stem: (read_json(f) or {}).get("verdict") for f in sorted((d / "ideas/analysis").glob("*.json"))},
            "reviews": review_summary(d / "reviews") + review_summary(d / "ideas/reviews")
                       + review_summary(d / "explore/reviews"),
            "handover": {"articles": summary_tail(d / "SUMMARY.md"), "ideas": summary_tail(d / "ideas/SUMMARY.md"),
                         "explore": summary_tail(d / "explore/SUMMARY.md")},
        })
    return out


def seo() -> dict:
    audits = sorted((ROOT / "runs").glob("*/seo/audit.json"))
    gsc = sorted((ROOT / "runs").glob("*/seo/gsc.json"))
    a = read_json(audits[-1]) if audits else None
    g = read_json(gsc[-1]) if gsc else None
    return {"audit_file": str(audits[-1].relative_to(ROOT)) if audits else None,
            "audit": (a if isinstance(a, dict) and len(json.dumps(a)) < 20000 else (a and {"note": "大きいのでファイルを直接読む"})),
            "gsc_file": str(gsc[-1].relative_to(ROOT)) if gsc else None,
            "gsc": (g if isinstance(g, dict) and len(json.dumps(g)) < 20000 else (g and {"note": "大きいのでファイルを直接読む"}))}


def audience() -> dict:
    """見る人の数の手がかり。Search Console の直近の数値を区分ごとに合計する（英語版は日本語版と同じ区分に入れる）。"""
    files = sorted((ROOT / "runs").glob("*/seo/gsc.json"))
    g = read_json(files[-1]) if files else None
    if not g:
        return {"available": False, "note": "Search Console の数値がない。表示回数・クリック数を指標にした判定はできない"}
    sections: dict[str, dict] = {}
    pages = []
    for path, p in (g.get("pages") or {}).items():
        parts = [x for x in path.split("/") if x and x != "en"]
        sec = {"ideas": "ideas", "articles": "articles", "category": "articles", "explore": "explore", "series": "explore"}.get(
            parts[0] if parts else "", "other")
        s = sections.setdefault(sec, {"pages": 0, "impressions": 0, "clicks": 0})
        s["pages"] += 1
        s["impressions"] += p.get("impressions", 0)
        s["clicks"] += p.get("clicks", 0)
        pages.append({"path": path, **{k: p.get(k) for k in ("impressions", "clicks", "ctr", "position")},
                      "top_queries": [q.get("query") for q in (p.get("queries") or [])[:5]]})
    pages.sort(key=lambda x: (-(x["clicks"] or 0), -(x["impressions"] or 0)))
    return {"available": True, "start": g.get("start"), "end": g.get("end"), "sections": sections, "top_pages": pages[:20]}


def series(pub: list[dict], views: dict) -> dict:
    cfg = read_json(ROOT / "config/series.json") or {"series": [], "limits": {}}
    today = dt.datetime.now(JST).date().isoformat()
    gsc = {}
    if views["available"]:
        f = sorted((ROOT / "runs").glob("*/seo/gsc.json"))[-1]
        gsc = (read_json(f) or {}).get("pages") or {}
    out = []
    for s in cfg["series"]:
        items = [p for p in pub if p["kind"] == "explore" and p["series"] == s["slug"]]
        hits = [gsc[u] for p in items for u in (p["url"], "/en" + p["url"]) if u in gsc]
        out.append({**s, "published": len(items), "last_published": max((p["date"] for p in items), default=None),
                    "impressions": sum(h.get("impressions", 0) for h in hits) if views["available"] else None,
                    "clicks": sum(h.get("clicks", 0) for h in hits) if views["available"] else None,
                    "due": s["status"] == "trial" and s["review_on"] <= today})
    lim = cfg.get("limits", {})
    trial = sum(s["status"] == "trial" for s in cfg["series"])
    opened = sum(s["status"] in ("trial", "active") for s in cfg["series"])
    room = min(lim.get("new_per_meeting", 1), lim.get("max_trial", 4) - trial, lim.get("max_open", 8) - opened)
    return {"items": out, "can_add": max(0, room), "limits": lim}


def decisions() -> tuple[list[dict], list[dict]]:
    f = MEET / "decisions.jsonl"
    items = []
    if f.exists():
        for line in f.read_text(encoding="utf-8").splitlines():
            if line.strip():
                try:
                    items.append(json.loads(line))
                except json.JSONDecodeError:
                    items.append({"broken_line": line[:200]})
    today = dt.datetime.now(JST).date().isoformat()
    due = [d for d in items if d.get("verdict") == "approve" and d.get("status") in ("open", "applied")
           and (d.get("review_on") or "9999") <= today]
    return items, due


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--days", type=int, default=14)
    a = ap.parse_args()
    items, due = decisions()
    pub, views = published(), audience()
    brief = {
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "published": pub,
        "audience": views,
        "series": series(pub, views),
        "runs": runs(a.days),
        "seo": seo(),
        "decisions": items,
        "due_for_evaluation": due,
        "agenda": read_json(MEET / "agenda.json"),
        "rules": {
            "must_keep": "CLAUDE.md の「守ること」、.claude/agents/html-builder.md の「デザイン規約」、scripts/check_article.py と fact-checker・idea-reviewer の検査",
            "user_decisions": "定期実行の頻度・時刻、サイトの3区分（事業アイデア・試してみた・ITを楽しむ）そのものの追加・削除、企画の上限（config/series.json の limits）、デザインの変更、収益化（広告・アフィリエイト）の方針、scripts/ の変更、公開済み記事の削除",
            "editable_by_meeting": ["data/meeting/agenda.json", "config/sources.json", "config/idea_sources.json",
                                    "config/series.json（limits を除く。企画の追加と status・review_on・format・名前・説明の変更）",
                                    "config/site.json（サイトの文言だけ: tagline・description・categories の desc と、en の同じ項目）",
                                    ".claude/agents/*.md（meeting の3役と、審査役 fact-checker・idea-reviewer・explore-reviewer を除く）", ".claude/commands/daily-run.md", ".claude/commands/idea-run.md",
                                    ".claude/commands/explore-run.md"],
        },
    }
    out = ROOT / a.out
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(brief, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"wrote {a.out}: {len(brief['published'])} published, {len(brief['runs'])} runs, "
          f"{len(items)} decisions ({len(due)} due for evaluation)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

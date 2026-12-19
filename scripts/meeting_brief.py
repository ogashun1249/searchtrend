#!/usr/bin/env python3
"""自己改善の会議（/meeting）の材料をまとめる。会議の参加者（ideator・critic・approver）はこのファイルを最初に読む。

  python3 scripts/meeting_brief.py --out runs/<日付>/meeting/brief.json [--days 14]

集めるもの（すべてリポジトリの中から機械的に）:
  - published: 公開済みの記事（事業アイデア・試してみた）の題名・日付・タグ・規模/カテゴリー、英語版の有無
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
    for folder in ("ideas", "articles"):
        for p in sorted((ROOT / "content" / folder).glob("*.md")):
            m, body = frontmatter.read(p)
            out.append({
                "kind": "idea" if folder == "ideas" else "trial", "file": f"content/{folder}/{p.name}",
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
        out.append({
            "date": d.name,
            "stages": {k: {"status": v.get("status"), "note": v.get("note")} for k, v in (prog.get("stages") or {}).items()},
            "topics": [{"slug": t.get("slug"), "title_idea": t.get("title_idea"), "impact": t.get("impact"), "buzz": t.get("buzz"),
                        "value": t.get("value")} for t in topics.get("topics") or []],
            "runner_up": topics.get("runner_up"),
            "agenda_used": (topics.get("agenda_used") or []) + (sel.get("agenda_used") or []),
            "ideas_selected": [{"id": s.get("id"), "research_title": s.get("research_title"), "org": s.get("org"),
                                "scale_guess": s.get("scale_guess"), "value": s.get("value")} for s in sel.get("selected") or []],
            "ideas_rejected": sel.get("rejected"),
            "analysis_verdicts": {f.stem: (read_json(f) or {}).get("verdict") for f in sorted((d / "ideas/analysis").glob("*.json"))},
            "reviews": review_summary(d / "reviews") + review_summary(d / "ideas/reviews"),
            "handover": {"articles": summary_tail(d / "SUMMARY.md"), "ideas": summary_tail(d / "ideas/SUMMARY.md")},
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
    brief = {
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "published": published(),
        "runs": runs(a.days),
        "seo": seo(),
        "decisions": items,
        "due_for_evaluation": due,
        "agenda": read_json(MEET / "agenda.json"),
        "rules": {
            "must_keep": "CLAUDE.md の「守ること」、.claude/agents/html-builder.md の「デザイン規約」、scripts/check_article.py と fact-checker・idea-reviewer の検査",
            "user_decisions": "定期実行の頻度・時刻、サイトの区分の追加・削除、デザインの変更、収益化（広告・アフィリエイト）の方針、scripts/ の変更、公開済み記事の削除",
            "editable_by_meeting": ["data/meeting/agenda.json", "config/sources.json", "config/idea_sources.json",
                                    ".claude/agents/*.md（meeting の3役を除く）", ".claude/commands/daily-run.md", ".claude/commands/idea-run.md"],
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

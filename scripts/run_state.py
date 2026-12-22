#!/usr/bin/env python3
"""日ごとの実行状態（runs/<YYYY-MM-DD>/progress.json）を扱う。オーケストレーターの「状態の記録係」。

  python3 scripts/run_state.py init            # 今日の runs/<YYYY-Www>/ を作る（既にあれば何もしない）
  python3 scripts/run_state.py show            # 今日の状態を表示
  python3 scripts/run_state.py set <stage> <status> [--note "..."]
  python3 scripts/run_state.py topic <slug> <stage> <status> [--note "..."]
  python3 scripts/run_state.py --week 2026-12-15 show

stage: collect, select, verify, draft, review, seo, build, publish（試してみた: /daily-run）
       scout, idea_select, analyze, idea_draft, idea_review, idea_build, idea_publish（事業アイデア: /idea-run）
       explore_select, explore_make, explore_review, explore_build, explore_publish（ITを楽しむ: /explore-run）
status: pending, in_progress, done, failed, skipped
"""
import argparse
import datetime as dt
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STAGES = ["collect", "select", "verify", "draft", "review", "seo", "build", "publish",
          "scout", "idea_select", "analyze", "idea_draft", "idea_review", "idea_build", "idea_publish",
          "explore_select", "explore_make", "explore_review", "explore_build", "explore_publish",
          "meeting_brief", "meeting_propose", "meeting_critique", "meeting_rebut", "meeting_decide", "meeting_apply",
          "meeting_publish"]
STATUSES = ["pending", "in_progress", "done", "failed", "skipped"]


# 定期実行は日本時間 8:00。実行環境の時計が UTC でも、日付は日本時間で決める。
JST = dt.timezone(dt.timedelta(hours=9))


def this_week() -> str:
    """実行の単位は1日。runs/<YYYY-MM-DD>/ を作る（関数名は互換のため残している）。"""
    return dt.datetime.now(JST).date().isoformat()


def now() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def path_for(week: str) -> Path:
    return ROOT / "runs" / week / "progress.json"


def load(week: str) -> dict:
    p = path_for(week)
    if not p.exists():
        sys.exit(f"{p} がありません。先に init を実行してください。")
    return json.loads(p.read_text())


def save(week: str, state: dict) -> None:
    state["updated_at"] = now()
    path_for(week).write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--week", default=this_week())
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init")
    sub.add_parser("show")
    s = sub.add_parser("set")
    s.add_argument("stage", choices=STAGES)
    s.add_argument("status", choices=STATUSES)
    s.add_argument("--note", default="")
    t = sub.add_parser("topic")
    t.add_argument("slug")
    t.add_argument("stage", choices=STAGES)
    t.add_argument("status", choices=STATUSES)
    t.add_argument("--note", default="")
    a = ap.parse_args()

    week = a.week
    if a.cmd == "init":
        d = ROOT / "runs" / week
        for sub_dir in ["collect", "verify", "drafts", "reviews", "seo",
                        "ideas/scout", "ideas/analysis", "ideas/drafts", "ideas/reviews",
                        "explore/drafts", "explore/reviews"]:
            (d / sub_dir).mkdir(parents=True, exist_ok=True)
        if not path_for(week).exists():
            save(week, {"week": week, "created_at": now(),
                        "stages": {s: {"status": "pending", "note": ""} for s in STAGES},
                        "topics": {}, "log": []})
            print(f"created runs/{week}/")
        else:
            print(f"runs/{week}/ already exists (resume)")
        print(json.dumps(load(week), ensure_ascii=False, indent=2))
        return 0

    state = load(week)
    if a.cmd == "show":
        print(json.dumps(state, ensure_ascii=False, indent=2))
        return 0
    if a.cmd == "set":
        state["stages"][a.stage] = {"status": a.status, "note": a.note}
        state["log"].append({"at": now(), "stage": a.stage, "status": a.status, "note": a.note})
    elif a.cmd == "topic":
        topic = state["topics"].setdefault(a.slug, {})
        topic[a.stage] = {"status": a.status, "note": a.note}
        state["log"].append({"at": now(), "topic": a.slug, "stage": a.stage, "status": a.status, "note": a.note})
    save(week, state)
    print(f"{week}: {a.cmd} {getattr(a, 'slug', '')} {a.stage} -> {a.status}".replace("  ", " "))
    return 0


if __name__ == "__main__":
    sys.exit(main())

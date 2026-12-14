#!/usr/bin/env python3
"""config/sources.json の oss_releases.repos から、直近 N 日のリリースを取得して JSON に保存する。

使い方:
  python3 scripts/fetch_github_releases.py --out runs/2026-W51/collect/github_releases.json

出力は1リリース1件の配列。本文は先頭 1500 文字に切り詰める（コンテキスト節約のため）。
取得に失敗したリポジトリは errors に入れて続行する。
"""
import argparse
import datetime as dt
import json
import os
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def api_get(path: str):
    if shutil.which("gh"):
        r = subprocess.run(["gh", "api", path], capture_output=True, text=True)
        if r.returncode == 0:
            return json.loads(r.stdout)
    req = urllib.request.Request(f"https://api.github.com/{path}")
    req.add_header("Accept", "application/vnd.github+json")
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=30) as res:
        return json.loads(res.read().decode())


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--days", type=int, default=None)
    args = ap.parse_args()

    cfg = json.loads((ROOT / "config/sources.json").read_text())
    days = args.days or cfg.get("lookback_days", 7)
    since = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=days)
    repos = cfg["groups"]["oss_releases"]["repos"]

    releases, errors = [], []
    for repo in repos:
        try:
            data = api_get(f"repos/{repo}/releases?per_page=10")
        except Exception as e:  # noqa: BLE001
            errors.append({"repo": repo, "error": str(e)[:200]})
            continue
        for rel in data:
            published = rel.get("published_at") or rel.get("created_at")
            if not published:
                continue
            when = dt.datetime.fromisoformat(published.replace("Z", "+00:00"))
            if when < since or rel.get("draft"):
                continue
            releases.append({
                "repo": repo,
                "tag": rel.get("tag_name"),
                "name": rel.get("name"),
                "published_at": published,
                "prerelease": rel.get("prerelease", False),
                "url": rel.get("html_url"),
                "body_head": (rel.get("body") or "")[:1500],
            })

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"since": since.isoformat(), "releases": releases, "errors": errors},
                              ensure_ascii=False, indent=2))
    print(f"{len(releases)} releases from {len(repos) - len(errors)}/{len(repos)} repos -> {out}")
    if errors:
        print(f"errors: {[e['repo'] for e in errors]}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())

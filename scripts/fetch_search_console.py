#!/usr/bin/env python3
"""Google Search Console の検索データ（直近 28 日）を取ってくる。認証情報が無ければ何もせず終わる。

  pip install -q -r requirements-seo.txt
  python3 scripts/fetch_search_console.py runs/<日付>/seo/gsc.json

認証: サービスアカウントの JSON キーを、次のどちらかで渡す（リポジトリには絶対に置かない）。
  - 環境変数 GSC_CREDENTIALS_JSON に JSON の中身そのもの
  - 環境変数 GOOGLE_APPLICATION_CREDENTIALS に JSON ファイルのパス
サービスアカウントのメールアドレスを Search Console のプロパティに「ユーザー（制限付きで可）」として追加しておく。
対象のプロパティは config/site.json の search_console_site（例: sc-domain:qwer.date）。

出力（JSON）:
  {"site": ..., "start": ..., "end": ..., "pages": {"/articles/foo": {"clicks", "impressions", "ctr", "position",
   "queries": [{"query", "clicks", "impressions", "ctr", "position"}, ...]}}}
ページの URL は /articles/foo の形にそろえる（古い .html の URL もまとめる）。
"""
import datetime as dt
import json
import os
import sys
from pathlib import Path
from urllib.parse import quote, urlparse

ROOT = Path(__file__).resolve().parent.parent
CFG = json.loads((ROOT / "config/site.json").read_text())
SCOPES = ["https://www.googleapis.com/auth/webmasters.readonly"]


def credentials():
    raw = os.environ.get("GSC_CREDENTIALS_JSON", "").strip()
    path = os.environ.get("GOOGLE_APPLICATION_CREDENTIALS", "").strip()
    if not raw and not (path and Path(path).is_file()):
        return None
    from google.oauth2 import service_account
    if raw:
        return service_account.Credentials.from_service_account_info(json.loads(raw), scopes=SCOPES)
    return service_account.Credentials.from_service_account_file(path, scopes=SCOPES)


def norm(page_url: str) -> str:
    p = urlparse(page_url).path or "/"
    if p.endswith(".html"):
        p = p[:-5]
    if p.endswith("/index"):
        p = p[:-6] or "/"
    return p.rstrip("/") or "/"


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    out = Path(sys.argv[1])
    creds = credentials()
    if creds is None:
        print("skipped: Search Console の認証情報が設定されていない（GSC_CREDENTIALS_JSON）")
        return 0
    from google.auth.transport.requests import AuthorizedSession
    site = CFG.get("search_console_site") or f"sc-domain:{urlparse(CFG['base_url']).hostname}"
    end = dt.datetime.now(dt.timezone(dt.timedelta(hours=9))).date() - dt.timedelta(days=3)  # 直近 2〜3 日は確定していない
    start = end - dt.timedelta(days=27)
    api = f"https://searchconsole.googleapis.com/webmasters/v3/sites/{quote(site, safe='')}/searchAnalytics/query"
    s = AuthorizedSession(creds)

    def query(dims):
        r = s.post(api, json={"startDate": start.isoformat(), "endDate": end.isoformat(),
                              "dimensions": dims, "rowLimit": 5000, "dataState": "final"}, timeout=60)
        if r.status_code != 200:
            raise SystemExit(f"Search Console API error {r.status_code}: {r.text[:300]}")
        return r.json().get("rows", [])

    pages: dict[str, dict] = {}
    for row in query(["page"]):
        p = pages.setdefault(norm(row["keys"][0]), {"clicks": 0, "impressions": 0, "_pos": 0.0, "queries": []})
        p["clicks"] += row["clicks"]
        p["impressions"] += row["impressions"]
        p["_pos"] += row["position"] * row["impressions"]
    for row in query(["page", "query"]):
        p = pages.setdefault(norm(row["keys"][0]), {"clicks": 0, "impressions": 0, "_pos": 0.0, "queries": []})
        p["queries"].append({"query": row["keys"][1], "clicks": row["clicks"], "impressions": row["impressions"],
                             "ctr": round(row["ctr"], 4), "position": round(row["position"], 1)})
    for p in pages.values():
        imp = p["impressions"]
        p["ctr"] = round(p["clicks"] / imp, 4) if imp else 0.0
        p["position"] = round(p.pop("_pos") / imp, 1) if imp else None
        p["queries"].sort(key=lambda q: -q["impressions"])
        p["queries"] = p["queries"][:20]
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"site": site, "start": start.isoformat(), "end": end.isoformat(), "pages": pages},
                              ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"wrote {out}: {len(pages)} pages, {start}..{end}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

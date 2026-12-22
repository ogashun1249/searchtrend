# Search Trend Weekly

2日に1回、次の3種類の日本語コンテンツ（と英語版）を作り、Cloudflare（qwer.date）に公開する仕組みです。
- 事業アイデア（/ideas）: 公的機関や日米の企業・研究機関の新しい研究から、市場・競合・ビジネスモデル・提供形態まで検証した新規事業アイデア（`/idea-run`）。
- 試してみた（/articles）: OSS の公式アップデート、AIの研究と公式発表、ITニュース、Qiita・Zenn・はてなブックマーク、Reddit から話題の技術を拾い、実際に動かして解説（`/daily-run`）。
- ITを楽しむ（/explore）: ミニツールやクイズなど、上の2つ以外で見る人を増やす IT のコンテンツ（`/explore-run`）。企画は `config/series.json` にあり、自己改善の会議（`/meeting`）が増やし、結果を見て続けるか終えるかを決めます。
記事の作成は Claude Code のサブエージェントが分担して行います。

## 使い方

```bash
pip install -r requirements.txt
claude "/daily-run"        # 記事 3 本（既定）
claude "/daily-run 2"      # 記事 2 本
claude "/idea-run"         # 事業アイデア 最大 3 本
claude "/explore-run"      # ITを楽しむ 1 本
claude "/meeting"          # 自己改善の会議（新しい企画・題材・やり方）
```

2日に1回の定期実行は Claude Code の scheduled task（クラウド）で `/idea-run`・`/daily-run`・`/explore-run`・`/meeting` を順に実行します。
途中で止まった日は同じコマンドで、`runs/<日付>/progress.json` の続きから再開します。

## 構成（グラフ）

```mermaid
flowchart LR
  subgraph collect[1. 収集 - 5並列]
    C1[collector<br>oss_releases]
    C5[collector<br>ai_research]
    C2[collector<br>it_news]
    C3[collector<br>qiita]
    C4[collector<br>reddit]
  end
  O((オーケストレーター<br>/daily-run))
  O --> collect --> S[2. 題材選び<br>topics.json]
  S --> V[3a. verifier<br>実際に動かす]
  V --> W[3b. writer<br>原稿]
  W --> G{check_article.py}
  G -- NG --> W
  G -- OK --> F[3c. fact-checker<br>審査]
  F -- revise 最大2回 --> W
  F -- pass --> H[4. html-builder]
  H --> P[5. publisher<br>git push]
  P --> GH[Cloudflare Workers<br>qwer.date]
```

| エージェント | ファイル | モデル | 役割 |
|---|---|---|---|
| オーケストレーター | `.claude/commands/daily-run.md` | セッションのモデル | 工程の順番、ゲート、状態の記録。自分では書かない |
| collector | `.claude/agents/collector.md` | sonnet | 情報源グループ1つを読んで JSON 化（5並列） |
| verifier | `.claude/agents/verifier.md` | opus | 題材を実際にインストールして動かし、証拠を残す |
| writer | `.claude/agents/writer.md` | opus | 検証結果から記事原稿を書く／直す |
| fact-checker | `.claude/agents/fact-checker.md` | opus | 出典とログに照らして pass / revise を判定 |
| html-builder | `.claude/agents/html-builder.md` | sonnet | HTML 生成と SEO・リンク・表記の検査 |
| publisher | `.claude/agents/publisher.md` | sonnet | commit・push・公開確認 |

## 設計の根拠（Anthropic の公式指針との対応）

| 観点 | 採用したこと | 参照 |
|---|---|---|
| グラフ | 固定の工程は**プロンプトチェーン**、収集は**並列化（セクション分け）**、題材ごとの作業は**オーケストレーター＋ワーカー**、審査は**評価者－最適化者ループ**。工程が予測できる所はエージェントの自由に任せない | [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents) |
| プロンプト | 各エージェントは役割・手順・出力形式・禁止事項だけを書いた「ちょうどよい高さ」のプロンプト。分岐ルールを並べず、出力例を1つ示す | [Effective context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) |
| コンテキスト | エージェント間はファイルで受け渡し、依頼文はパスだけ（必要な時に読む）。サブエージェントは新しいコンテキストで動き、要約だけを返す。取得結果は切り詰めて保存 | 同上 |
| ツール（ACI） | 取得・検査・ビルド・状態管理は決定的なスクリプトにし、エージェントには小さく重ならない道具だけを渡す。各エージェントの tools は最小限 | Building effective agents |
| ループ | ゲート（check_article.py）と評価役（fact-checker）は書き手と分離し、差し戻しは最大2回で打ち切る。評価基準は明示し、しきい値で判定 | [Harness design for long-running apps](https://www.anthropic.com/engineering/harness-design-long-running-apps) |
| ハーネス | 開始時に `pwd`・git log・`progress.json` を読む決まった手順、工程ごとの状態記録、git による履歴で、途中停止からの再開を可能にする | [Effective harnesses for long-running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents) |
| 単純さ | 余計な層は置かない。評価役がモデル単体で十分な品質になったと分かれば外す、という前提で各部品を独立させている | Harness design for long-running apps |

## 公開と収益化

- 公開先は **Cloudflare Workers**（静的アセットのみ、独自ドメイン `qwer.date`）。`main` に push すると Cloudflare がビルドして公開します。
  - 設定は `wrangler.jsonc`（`site/` を配信、無い URL は `404.html`）
  - ビルドコマンド: `pip install -r requirements.txt && python3 scripts/build_site.py`
  - デプロイコマンド: `npx wrangler deploy`
  - サイトには GitHub のアカウント名やリポジトリは出ません。リポジトリは非公開でも構いません。
- `.github/workflows/build-check.yml` はビルドが通るかを確かめるだけで、公開はしません。
- AdSense: 審査に通ったら `config/site.json` の `adsense_client` に `ca-pub-...` を入れると、
  全ページに広告コードと `ads.txt` が出力されます。審査の申請はご自身で行ってください。
- アフィリエイト: `config/site.json` の `affiliates` にリンクとキーワードを入れると、関係する記事の末尾にだけ表示されます。

## 検索対策（SEO）

サイト側（ビルドで毎回自動）:
- URL は拡張子なし（`/articles/<slug>`）。Cloudflare は `/foo.html` を `/foo` へリダイレクトするので、canonical・sitemap・内部リンクをこの形にそろえています。
- 全ページに title / description / canonical / OGP（`scripts/assets/og.png`）、記事に構造化データ（BlogPosting・BreadcrumbList）、トップに WebSite。
- `sitemap.xml`（lastmod つき）と `robots.txt`。記事が1本だけのタグページと空のカテゴリーは `noindex` にして sitemap から外します。
- `python3 scripts/check_site.py` が全ページを機械的に検査します（html-builder が毎回実行）。

定期実行の中（`/daily-run` の seo 工程、2日に1回）:
1. `scripts/fetch_search_console.py` が Search Console の直近28日の数値を取る（認証情報がある時だけ）。
2. `scripts/seo_audit.py` が記事ごとの問題（keyword・title・description・内部リンク・クリック率・順位）を点数順に出す。
3. `seo-editor` エージェントが、新しい記事への内部リンクを足し、既存記事を最大3本だけ直す。事実は変えない。
4. 変更は `data/seo/history.jsonl` に残り、14日以上たった変更は次回以降の点検で「前後の数値」と比べられます。直してから14日は同じ記事を触りません。

ご自身でやること:
- Google Search Console に `qwer.date` を「ドメイン」プロパティで登録し、`https://qwer.date/sitemap.xml` を送信する。
  （HTML タグで確認する場合は `config/site.json` の `site_verification.google` に content の値を入れる）
- 任意: Search Console の数値を自動改善に使う場合は、Google Cloud でサービスアカウントを作り、そのメールアドレスを
  Search Console のユーザーに追加し、JSON キーを定期実行の環境の環境変数 `GSC_CREDENTIALS_JSON` に入れる（リポジトリには置かない）。

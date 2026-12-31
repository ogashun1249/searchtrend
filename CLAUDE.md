# searchtrend

qwer.date（Cloudflare Workers の静的アセット）に記事を公開するリポジトリ。記事は日本語で書き、同じ内容の英語版（/en/）も出す。
サイトは3つの区分からなる。
- 事業アイデア（メイン、/ideas）: 公的機関や日米の企業・研究機関が直近に発表した研究から、市場・競合・ビジネスモデル・
  提供形態まで検証した新規事業アイデアを紹介する。小資本で始められるもの（scale: small）と大規模投資が要るもの（large）を分ける。
- 試してみた（/articles）: 世界的に大きな影響を持つ技術（Linux・Kubernetes・OpenStack・OpenShift などの基盤OSS、Anthropic・OpenAI・
  著名な研究機関のAI研究、Confidential Computing、Web技術）の話題性の高い動きを、一次情報（公式リリース・発表、ITニュース、
  Qiita・Zenn・はてなブックマーク、Reddit）から拾い、実際に手を動かして検証して解説する。
- ITを楽しむ（/explore）: 上の2つ以外で、サイトを見る人を増やす IT のコンテンツ（ミニツール、クイズなど）。中身の企画（シリーズ）は
  `config/series.json` にあり、/meeting が新しい企画を考えて試験公開し、結果を見て定番にするか終えるかを決める。
事業アイデアと試してみたは、世界の技術革新への貢献、応用先、試しやすさ・事業化しやすさ・既存のものへの取り入れやすさの観点で書く。

## 定期実行（2日に1回、日本時間 8:00、毎月の奇数日）
1. `/idea-run` で事業アイデアを 0〜3 本（手順は `.claude/commands/idea-run.md`）。
2. `/daily-run` で試してみた記事を 1 本（手順は `.claude/commands/daily-run.md`）。
3. `/explore-run` で「ITを楽しむ」のコンテンツを 0〜1 本（手順は `.claude/commands/explore-run.md`）。
4. `/meeting` でアイデアマン（ideator）・敵対者（critic）・承認者（approver）の会議を開き、新しい企画・次の題材・記事の型・サイトの文言・やり方を決めて反映する
   （手順は `.claude/commands/meeting.md`）。前回の決定の結果もここで評価し、続けるか戻すかを決める（自己改善ループ）。
どれも途中で止まった日は、同じコマンドでその日の `runs/<日付>/progress.json` から再開する。
英語版の原稿と図は、HTML化の工程で html-builder が日本語版から翻訳して作る。サイトの「次回更新」は `config/site.json` の schedule から出す
（定期実行の時刻を変えたら schedule も合わせる）。

## ディレクトリ
- `config/sources.json` 試してみた記事の収集先の一覧（追加・削除はここだけで行う）
- `config/idea_sources.json` 事業アイデアの元になる研究の探し先と、市場調査で優先する出典
- `config/series.json` ITを楽しむ の企画の一覧と上限（/meeting が増やす。上限はユーザーだけが変える）
- `config/site.json` サイト名、URL、AdSense、アフィリエイト設定
- `runs/<YYYY-MM-DD>/` その日の作業場所。エージェント間の受け渡しはすべてここのファイルで行う
- `content/ideas/*.md` 公開済みの事業アイデア記事（frontmatter に type: idea、scale）
- `content/articles/*.md` 公開済みの試してみた記事の原稿（frontmatter 付き Markdown）
- `content/explore/*.md` 公開済みの ITを楽しむ の原稿（type: explore、series）、`content/widgets/<slug>/*.html` ページの中で動く部品（英語版は en/）
- `content/en/{ideas,articles,explore}/*.md` 英語版の原稿（日本語版と同じファイル名。source_sha で日本語版の版を記録）、`content/figures/<slug>/en/*.svg` 英語版の図
- `data/meeting/` 会議の決定の記録（decisions.jsonl）と、次の実行が読むアジェンダ（agenda.json）
- `site/` 生成された HTML（日本語は /、英語は /en/）。手で編集しない。`python3 scripts/build_site.py` で作り直す
- `scripts/` 決定的な処理（取得、検査、ビルド）。エージェントは同じ処理を手書きせず、これを呼ぶ

## 守ること
- 記事は、その分野を初めて学ぶ人に教えるつもりで書く（ユーザーの方針 2026-12-31。細かい決まりは `.claude/agents/writer.md`）。
- 事実は必ず出典URLとセットで扱う。出典のない主張は記事に書かない。
- 検証で実行していないことを「試した」と書かない。結果はそのままの出力を根拠にする。
- 事業アイデアの市場規模・競合などの数字は、必ず出典と年を添える。成功を約束する書き方をしない。
- 他サイトの文章を転載しない。引用は短く、出典を明記する。
- アフィリエイトリンクは記事内容と関係があるものだけ。記事冒頭に広告を含む旨の表記を入れる。
- 秘密情報（APIキー等）をコミットしない。

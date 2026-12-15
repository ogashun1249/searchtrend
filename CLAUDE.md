# searchtrend

qwer.date（Cloudflare Workers の静的アセット）に日本語の記事を公開するリポジトリ。サイトは2つの区分からなる。
- 事業アイデア（メイン、/ideas）: 公的機関や日米の企業・研究機関が直近に発表した研究から、市場・競合・ビジネスモデル・
  提供形態まで検証した新規事業アイデアを紹介する。小資本で始められるもの（scale: small）と大規模投資が要るもの（large）を分ける。
- 試してみた（/articles）: OSSの公式リリース、ITニュース、Qiita、Reddit から新しい技術を拾い、実際に動かして解説する。

## 定期実行（2日に1回）
1. `/idea-run` で事業アイデアを 0〜3 本（手順は `.claude/commands/idea-run.md`）。
2. `/daily-run` で試してみた記事を 1 本（手順は `.claude/commands/daily-run.md`）。
どちらも途中で止まった日は、同じコマンドでその日の `runs/<日付>/progress.json` から再開する。

## ディレクトリ
- `config/sources.json` 試してみた記事の収集先の一覧（追加・削除はここだけで行う）
- `config/idea_sources.json` 事業アイデアの元になる研究の探し先と、市場調査で優先する出典
- `config/site.json` サイト名、URL、AdSense、アフィリエイト設定
- `runs/<YYYY-MM-DD>/` その日の作業場所。エージェント間の受け渡しはすべてここのファイルで行う
- `content/ideas/*.md` 公開済みの事業アイデア記事（frontmatter に type: idea、scale）
- `content/articles/*.md` 公開済みの試してみた記事の原稿（frontmatter 付き Markdown）
- `site/` 生成された HTML。手で編集しない。`python3 scripts/build_site.py` で作り直す
- `scripts/` 決定的な処理（取得、検査、ビルド）。エージェントは同じ処理を手書きせず、これを呼ぶ

## 守ること
- 事実は必ず出典URLとセットで扱う。出典のない主張は記事に書かない。
- 検証で実行していないことを「試した」と書かない。結果はそのままの出力を根拠にする。
- 事業アイデアの市場規模・競合などの数字は、必ず出典と年を添える。成功を約束する書き方をしない。
- 他サイトの文章を転載しない。引用は短く、出典を明記する。
- アフィリエイトリンクは記事内容と関係があるものだけ。記事冒頭に広告を含む旨の表記を入れる。
- 秘密情報（APIキー等）をコミットしない。

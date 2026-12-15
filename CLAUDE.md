# searchtrend

3日に1回、ネット上の一次情報（OSSの公式リリース、AIの研究と公式発表、ITニュース、Qiita・Zenn・はてなブックマーク、Reddit）からITトレンドを拾い、
実際に手を動かして検証し、日本語の解説記事（HTML）として Cloudflare（Workers の静的アセット）（qwer.date）に公開するリポジトリ。

## 定期実行（3日に1回、記事1本）
`/daily-run` を実行する。手順はすべて `.claude/commands/daily-run.md` にある。
途中で止まった日は、同じコマンドでその日の `runs/<日付>/progress.json` から再開する。

## ディレクトリ
- `config/sources.json` 収集先の一覧（追加・削除はここだけで行う）
- `config/site.json` サイト名、URL、AdSense、アフィリエイト設定
- `runs/<YYYY-MM-DD>/` その日の作業場所。エージェント間の受け渡しはすべてここのファイルで行う
- `content/articles/*.md` 公開済み記事の原稿（frontmatter 付き Markdown）
- `site/` 生成された HTML。手で編集しない。`python3 scripts/build_site.py` で作り直す
- `scripts/` 決定的な処理（取得、検査、ビルド）。エージェントは同じ処理を手書きせず、これを呼ぶ

## 守ること
- 事実は必ず出典URLとセットで扱う。出典のない主張は記事に書かない。
- 検証で実行していないことを「試した」と書かない。結果はそのままの出力を根拠にする。
- 他サイトの文章を転載しない。引用は短く、出典を明記する。
- アフィリエイトリンクは記事内容と関係があるものだけ。記事冒頭に広告を含む旨の表記を入れる。
- 秘密情報（APIキー等）をコミットしない。

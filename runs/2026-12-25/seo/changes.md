# SEO の変更 2026-12-25

Search Console の数値はこの回は無い（過去の変更の効果は判定できない）。

title・description・keyword・updated はどの記事も変えていない。

## bun-1-5-compile-aot-benchmark（内部リンク1本を追加）

- 場所: 技術のしくみの末尾
- before: なし
- after: この違いは[JITとAOTの違いを5問で確かめる](/explore/jit-aot-quiz)クイズで試せます。
- 理由: 同時に公開するクイズと、JIT と AOT の違いという主題が同じ。
- 新記事へのリンクもここに足すと本文が 5,131 文字になり上限 5,000 を超えたため、そちらは nextjs の記事に置いた。

## nextjs-16-5-go-support（内部リンク1本を追加）

- 場所: まとめの箇条書きの末尾
- before: なし
- after: Go は TypeScript の `tsc` コマンドの作り直しにも使われていて、[TypeScript 7.1の速度を実測 7.0の約2倍でメモリは約半分](/articles/typescript-7-1-vs-7-0-benchmark)で型検査の速さを測っています。
- 理由: 新記事への入口。Go と TypeScript が共通する。

## 変えなかった候補

- kubernetes-1-38-dra-partitionable-devices（孤立、score 2）: GPU の割り当てと話題がつながる既存記事が無いため、リンクを張らない。
- git-3-sha256-default-migration: 直後の変更があり対象外。新記事との関係も薄い。
- deterministic-torrent-infohash-open-weight-models（description 122 文字）: 直後の変更があり対象外。

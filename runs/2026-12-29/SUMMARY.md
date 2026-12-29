# 試してみた 2026-12-29

## トレンド上位5件
1. Claude Desktop の端末確認の仕組みが批判を受け、Anthropic が削除（HN 2,806pt）
2. M4 Max の Linux で電池の持ちが最大2.8倍（HN 738pt）
3. SHA-512 への新しい衝突攻撃の研究（HN 648pt）
4. OpenSSH 10.7（12-28、HN 479pt）
5. Ansible の公式レジストリへの侵入（HN 391pt。調査が継続中）

## 公開
- OpenSSH 10.7の既定の鍵はP-384 旧版との互換を実測
  - https://qwer.date/articles/openssh-10-7-default-key-post-quantum
  - https://qwer.date/en/articles/openssh-10-7-default-key-post-quantum
  - 検証 success（localhost の範囲）。3つの版の総当たり45通りのログインで、失敗した13通りはすべて耐量子の鍵。今の Ed25519 の鍵は 10.7 でもそのまま使えた。一般ユーザーでのビルド、Ubuntu のパッケージ版、GitHub などの外部サービスは未確認
  - 審査は1回目 revise（must 2）、2回目で pass

## ITを楽しむ
- pip の error: externally-managed-environment の原因は？（エラー原因さがしの1本目）。詳細は explore/SUMMARY.md

## SEO
- git-3-sha256-default-migration: 新しい記事への内部リンク1本

## 見送った題材
- chrome-157-html-in-canvas: 予定の回だったが、前日公開で影響の大きい OpenSSH 10.7 を優先。会議で予定から外した
- ruby-4-1-zjit-benchmark（12-31 を目安）、rust-1-101-function-opt-level（01-01）、fastapi-mcp-support（01-03）
- dav1d 1.6（4コアでは差が出にくい）、Ansible の侵入（調査が継続中）

## 申し送り
- 公開の途中で、自動モードが main への push を一度止めた。ユーザーの過去の依頼を確かめてから、1回やり直して通った
- 記事が上限に近く、typescript-7-1-vs-7-0-benchmark に内部リンクを足せなかった。kubernetes-1-38-dra-partitionable-devices はリンク元が無いまま
- GitHub の releases は全件 403、Phoronix の本文は 403、Reddit の RSS は全滅。公式ページ、LWN、HN で補った

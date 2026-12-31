---
title: ZJITとYJITを比較 Ruby 4.1を速くする機能を3つの処理で実測
keyword: ZJIT YJIT 比較
slug: ruby-4-1-zjit-vs-yjit-warmup
date: 2026-12-31
level: 初級
description: Ruby 4.1.0 で、プログラムを速くする機能 ZJIT と YJIT を比較しました。小さな3つの処理では差がなく、どちらも使わない場合より短く終わりました。しくみと、自分の処理での測り方も初歩から説明します。
category: devtools
tags: [ruby, zjit, yjit, 性能測定]
stack: [Ruby 4.1.0, ZJIT, YJIT, Liquid 5.14.1, Ubuntu 24.04]
sources:
  - https://www.ruby-lang.org/en/news/2026/12/25/ruby-4-1-0-released/
  - https://railsatscale.com/2026-12-22-is-zjit-as-fast-as-yjit-yet/
  - https://speakerdeck.com/nao_072/20261030-lt
verify_dir: runs/2026-12-31/verify/ruby-4-1-zjit-vs-yjit-warmup
---

> **この記事のポイント**
> - プログラミング言語 Ruby の 4.1 で、実行を速くする新しい機能 {{ZJIT|Ruby 4.0 で入った新しい JIT。YJIT の次世代版として開発されている}} が、本番で使える段階になりました。
> - 手元の3つの処理では、ZJIT も従来の {{YJIT|Ruby で以前から本番に使われてきた JIT。起動時に --yjit を付けると有効になる}} も、使わない場合より短く終わりました。**ZJIT と YJIT の間は、3つとも「差なし」**です。
> - 同じ処理を繰り返す Ruby のプログラムがあるなら、起動時の指定を1つ替えて比べられます。

## 解説：Ruby 4.1 で ZJIT と YJIT の比較が必要になった理由

Ruby は、Web サービス作りなどに使われるプログラミング言語です。2026 年 12 月 25 日に Ruby 4.1.0 が公開され、実行を速くする ZJIT と YJIT を比較して選ぶ場面が増えました。

### Ruby はなぜ遅くなることがあるのか

コンピューターの計算役である CPU は、人が書いた Ruby のコードを直接は読めません。Ruby は、コードを細かい命令に直し、1つずつ読み取りながら実行します。同じ所を何度も通ると、この手間が積み重なります。

そこで、よく使う所を CPU が直接読める形に変換するのが {{JIT|Just-in-Time の略。プログラムを動かしながら、よく使う所を機械語に変換して速くする方式}} です。

外国語のレシピなら、ふだんの Ruby は毎回1行ずつ訳して料理する人です。JIT は、何度も作る料理の訳を紙に書いておきます。書く時間はかかりますが、次からは訳さずに作れます。

たとえと違い、変換は料理1品まるごとではなく、よく呼ばれる部分ごとに行います。

### YJIT と ZJIT の関係

どちらも Ruby に入っている JIT です。YJIT は以前から本番で使われ、ZJIT はその次世代版にあたります。[公式発表](https://www.ruby-lang.org/en/news/2026/12/25/ruby-4-1-0-released/)は YJIT の利用者に、ZJIT も試して速いほうを使うよう勧めています。

ただし、実際のアプリに近い 16 件の性能テストでは、平均で約 3% 遅い日（12 月 22 日、公式発表）も、約 2% 速い日（25 日、[開発者の記事](https://railsatscale.com/2026-12-22-is-zjit-as-fast-as-yjit-yet/)）もありました。

## 技術のしくみ：速くなる前に変換の時間がかかる

![Ruby のコードが1命令ずつ実行され、何度も呼ばれた所は ZJIT が機械語に変える流れ](fig:how-it-works)

JIT なしなら、ずっと図の上の道です。{{インタープリター|プログラムの命令を1つずつ読み取りながら、その場で実行していくしくみ}} が命令を1つずつ実行します。

JIT を使う時も、最初は上の道です。何度も呼ばれた所だけが下の道に移り、{{機械語|CPU が直接読んで実行できる命令の並び。人が書いたコードを変換して作る}}に変わります。`ruby --help` によると、ZJIT が変換を始めるのは、既定で 30 回呼ばれてからです。

### 暖機：本来の速さが出るまでの準備

変換にも時間を使うので、JIT は出だしで負けることがあります。変換が進み、本来の速さが出るまでを「暖機」と呼びます。

開発者の記事では、Shopify の店舗ページを配信するアプリの暖機に、ZJIT が 35〜45 分、YJIT が 5〜10 分かかりました。

### 累積時間：始めからの合計で比べる

累積時間は、1回目の始めから、ある回が終わるまでの合計です。次は説明用の数字です。

| 方法 | 3回目までの累積 | 10回目までの累積 |
|---|---|---|
| 準備なし。毎回5秒 | 15秒 | 50秒 |
| 準備あり。1回目は20秒、次から1秒 | 22秒 | 29秒 |

1回の速さは「1秒」が勝ちます。でも、3回で終わる仕事なら準備なしが先に終わります。だから累積で比べました。

## 実践：3つの処理で累積時間を測る

### 環境と依存関係

| 項目 | バージョン・内容 |
|---|---|
| OS | Ubuntu 24.04.5 LTS（x86_64） |
| CPU / メモリ | Intel Xeon 2.30GHz 4コア / 15GiB |
| Ruby | 4.1.0（公式ソースからビルド） |
| gcc | 13.3.0。C 言語のコードを、動く形に変える道具 |
| {{Rust|安全さと速さを重視したプログラミング言語。ZJIT を含む Ruby のビルドに使う}} | 1.100.1。ZJIT を入れるには 1.85.0 以降が必要 |
| libssl-dev、libyaml-dev、zlib1g-dev | 順に、暗号通信、設定ファイルなどに使う YAML 形式の読み書き、圧縮のための部品 |
| 追加の部品 | {{Liquid|HTML などのひな形にデータを流し込むための Ruby の部品}} 5.14.1 |

ソース（元のコード）を動く形に組み立てる作業がビルドで、gcc から下の3行はその道具です。

### 手順

1. ビルドの道具を入れます。ターミナル（文字で命令を打つ画面）で打ちます。`sudo` は管理者として動かす指定です。`E:` で始まる行が出ずに終われば成功です。

```bash
sudo apt-get update && sudo apt-get install -y build-essential curl libssl-dev libyaml-dev zlib1g-dev
```

gcc は `build-essential` に含まれます。筆者は管理者として `sudo` なしで実行しました。まっさらな Ubuntu では未確認です。

Rust は [公式の導入ページ](https://www.rust-lang.org/tools/install)の案内で入れます。Ubuntu 24.04 の標準の Rust は 1.75 で、ZJIT には古すぎます。入れたらターミナルを開き直し、`rustc --version` で 1.85.0 以降と出れば成功です。

2. ファイルをまとめる作業用のフォルダーを作り、移動します。何も表示されなければ成功です。

```bash
mkdir -p ~/jittry && cd ~/jittry
```

3. `~/jittry` で、Ruby 4.1.0 のソースを取得します。`ruby-4.1.0.tar.gz` ができれば成功です。

```bash
curl -fLO https://cache.ruby-lang.org/pub/ruby/4.1/ruby-4.1.0.tar.gz
```

4. 正しいファイルか確かめるため、公式発表の {{SHA-256|ファイルの中身から計算する256ビットの値。公式の値と一致すれば、同じファイルだと確かめられる}} の値と照合します。`OK` と出れば成功です。違えば手順3に戻ります。

```bash
echo "26d71377347b7d8c608b562684ebdcd052737586da1b0891c4766ec65a6be2d3  ruby-4.1.0.tar.gz" | sha256sum -c
```

5. 圧縮をほどいて、中に移動します。何も表示されなければ成功です。

```bash
tar xzf ruby-4.1.0.tar.gz && cd ruby-4.1.0
```

6. `~/jittry/ruby-4.1.0` で、ビルドの設定をします。`--prefix` は入れる場所の指定です。最後に `YJIT support` と `ZJIT support` が `yes` と出れば成功です。違えば手順1の Rust を確かめます。無いか古ければ入れ直し、もう一度設定します。

```bash
./configure --prefix=$HOME/jittry/ruby --disable-install-doc
```

7. 同じ場所でビルドして入れます。手元では設定から通して 3 分 11 秒でした。`~/jittry/ruby/bin` に `ruby` ができれば成功です。

```bash
make -j4 && make install
```

8. `~/jittry` に戻り、測る処理の1つで使う Liquid を入れます。`Successfully installed liquid-5.14.1` と出れば成功です。

```bash
cd ~/jittry && ./ruby/bin/gem install liquid -v 5.14.1 --no-document
```

9. 計測用のプログラムを `~/jittry/race.rb` に保存します。することは4つです。

- JIT なし・YJIT・ZJIT のそれぞれで、Ruby を新しく起動する
- 同じ処理を繰り返し、1回終わるたびに累積時間を書き留める
- 順番を替えながら 10 回測り、真ん中の値と幅を出す
- ZJIT が相手を追い抜いた回を探す

`JITS` の行が起動方法、`COUNT.times` の行が累積時間の記録です。

```{ .ruby title="~/jittry/race.rb" }
# 使い方: ruby race.rb work_fib.rb [繰り返し=10] [生データの保存先.jsonl]
# work ファイルには COUNT(回数) と WORK(1回分の処理) を書く
require "json"
JITS = { "none" => ["--disable-jit"], "yjit" => ["--yjit"], "zjit" => ["--zjit"] }

if ARGV[0] == "--child"
  require File.expand_path(ARGV[1])
  now = -> { Process.clock_gettime(Process::CLOCK_MONOTONIC, :microsecond) }
  cum = Array.new(COUNT, 0)
  last = nil
  start = now.call
  COUNT.times { |i| last = WORK.call; cum[i] = now.call - start }
  rss = File.read("/proc/self/status")[/VmHWM:\s+(\d+)/, 1].to_i if File.exist?("/proc/self/status")
  puts JSON.generate(ruby: RUBY_DESCRIPTION, result: last.to_s.sum, peak_kb: rss, cum_us: cum)
  exit
end

def med(a) = a.sort.then { |s| (s[(s.size - 1) / 2] + s[s.size / 2]) / 2.0 }

# ZJIT の累積時間が相手を下回り、最後までそのままになる最初の回(なければ nil)
def crossover(other, zjit)
  behind = zjit.each_index.select { |i| zjit[i] >= other[i] }.last
  return 0 if behind.nil?
  behind + 1 < zjit.size ? behind + 1 : nil
end

work, rounds, save = ARGV[0], (ARGV[1] || 10).to_i, ARGV[2]
runs = Hash.new { |h, k| h[k] = [] }
rounds.times do |r|
  JITS.keys.permutation.to_a[r % 6].each do |jit| # 順番を毎回入れ替える
    out = IO.popen([RbConfig.ruby, *JITS[jit], __FILE__, "--child", work], &:read)
    abort "#{jit} failed" unless $?.success?
    runs[jit] << JSON.parse(out)
    File.write(save, JSON.generate(work:, round: r + 1, jit:, **runs[jit].last) + "\n", mode: "a") if save
  end
end
abort "結果が一致しない" unless runs.values.flatten.map { |x| x["result"] }.uniq.size == 1

total = runs.transform_values { |rs| rs.map { |x| x["cum_us"].last / 1e6 } }
puts "== #{work} =="
total.each do |jit, t|
  printf("%-4s 累積 %.3f 秒 (%.3f-%.3f)  最大メモリ %.1f MB\n", jit, med(t), *t.minmax,
         med(runs[jit].map { |x| x["peak_kb"].to_i }) / 1024)
end
%w[none yjit].each do |o|
  hits = runs[o].zip(runs["zjit"]).map { |a, z| (i = crossover(a["cum_us"], z["cum_us"])) && [i + 1, z["cum_us"][i] / 1e6] }
  got = hits.compact
  a, z = total[o].minmax, total["zjit"].minmax
  verdict = a[0] <= z[1] && z[0] <= a[1] ? "差なし(幅が重なる)" : (z[1] < a[0] ? "ZJIT が短い" : "#{o} が短い")
  printf("%s→zjit: 最後の累積は %s。入れ替わり %d/%d 回", o, verdict, got.size, hits.size)
  printf("、%g 回目 (%d-%d)、%.4f 秒 (%.4f-%.4f)", med(got.map(&:first)), *got.map(&:first).minmax,
         med(got.map(&:last)), *got.map(&:last).minmax) if got.any?
  puts
end
```

10. 測る処理を、性質を変えて `~/jittry` に3つ保存します。`COUNT` が繰り返す回数、`WORK` が1回分の処理です。

1つ目は、自分自身を何度も呼ぶ計算です。

```{ .ruby title="~/jittry/work_fib.rb" }
def fib(n) = n < 2 ? n : fib(n - 1) + fib(n - 2)
COUNT = 2_000
WORK = -> { fib(20) }
```

2つ目は、5,000 個の数を変換・選別・合計する処理です。`{ |x| ... }` の部分を{{ブロック|メソッドに渡す「ひとかたまりの処理」。each などの繰り返しで、1件ごとに何をするかを書く}}と呼びます。

```{ .ruby title="~/jittry/work_blocks.rb" }
NUMS = (1..5_000).to_a
COUNT = 1_000
WORK = -> {
  NUMS.map { |x| x * 3 }.select { |x| x.even? }
      .each_with_index.map { |x, i| x + i }
      .reduce(0) { |a, x| a + x % 7 }
}
```

3つ目は、200 行の表を HTML にする処理です。

```{ .ruby title="~/jittry/work_liquid.rb" }
require "liquid"
ROWS = Array.new(200) { |i| { "id" => i, "name" => "item#{i}", "price" => i * 10 } }
# [[ ]] は、読み込むときに Liquid の二重の波かっこへ置き換える
TEMPLATE = Liquid::Template.parse(<<~HTML.gsub("[[", "{" * 2).gsub("]]", "}" * 2))
  <table>{% for r in rows %}<tr class="{% cycle 'odd', 'even' %}"><td>[[ r.id ]]</td>
  <td>[[ r.name | upcase | escape ]]</td><td>{% if r.price > 1000 %}<b>[[ r.price ]]</b>{% else %}[[ r.price ]]{% endif %}</td></tr>{% endfor %}</table>
HTML
COUNT = 2_000
WORK = -> { TEMPLATE.render("rows" => ROWS) }
```

11. `~/jittry` で計測します。「結果」のような表示が出れば成功です。残りの2つはファイル名を替えます。

```bash
./ruby/bin/ruby race.rb work_fib.rb
```

### 結果

`work_fib.rb` の出力です。`none` は JIT なしです。まず、上の3行の「累積」を見てください。

```text
== work_fib.rb ==
none 累積 0.979 秒 (0.888-1.101)  最大メモリ 13.7 MB
yjit 累積 0.145 秒 (0.121-0.225)  最大メモリ 14.2 MB
zjit 累積 0.150 秒 (0.127-0.193)  最大メモリ 14.9 MB
none→zjit: 最後の累積は ZJIT が短い。入れ替わり 10/10 回、2 回目 (2-5)、0.0008 秒 (0.0006-0.0020)
yjit→zjit: 最後の累積は 差なし(幅が重なる)。入れ替わり 6/10 回、46.5 回目 (1-1717)、0.0059 秒 (0.0005-0.1116)
```

時間は1回目の処理の直前から測り、Ruby の起動や準備は含みません。

#### 最後までの累積時間

測るたびに時間は少し変わるので、10 回測って{{中央値|測った値を小さい順に並べたとき、真ん中に来る値。極端な値の影響を受けにくい}}を出しました。かっこ内は最小〜最大です。

幅が重なれば、順位が変わりうるので「差なし」です。表は横に見比べます。

| 処理 | JIT なし | YJIT | ZJIT |
|---|---|---|---|
| fib(20) を 2,000 回 | 0.979秒（0.888〜1.101） | 0.145秒（0.121〜0.225） | 0.150秒（0.127〜0.193） |
| ブロックを 1,000 回 | 0.625秒（0.535〜0.913） | 0.344秒（0.298〜0.450） | 0.323秒（0.282〜0.506） |
| Liquid を 2,000 回 | 5.019秒（4.201〜5.727） | 1.394秒（1.205〜1.734） | 1.339秒（1.193〜1.668） |

つまり、JIT の効果は3つとも出ました。YJIT と ZJIT は、どちらが速いとも言えません。もう1セット測っても同じ結論でした。載せた数字は、図も1セット目です。

#### 何回目で追い抜くか

ZJIT の累積が JIT なしより短くなり、最後まで続いた回です。変換の時間を取り戻した所です。

中央値は fib が 2 回目（0.0008秒）、ブロックが 38 回目（0.020秒）、Liquid が 14.5 回目（0.031秒）です。14.5 は真ん中2つの平均です。

YJIT と ZJIT では回が安定しません。YJIT どうし、ZJIT どうしで2回分の記録を比べても、10 組中 3〜6 組で「追い抜き」が出ました。ばらつきでも起きるので、選ぶ基準には使えません。

#### Liquid は、1回だけなら JIT なしが短い

![Liquid の累積時間を JIT なし・YJIT・ZJIT で比べた図](fig:liquid-warmup)

「1回目まで」と「100回目まで」を見比べてください。1回目までは、JIT なし 2.3、YJIT 12.7、ZJIT 20.3 ミリ秒です。100 回目までなら 239、95、120 ミリ秒で、JIT ありが短くなります。

つまり、**Liquid の処理を1回だけして終わるなら、JIT なしが短く済みました**。fib の1回目は、3つの幅が重なり「差なし」です。

共有の仮想マシンで測ったので、ばらつきは大きめです。「差なし」は差がゼロという証明ではなく、追い抜く秒数も処理と環境で変わります。

## まとめ

- まず JIT の有無から比べると、違いが見えやすそうです。
- YJIT で困っていなければ、急いで替える理由はなさそうです。
- 次は `COUNT` に回数、`WORK` に自分の処理を書いたファイルを作り、`race.rb` に渡してみてください。

### 活かし方

何も付けずに `ruby` を起動すると、JIT は無効です。ZJIT は `ruby --zjit ファイル名` で使います。`--jit` は YJIT です。

繰り返しの多い集計や、HTML をまとめて作る処理に使えそうです（業務では未検証）。

{{Rails|Ruby で Web サービスを作るための、定番の土台になる部品集}} のアプリでは測っていません。公式発表は、`config.yjit = false` にし、起動時に読まれる設定ファイルで `RubyVM::ZJIT.enable` を呼ぶよう勧めています。

実行前に変換する [Bun 1.5 の bun compile](/articles/bun-1-5-compile-aot-benchmark) とは、変換の時期が逆です。

## 参考リンク

- [Ruby 4.1.0 Released（公式）](https://www.ruby-lang.org/en/news/2026/12/25/ruby-4-1-0-released/)
- [Is ZJIT as Fast as YJIT Yet?（Rails at Scale）](https://railsatscale.com/2026-12-22-is-zjit-as-fast-as-yjit-yet/)
- [Ruby 4.0 での先行のスライド（Speaker Deck）](https://speakerdeck.com/nao_072/20261030-lt)

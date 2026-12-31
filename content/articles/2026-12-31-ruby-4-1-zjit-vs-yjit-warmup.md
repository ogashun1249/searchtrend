---
title: ZJITとYJITの比較をRuby 4.1で実測 3処理とも差なし
keyword: ZJIT YJIT 比較
slug: ruby-4-1-zjit-vs-yjit-warmup
date: 2026-12-31
level: 初級
description: ZJITとYJITの比較を、Ruby 4.1.0と小さな3処理で行いました。最後までの累積時間は「差なし」で、どちらもJITなしより短く済みました。自分の処理で測れるスクリプトも載せます。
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
> - Ruby 4.1 で、プログラムを動かしながら速くするしくみ {{ZJIT|Ruby 4.0 で入った新しい JIT。YJIT の次世代版として開発されている}} が、本番で使える段階になりました。
> - 手元の小さな3処理では、ZJIT も従来の {{YJIT|Ruby で以前から本番に使われてきた JIT。起動時に --yjit を付けると有効になる}} も、使わない場合より短く終わりました。**ZJIT と YJIT は、3処理とも「差なし」**です。
> - 集計やテンプレートの描画など、同じ処理を何度も繰り返す Ruby のプログラムを持つ人は、起動時の引数を1つ替えるだけで比べられます。

## 解説：Ruby 4.1 で ZJIT と YJIT の比較が必要になった理由

Ruby 4.1.0 が 2026 年 12 月 25 日に公開され、ZJIT と YJIT のどちらを使うか、比較して選ぶ場面が増えました。[公式発表](https://www.ruby-lang.org/en/news/2026/12/25/ruby-4-1-0-released/)は YJIT の利用者に、ZJIT も試して、自分のアプリで速いほうを使うよう勧めています。

12 月 22 日時点の公式の測定では、小さな性能テストを除く 49 件中 30 件で ZJIT が YJIT より速い一方、実アプリに近い 16 ベンチマークでは平均約 3% 遅いそうです。筆者の実測ではなく、手元とは処理も条件も違います。

どちらも {{JIT|Just-in-Time の略。プログラムを動かしながら、よく使う所を機械語に変換して速くする方式}} です。弱点は、{{暖機|JIT がよく使う所を見つけて変換し終え、本来の速さが出るまでの準備期間。ウォームアップとも呼ぶ}}の長さです。

[Shopify の開発チームの記事](https://railsatscale.com/2026-12-22-is-zjit-as-fast-as-yjit-yet/)によると、同社の店舗ページを配信するアプリでは、暖機に ZJIT が 35〜45 分、YJIT が 5〜10 分かかりました。暖まった後の速さは、ほぼ互角だそうです。

日本語では、[Ruby 4.0 の時点で JIT なし・YJIT・ZJIT の暖機を比べたスライド](https://speakerdeck.com/nao_072/20261030-lt)が先にあります。筆者は 4.1.0 を使い、始めからの合計時間がどこで逆転するかを測りました。

## 技術のしくみ：速くなる前に変換の時間がかかる

![Ruby のコードが、最初は1命令ずつ実行され、何度も呼ばれると ZJIT が機械語に変換して速くなる流れ](fig:how-it-works)

Ruby はふつう、コードを内部用の命令に直し、{{インタープリター|プログラムの命令を1つずつ読み取りながら、その場で実行していくしくみ}} で動かします。JIT を有効にすると、何度も呼ばれる所を{{機械語|CPU が直接読んで実行できる命令の並び。人が書いたコードを変換して作る}}に変えます。

`ruby --help` によると、ZJIT が変換を始めるのは既定で 30 回呼ばれてからです。変換にも時間を使うので、出だしは JIT なしに負けることがあります。

4.1 の ZJIT は、小さなメソッドと、それに渡した{{ブロック|メソッドに渡す「ひとかたまりの処理」。each などの繰り返しで、1件ごとに何をするかを書く}}を、呼び出し元に埋め込めるようになりました。公式発表は、`each` とブロックを1つのループにまとめる例を挙げています。

何も付けずに `ruby` を起動すると、JIT は無効です。手元の 4.1.0 では `--jit` が `--yjit` と同じ意味なので、ZJIT を使うなら `--zjit` と書きます。

## 実践：3つの処理で累積時間を測る

### 環境と依存関係

| 項目 | バージョン・内容 |
|---|---|
| OS | Ubuntu 24.04.5 LTS（仮想マシン、x86_64） |
| CPU / メモリ | Intel Xeon 2.30GHz 4コア / 15GiB |
| Ruby | 4.1.0（公式ソースからビルド） |
| ビルドの道具 | gcc 13.3.0、{{Rust|安全さと速さを重視したプログラミング言語。ZJIT を含む Ruby のビルドに使う}} 1.100.1（ZJIT には 1.85.0 以降が必要）、libssl-dev、libyaml-dev、zlib1g-dev |
| 追加の部品 | {{Liquid|HTML などのひな形にデータを流し込むための Ruby の部品}} 5.14.1 |

### 手順

1. 作業ディレクトリを作って移動します。以降はすべて `~/jittry` から始めます。

```bash
mkdir -p ~/jittry && cd ~/jittry
```

2. 公式のソースを取得します。

```bash
curl -fLO https://cache.ruby-lang.org/pub/ruby/4.1/ruby-4.1.0.tar.gz
```

3. 公式発表にある {{SHA-256|ファイルの中身から計算する256ビットの値。公式の値と一致すれば、同じファイルだと確かめられる}} の値と照合します。`OK` と出れば進みます。

```bash
echo "26d71377347b7d8c608b562684ebdcd052737586da1b0891c4766ec65a6be2d3  ruby-4.1.0.tar.gz" | sha256sum -c
```

4. 展開して、中に移動します。

```bash
tar xzf ruby-4.1.0.tar.gz && cd ruby-4.1.0
```

5. ビルドの設定をします（`~/jittry/ruby-4.1.0` で実行）。最後の要約で `YJIT support` と `ZJIT support` が `yes` か確かめます。ZJIT が `yes` でなければ、`rustc --version` で Rust が 1.85.0 以降か確かめ、そろえてからやり直します。

```bash
./configure --prefix=$HOME/jittry/ruby --disable-install-doc
```

6. ビルドして入れます。手元では、設定から通して 3 分 11 秒でした。

```bash
make -j4 && make install
```

7. `~/jittry` に戻り、Liquid を入れます。

```bash
cd ~/jittry && ./ruby/bin/gem install liquid -v 5.14.1 --no-document
```

8. 計測用のスクリプトを保存します。JIT なし・YJIT・ZJIT を、順番を入れ替えながら毎回新しく起動して測ります。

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

9. 測る処理を3つ保存します。1つ目は、自分自身を何度も呼ぶ計算です。

```{ .ruby title="~/jittry/work_fib.rb" }
def fib(n) = n < 2 ? n : fib(n - 1) + fib(n - 2)
COUNT = 2_000
WORK = -> { fib(20) }
```

2つ目は、ブロックを多く使う配列の処理です。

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

10. `~/jittry` で実行します。ほかの2つは、ファイル名を替えて同じように動かします。

```bash
./ruby/bin/ruby race.rb work_fib.rb
```

### 結果

`work_fib.rb` の出力です。

```text
== work_fib.rb ==
none 累積 0.979 秒 (0.888-1.101)  最大メモリ 13.7 MB
yjit 累積 0.145 秒 (0.121-0.225)  最大メモリ 14.2 MB
zjit 累積 0.150 秒 (0.127-0.193)  最大メモリ 14.9 MB
none→zjit: 最後の累積は ZJIT が短い。入れ替わり 10/10 回、2 回目 (2-5)、0.0008 秒 (0.0006-0.0020)
yjit→zjit: 最後の累積は 差なし(幅が重なる)。入れ替わり 6/10 回、46.5 回目 (1-1717)、0.0059 秒 (0.0005-0.1116)
```

累積時間は、処理の1回目の直前から測りました。Ruby の起動、部品の読み込み、データの準備は含みません。

以下の数字は 10 回の{{中央値|測った値を小さい順に並べたとき、真ん中に来る値。極端な値の影響を受けにくい}}で、かっこ内は最小〜最大です。この幅が重なるときは「差なし」としました。

#### 最後までの累積時間

| 処理 | JIT なし | YJIT | ZJIT |
|---|---|---|---|
| fib(20) を 2,000 回 | 0.979秒（0.888〜1.101） | 0.145秒（0.121〜0.225） | 0.150秒（0.127〜0.193） |
| ブロックを 1,000 回 | 0.625秒（0.535〜0.913） | 0.344秒（0.298〜0.450） | 0.323秒（0.282〜0.506） |
| Liquid を 2,000 回 | 5.019秒（4.201〜5.727） | 1.394秒（1.205〜1.734） | 1.339秒（1.193〜1.668） |

引き換えに、最大メモリは JIT なしより少し増えました。中央値の差は fib と Liquid で約 0.5〜2MB、ブロックで約 6〜9MB です。

#### 入れ替わる回数と秒

ZJIT の累積が相手を下回り、最後まで抜き返されなくなった最初の回です。3設定を1度ずつ測ったものを1組とし、10 組を比べました。

| 処理 | JIT なし→ZJIT | YJIT→ZJIT | 選ぶなら（この環境での結果） |
|---|---|---|---|
| fib | 2回目（2〜5）、0.0008秒（0.0006〜0.0020）。10/10 組 | 差なし（入れ替わりは 6/10 組） | JIT を入れる。YJIT と ZJIT は決め手なし |
| ブロック | 38回目（2〜266）、0.020秒（0.002〜0.147）。10/10 組 | 差なし（7/10 組） | 同上 |
| Liquid | 14.5回目（8〜55）、0.031秒（0.026〜0.124）。10/10 組 | 差なし（8/10 組） | 同上 |

JIT なしと ZJIT は、もう1セット測っても全組で入れ替わりました。中央値も 2 回目、36 回目、14.5 回目とほぼ同じです。

一方、YJIT と ZJIT の入れ替わりは安定しません。fib の中央値は、1セット目が 46.5 回目、2セット目が 663 回目でした。

同じ JIT どうしも比べると、10 組中 3〜6 組で「入れ替わり」が出ました。この回数は、JIT を選ぶ基準には使えません。

#### 1回だけなら JIT なしが短い例

![Liquid の処理で、1回目・10回目・100回目・2,000回目までの累積時間を JIT なし・YJIT・ZJIT で比べた図](fig:liquid-warmup)

1回目までは、JIT なし 2.3、YJIT 12.7、ZJIT 20.3 ミリ秒です。**1回だけ描画して終わるなら、JIT なしが短く済みました**（起動の時間は除く）。

100 回目までなら 239、95、120 ミリ秒で、JIT ありが短くなります。YJIT と ZJIT は、ここでも「差なし」です。

#### この結果の限界

- 共有の仮想マシンなので、ばらつきが大きめです。「差なし」は、差がゼロという証明ではありません。
- 入れ替わりの秒数は、処理と環境で変わります。暖機に分単位でかかった Shopify のアプリには当てはまりません。
- 先行のスライドとは版も機械も処理も違います。結果の差を 4.1 の改善とは言えません。

## まとめ

- 同じ処理を繰り返すプログラムなら、まず JIT の有無から比べると違いが見えやすそうです。
- YJIT で困っていなければ、急いで替える理由は今回の3処理からは見つかりませんでした。
- 次は `COUNT` に回数、`WORK` に自分の処理を書いたファイルを作り、`race.rb` に渡してみてください。繰り返しは既定の 10 回から減らさないほうが、偶然の差に惑わされにくくなります。

### 活かし方

| 変更点 | 効く製品・運用 | 手元で確かめた出力の有無 |
|---|---|---|
| `--zjit` で起動 | 繰り返しの多い集計や変換 | あり（小さな3処理） |
| `--yjit` と `--zjit` の比較 | メールや HTML をまとめて作る処理 | あり（Liquid の表のみ） |
| 起動の途中から ZJIT を有効にする | {{Rails|Ruby で Web サービスを作るための、定番の土台になる部品集}} のアプリ | なし（公式の紹介のみ） |

Rails について公式発表は、`config.yjit = false` にし、起動時に読まれる設定ファイル（initializer）で `RubyVM::ZJIT.enable` を呼ぶよう勧めています。起動時しか使わないコードの変換を減らすためです。Rails では測っていません。

小さな道具の種としては、コードの変更ごとに `race.rb` を自動で動かし、JIT の選び直しを知らせるしくみに使えそうです（未検証）。

実行前に変換を済ませる [Bun 1.5 の bun compile](/articles/bun-1-5-compile-aot-benchmark) とは、変換の時期が逆です。YJIT の次の世代を担う ZJIT で、Ruby のコードを書き換えずに速くする選択肢が増えました。

## 参考リンク

- [Ruby 4.1.0 Released（公式発表）](https://www.ruby-lang.org/en/news/2026/12/25/ruby-4-1-0-released/)
- [Is ZJIT as Fast as YJIT Yet?（Rails at Scale）](https://railsatscale.com/2026-12-22-is-zjit-as-fast-as-yjit-yet/)
- [Ruby 4.0 で JIT を比べた先行のスライド（Speaker Deck）](https://speakerdeck.com/nao_072/20261030-lt)

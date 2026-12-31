---
topic: ruby-4-1-zjit-vs-yjit-warmup
result: success
environment: Ubuntu 24.04.5 LTS（KVM の仮想マシン、Intel Xeon 2.30GHz 4コア、メモリ 15GiB）、Linux 6.18.44、ruby 4.1.0 (2026-12-25 revision 149c31e378)、rustc 1.100.1、gcc 13.3.0、liquid 5.14.1
---
結論: 3処理とも、JIT なしより ZJIT のほうが最後までの累積時間が短く、逆転は、各組で見て0.5〜147ミリ秒の間に起きた。ZJIT と YJIT は、最後の累積の幅が3処理とも重なり「差なし」。YJIT→ZJIT の入れ替わりの回数は、同じ JIT どうしを比べても出る程度のばらつきなので、選ぶ基準には使えない。

## 試したこと
実行した
1. 公式の ruby-4.1.0.tar.gz を SHA-256 で照合し、YJIT・ZJIT 入りでビルドした（3分11秒）。
2. 3処理 × 3設定（`--disable-jit` / `--yjit` / `--zjit`）を、組ごとに順番を入れ替えて各10回、毎回新しいプロセスで計測した。1回ごとの累積時間を記録した。
3. 同じ計測をもう1セット行った。1セット目を主結果、2セット目を再現性の確認と、計測の前に決めた。2セットで約3分半。
4. 同じ実行の中で最大メモリ（VmHWM）を読んだ。
5. 生データから、同じ JIT の隣り合う回どうしを比べる対照を計算した（追加の計測はなし）。

実行していない
- Rails、`RubyVM::ZJIT.enable` による途中からの有効化、本番アプリ、Shopify の数値の再現、Ruby 4.0 との比較、macOS・Windows・arm64。

測り方の定義
- 累積時間: 処理の1回目の直前から n 回目の終わりまで。**プロセスの起動時間、`require`、データやテンプレートの準備は含まない**。
- 入れ替わり: ZJIT の累積が相手を下回り、そのまま最後まで抜き返されない最初の回。各組（同じ番号の回どうし）で求めた。
- 中央値は**入れ替わった組だけ**の値。最後まで入れ替わらない組は「なし」で、6/10 のように数を添えた。
- 差なし: 最後の累積の最小〜最大の幅が重なること。

## 結果
主結果（1セット目、中央値（最小〜最大））

最後までの累積時間と最大メモリ
| 処理 | JIT なし | YJIT | ZJIT | 最大メモリ（なし / YJIT / ZJIT） |
|---|---|---|---|---|
| fib(20) を2,000回 | 0.979秒（0.888〜1.101） | 0.145秒（0.121〜0.225） | 0.150秒（0.127〜0.193） | 13.7 / 14.2 / 14.9 MB |
| ブロックの多い処理を1,000回 | 0.625秒（0.535〜0.913） | 0.344秒（0.298〜0.450） | 0.323秒（0.282〜0.506） | 64.7 / 71.0 / 73.1 MB |
| liquid で200行の表を2,000回 | 5.019秒（4.201〜5.727） | 1.394秒（1.205〜1.734） | 1.339秒（1.193〜1.668） | 22.1 / 24.0 / 23.4 MB |

入れ替わる回数と秒
| 処理 | JIT なし→ZJIT | YJIT→ZJIT | 選ぶなら（この3処理・この環境での結果） |
|---|---|---|---|
| fib | 10/10組、2回目（2〜5）、0.0008秒（0.0006〜0.0020） | 差なし。6/10組、46.5回目（1〜1,717） | JIT を入れる。YJIT と ZJIT は決め手なし |
| ブロック | 10/10組、38回目（2〜266）、0.020秒（0.002〜0.147） | 差なし。7/10組、25回目（3〜520） | 同上 |
| liquid | 10/10組、14.5回目（8〜55）、0.031秒（0.026〜0.124） | 差なし。8/10組、818回目（2〜1,606） | 同上 |

2セット目（再現性の確認）
| 処理 | 最後の累積（なし / YJIT / ZJIT） | JIT なし→ZJIT | YJIT→ZJIT |
|---|---|---|---|
| fib | 0.952 / 0.133 / 0.174秒 | 10/10組、2回目（1〜3） | 差なし。5/10組、663回目（59〜1,399） |
| ブロック | 0.550 / 0.315 / 0.298秒 | 10/10組、36回目（2〜53） | 差なし。7/10組、23回目（1〜772） |
| liquid | 4.876 / 1.225 / 1.174秒 | 10/10組、14.5回目（6〜45） | 差なし。6/10組、623.5回目（2〜1,750） |

対照: 同じ JIT の隣り合う回どうしでも、10組中3〜6組で「入れ替わり」が出た（例: 1セット目の liquid で YJIT 対 YJIT は 193, 1806, 1, 1, 318回目の5組）。YJIT→ZJIT の 5〜8組は、これと大きくは違わない。

## 記事で使える事実（実測・確認済み）
- ZJIT は JIT なしに対し、3処理 × 2セットの60組すべてで逆転し、最後まで抜き返されなかった。最後の累積の幅も重ならない。
- JIT なし→ZJIT の逆転の中央値は2セットでほぼ同じ（fib 2回目と2回目、ブロック 38回目と36回目、liquid 14.5回目と14.5回目）。
- YJIT→ZJIT の逆転は再現しない（中央値が fib で 46.5回目と663回目、liquid で 818回目と623.5回目）。
- liquid では JIT ありの出だしが遅い。1回目は、なし 2.3ミリ秒、YJIT 12.7ミリ秒、ZJIT 20.3ミリ秒（1セット目の中央値）。2セット目も 2.3 / 12.6 / 19.8ミリ秒。1回だけ描画して終わる処理なら JIT なしが短い。
- 100回目までの liquid の累積は、なし 239、YJIT 95、ZJIT 120ミリ秒（1セット目の中央値）。YJIT と ZJIT の幅は重なる（88〜143 と 108〜169）ので、ここも「差なし」と書く。
- 最大メモリは JIT なしより、中央値で fib と liquid が約0.5〜2MB、ブロックが約6〜9MB 多い。
- 引数なしの既定は JIT 無効。`--jit` は `--yjit` と同じ意味（`ruby --help` の表示）。ZJIT のコンパイル開始の既定は30回の呼び出し（同じく `--help`）。

出典つきの紹介（測っていない）
- 公式発表は、ZJIT を 4.1 で本番に使える段階とし、Rails では `config.yjit = false` にして initializer で `RubyVM::ZJIT.enable` を呼ぶことを勧めている。起動時だけのコードをコンパイルしないため（ruby-lang.org）。
- Shopify の Storefront Renderer では、暖機に ZJIT が35〜45分、YJIT が5〜10分かかった（railsatscale.com）。今回の小さな処理の秒数は、こうしたアプリに当てはめられない。

## 記事で使えるコード
4ファイルで計72行。実行: `ruby race.rb work_fib.rb`（既定は各10回）。liquid だけ `gem install liquid` が要る。自分の処理を測るには、`COUNT` と `WORK` を書いたファイルを渡す。

`example/race.rb`
```ruby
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

`example/work_fib.rb`
```ruby
def fib(n) = n < 2 ? n : fib(n - 1) + fib(n - 2)
COUNT = 2_000
WORK = -> { fib(20) }
```

`example/work_blocks.rb`
```ruby
NUMS = (1..5_000).to_a
COUNT = 1_000
WORK = -> {
  NUMS.map { |x| x * 3 }.select { |x| x.even? }
      .each_with_index.map { |x, i| x + i }
      .reduce(0) { |a, x| a + x % 7 }
}
```

`example/work_liquid.rb`
```ruby
require "liquid"
ROWS = Array.new(200) { |i| { "id" => i, "name" => "item#{i}", "price" => i * 10 } }
TEMPLATE = Liquid::Template.parse(<<~HTML)
  <table>{% for r in rows %}<tr class="{% cycle 'odd', 'even' %}"><td>{{ r.id }}</td>
  <td>{{ r.name | upcase | escape }}</td><td>{% if r.price > 1000 %}<b>{{ r.price }}</b>{% else %}{{ r.price }}{% endif %}</td></tr>{% endfor %}</table>
HTML
COUNT = 2_000
WORK = -> { TEMPLATE.render("rows" => ROWS) }
```

## 注意点・ハマりどころ
- 「入れ替わり 6/10組、46.5回目」だけを見せると ZJIT が追い抜くと読まれる。必ず「差なし」と組の数を添える。
- 入れ替わりの秒数は処理と環境で変わる。「N 秒より短ければ」とは書けない。
- 共有の仮想マシンでばらつきが大きい。liquid の JIT なしは2セット目で 4.249〜6.954秒。CPU の固定はしていない。
- 「幅が重なれば差なし」は控えめな決め方で、差がゼロという証明ではない。
- JIT は起動時から有効なので、liquid は計測前の `require` とテンプレートの解析の間もコンパイルの対象になりうる。
- `topics.json` の下見の表とは比べない。ブロックの処理と liquid のテンプレートは今回書き直した別のもの。
- `topics.json` は speed.ruby-lang.org を「毎日更新」としているが、取得したページに更新頻度の記載はなく、比較対象は CRuby と YJIT（3.4.7 と 4.1.0dev）で ZJIT は確認できなかった。記事で触れるなら見直しが必要。
- 先行例のスライド（Ruby 4.0、Mac）は、ある処理で YJIT が ZJIT より約3.1倍速いとしている。版・機械・処理が違うので、今回との差を 4.1 の改善とは言えない。
- ZJIT のビルドには Rust 1.85.0 以降が要る（公式発表）。

生データは `raw/set*.jsonl`、集計は `raw/analyze.txt` と `raw/early.txt`、コマンドは `log.md`。

## 参照した一次情報
- https://www.ruby-lang.org/en/news/2026/12/25/ruby-4-1-0-released/
- https://railsatscale.com/2026-12-22-is-zjit-as-fast-as-yjit-yet/
- https://speed.ruby-lang.org/
- https://speakerdeck.com/nao_072/20261030-lt （先行例。一次情報ではない）
- https://rubygems.org/api/v2/rubygems/liquid/versions/5.14.1.json （チェックサム）

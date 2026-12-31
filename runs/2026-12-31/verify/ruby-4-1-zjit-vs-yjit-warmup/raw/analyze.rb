# 生データの読み直し。ruby analyze.rb set1-fib.jsonl ...
require "json"
def med(a) = a.sort.then { |s| (s[(s.size - 1) / 2] + s[s.size / 2]) / 2.0 }
# b が a を下回り、最後まで続く最初の回
def cross(a, b)
  l = b.each_index.select { |i| b[i] >= a[i] }.last
  l.nil? ? 1 : (l + 2 <= b.size ? l + 2 : nil)
end
ARGV.each do |f|
  rows = File.readlines(f).map { |l| JSON.parse(l) }
  puts "== #{File.basename(f)}  #{rows.map { |r| r["ruby"][/\+[YZ]JIT/] || "JITなし" }.tally}"
  g = rows.group_by { |r| r["jit"] }.transform_values { |v| v.sort_by { |r| r["round"] }.map { |r| r["cum_us"] } }
  m = g.transform_values { |rs| rs.transpose.map { |c| med(c) } }
  m.each do |j, c|
    per = g[j].map { |x| h = x.size / 2; (x.last - x[h - 1]) / (x.size - h).to_f }
    puts format("%-4s 1回目 %.0f us / 10回目まで %.0f us / 100回目まで %.0f us / 後半の1回平均 %.1f us", j, c[0], c[9], c[99], med(per))
  end
  [%w[none yjit], %w[none zjit], %w[yjit zjit]].each do |a, b|
    i = cross(m[a], m[b])
    lag = m[a].each_index.map { |k| m[b][k] - m[a][k] }.max
    hits = g[a].zip(g[b]).map { |x, y| cross(x, y) }
    ends = [g[a].map(&:last).minmax, g[b].map(&:last).minmax]
    flips = m[a].zip(m[b]).map { |x, y| y < x }.each_cons(2).count { |p, q| p != q }
    puts "#{a}→#{b}: 中央値の曲線での入れ替わり #{i || 'なし'}回目#{i && format(' (%.4f秒)', m[b][i - 1] / 1e6)} / 曲線の先頭交代 #{flips}度 / 最大の遅れ #{lag.round} us / 組ごと #{hits.map { |h| h || '-' }.join(',')} / 最後の幅の重なり #{ends[0][0] <= ends[1][1] && ends[1][0] <= ends[0][1]}"
  end
  # 対照: 同じ設定どうしを比べても入れ替わりは出る
  %w[yjit zjit].each do |j|
    h = g[j].each_index.map { |k| cross(g[j][k], g[j][(k + 1) % g[j].size]) }
    puts "対照 #{j}→#{j}(隣の回): #{h.map { |x| x || '-' }.join(',')}"
  end
end

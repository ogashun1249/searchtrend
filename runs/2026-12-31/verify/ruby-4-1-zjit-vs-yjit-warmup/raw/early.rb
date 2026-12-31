# 最初の1回・10回・100回までの累積(us)と最大メモリ(MB)の「中央値 (最小-最大)」
require "json"
def s(a) = a.sort.then { |x| format("%g (%g-%g)", (x[(x.size - 1) / 2] + x[x.size / 2]) / 2.0, x[0], x[-1]) }
ARGV.each do |f|
  puts "== #{f}"
  File.readlines(f).map { |l| JSON.parse(l) }.group_by { |r| r["jit"] }.sort.each do |j, rs|
    puts "#{j}: " + [1, 10, 100].map { |n| "#{n}回目まで #{s(rs.map { |r| r["cum_us"][n - 1] })}" }.join(" / ") +
         " / メモリ #{s(rs.map { |r| (r["peak_kb"] / 1024.0).round(1) })}"
  end
end

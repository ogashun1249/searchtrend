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

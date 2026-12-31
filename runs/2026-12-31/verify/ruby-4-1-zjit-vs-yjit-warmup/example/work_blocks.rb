NUMS = (1..5_000).to_a
COUNT = 1_000
WORK = -> {
  NUMS.map { |x| x * 3 }.select { |x| x.even? }
      .each_with_index.map { |x, i| x + i }
      .reduce(0) { |a, x| a + x % 7 }
}

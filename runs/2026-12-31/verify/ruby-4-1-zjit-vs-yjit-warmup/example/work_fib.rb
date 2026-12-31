def fib(n) = n < 2 ? n : fib(n - 1) + fib(n - 2)
COUNT = 2_000
WORK = -> { fib(20) }

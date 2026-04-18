import time

def fact_rec(n):
    if not  1 <= n <= 10**5:
        ValueError("Invalid input")

    if n == 0 or n == 1:
        return 1
    return n * fact_rec(n - 1)

def fact_it(n):
    if not 1 <= n <= 10**5:
        ValueError("Invalid input")
    res = 1
    for i in range(2, n + 1):
        res *= i
    return res

if __name__ == '__main__':
    n = 1000
    start = time.perf_counter()
    fact_rec(n)
    end_rec = time.perf_counter() - start

    start = time.perf_counter()
    fact_it(n)
    end_it = time.perf_counter() - start
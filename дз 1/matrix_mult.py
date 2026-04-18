def multiply_matrices():
    n = int(input())
    if not 2 <= n <= 10:
        ValueError("Invalid input")

    a = [list(map(int, input().split())) for _ in range(n)]
    b = [list(map(int, input().split())) for _ in range(n)]

    res = [[0] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            for k in range(n):
                res[i][j] += a[i][k] * b[k][j]

    for row in res:
        print(*(row))

multiply_matrices()
n = int(input())
arr = []
for _ in range(n):
    cmd, *args = input().split()
    for a in args:
        if not a is int:
            ValueError("Invalid input")
    if cmd == 'print':
        print(arr)
    else:
        getattr(arr, cmd)(*map(int, args))
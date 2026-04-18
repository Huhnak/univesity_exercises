n = int(input())
passengers = []
for _ in range(n):
    passengers.append(list(map(int, input().split())))
t = int(input())

count = sum(1 for start, end in passengers if start <= t <= end)
print(count)
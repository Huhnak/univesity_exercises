n, m = map(int, input().split())
arr = list(map(int, input().split()))
a = set(map(int, input().split()))
b = set(map(int, input().split()))

for i in arr:
    if not  1<= i <= 10**9:
        ValueError("Invalid input")
if not 1<= n <= 10**5 or 1 <= m <= 10**5:
    ValueError("Invalid input")


happiness = 0
for i in arr:
    if i in a:
        happiness += 1
    elif i in b:
        happiness -= 1
print(happiness)
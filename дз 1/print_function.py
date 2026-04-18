n = int(input())

if not 1<= n <= 20:
    ValueError("Invalid input")

for i in range(n):
    print(i+1,end='')
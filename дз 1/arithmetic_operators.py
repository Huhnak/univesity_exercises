a = int(input())
b = int(input())

if not 1<=a <= 10**10 or 1<= b <= 10*10:
    ValueError("Invalid input")

print(a+b)
print(a-b)
print(a*b)
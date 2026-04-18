s = input()

if not 0< len(s) <= 1000:
    ValueError("Invalid input")

print(s.swapcase())
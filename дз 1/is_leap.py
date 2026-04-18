def is_leap(year):
    if not 1900 <= year <= 100000:
        ValueError("Invalid input")

    return (year % 4 == 0 and year % 100 != 0) or (year % 400 == 0)

y = int(input())
print(is_leap(y))
def process_list(arr):
    if not 1<= len(arr) <= 10**3:
        raise ValueError("Invalid input")
    return [x**2 if x % 2 == 0 else x**3 for x in arr]

def process_list_gen(arr):
    if not 1<= len(arr) <= 10**3:
        raise ValueError("Invalid input")
    for x in arr:
        yield x**2 if x % 2 == 0 else x**3

# Сравнение: Генератор экономит память, не создавая весь список сразу.
# List comprehension быстрее для малых списков.
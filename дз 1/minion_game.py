def minion_game(string):
    if not 0 < len(string) <= 1_000_000:
        ValueError("Invalid input")

    vowels = 'AEIOU'
    kevin = 0
    stuart = 0
    n = len(string)

    for i in range(n):
        if string[i] in vowels:
            kevin += n - i
        else:
            stuart += n - i

    if kevin > stuart:
        print(f"Кевин {kevin}")
    elif stuart > kevin:
        print(f"Стюарт {stuart}")
    else:
        print("Draw")

s = input()
minion_game(s)
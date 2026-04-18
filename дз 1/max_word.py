import re


def find_max_word(filename):
    with open(filename, 'r', encoding='utf-8') as f:
        text = f.read()

    words = re.findall(r'\b\w+\b', text)
    if not words:
        return

    max_len = max(len(w) for w in words)
    for w in words:
        if len(w) == max_len:
            print(w)


if __name__ == '__main__':
    find_max_word('example.txt')
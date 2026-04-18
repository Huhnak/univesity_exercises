import os
import sys

def find_file(name):
    for root, dirs, files in os.walk('.'):
        if name in files:
            with open(os.path.join(root, name), 'r') as f:
                for _ in range(5):
                    print(f.readline().strip())
            return
    print(f"Файл {name} не найден")

if __name__ == '__main__':
    find_file(sys.argv[1])
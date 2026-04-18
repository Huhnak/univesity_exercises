import os
import sys

def sort_files(path):
    files = [f for f in os.listdir(path) if os.path.isfile(os.path.join(path, f))]
    files.sort(key=lambda x: (os.path.splitext(x)[1], x))
    for f in files:
        print(f)

if __name__ == '__main__':
    sort_files(sys.argv[1])
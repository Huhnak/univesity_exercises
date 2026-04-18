import sys

def my_sum(*args):
    return sum(args)

if __name__ == '__main__':
    args = map(float, sys.argv[1:])
    print(my_sum(*args))
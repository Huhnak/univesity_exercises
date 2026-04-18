def wrapper(f):
    def fun(l):
        res = []
        for n in l:
            clean = n[-10:]
            res.append(f"+7 ({clean[:3]}) {clean[3:6]}-{clean[6:8]}-{clean[8:]}")
        return f(res)
    return fun

@wrapper
def sort_phone(l):
    return sorted(l)

if __name__ == '__main__':
    l = [input() for _ in range(int(input()))]
    print(*sort_phone(l), sep='\n')

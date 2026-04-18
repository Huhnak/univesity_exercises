import operator

def person_lister(f):
    def inner(people):
        if not 1<= len(people) <= 10:
            raise ValueError("Invalid input")
        people.sort(key=lambda x: int(x[2]))
        return [f(p) for p in people]
    return inner

@person_lister
def name_format(person):
    return ("Mr. " if person[3] == "M" else "Ms. ") + person[0] + " " + person[1]

if __name__ == '__main__':
    people = [input().split() for i in range(int(input()))]
    print(*name_format(people), sep='\n')

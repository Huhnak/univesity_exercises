students = []
n = int(input())

if not 2<= n <= 5:
    ValueError("Invalid input")

for _ in range(n):
    name = input()
    score = float(input())
    students.append([name, score])

scores = sorted(list(set([x[1] for x in students])))
second_lowest = scores[1]

result = sorted([x[0] for x in students if x[1] == second_lowest])
for name in result:
    print(name)
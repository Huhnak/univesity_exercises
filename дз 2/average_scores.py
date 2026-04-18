def compute_average_scores(scores):

    if not 0 < len(scores) <= 100:
        raise ValueError("Invalid input")
    print(len(scores[0]))
    for r in scores:
        if not  0<len(r)<=100:
            raise ValueError("Invalid input")
    return tuple(sum(student_scores)/len(student_scores) for student_scores in zip(*scores))

if __name__ == '__main__':
    n, x = map(int, input().split())
    scores = [list(map(float, input().split())) for _ in range(x)]
    for avg in compute_average_scores(scores):
        print(round(avg, 1))
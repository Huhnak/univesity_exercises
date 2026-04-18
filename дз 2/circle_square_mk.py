import random
import math

def circle_square_mk(r, n):
    hits = 0
    for _ in range(n):
        x, y = random.uniform(-r, r), random.uniform(-r, r)
        if x**2 + y**2 <= r**2:
            hits += 1
    # Площадь квадрата (2r)^2 = 4r^2
    return (hits / n) * (4 * r**2)

# Погрешность уменьшается пропорционально 1/sqrt(n).
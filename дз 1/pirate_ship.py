capacity, n_items = map(int, input().split())
items = []
for _ in range(n_items):
    name, weight, price = input().split()
    weight, price = int(weight), int(price)
    items.append({'name': name, 'w': weight, 'p': price, 'val': price / weight})

items.sort(key=lambda x: x['val'], reverse=True)

for item in items:
    if capacity <= 0:
        break
    take_w = min(item['w'], capacity)
    take_p = item['val'] * take_w
    print(f"{item['name']} {take_w:.2f} {take_p:.2f}")
    capacity -= take_w
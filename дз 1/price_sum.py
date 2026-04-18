import csv

def calculate_prices(filename):
    totals = {"взрослый": 0.0, "пенсионер": 0.0, "ребёнок": 0.0}
    with open(filename, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            cat = row['категория']
            price = float(row['цена'])
            if cat in totals:
                totals[cat] += price

    print(f"{totals['взрослый']:.2f} {totals['пенсионер']:.2f} {totals['ребёнок']:.2f}")


if __name__ == '__main__':
    calculate_prices('products.csv')
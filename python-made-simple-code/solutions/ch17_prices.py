basket = [("Notebook", 45), ("Pen", 10), ("School bag", 650)]
total = 0

for product, price in basket:
    print(f"{product:<12}{price:>6}")
    total += price

print(f"{'Total':<12}{total:>6}")

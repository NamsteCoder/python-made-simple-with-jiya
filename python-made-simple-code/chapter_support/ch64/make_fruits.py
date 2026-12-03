"""Create fruits.csv: 120 made-up fruits with a weight, a length and a name."""

import csv
import random

random.seed(42)

SHAPES = {
    "apple": {"weight": (150, 20), "length": (7.5, 0.6)},
    "banana": {"weight": (120, 15), "length": (18.0, 1.5)},
    "orange": {"weight": (170, 20), "length": (8.0, 0.6)},
}

rows = []
for fruit, shape in SHAPES.items():
    for _ in range(40):
        weight = round(random.gauss(*shape["weight"]))
        length = round(random.gauss(*shape["length"]), 1)
        rows.append({"weight_g": weight, "length_cm": length, "fruit": fruit})

random.shuffle(rows)

with open("fruits.csv", "w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(file, fieldnames=["weight_g", "length_cm", "fruit"])
    writer.writeheader()
    writer.writerows(rows)

print("Wrote", len(rows), "rows to fruits.csv")

"""Create reproducible fictional orders. One row represents one order."""
import csv
import random
from pathlib import Path

CATEGORIES = {"Electronics": (3000, 90000), "Clothing": (1500, 12000),
              "Home & Living": (1200, 25000), "Sports": (1000, 18000),
              "Books": (500, 4500)}
REGIONS = ["North", "South", "East", "West"]

def generate(path):
    rng = random.Random(42)
    with open(path, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["order_id", "days_ago", "category", "region",
                         "quantity", "unit_price_cents"])
        order_id = 1
        for day in range(90, 0, -1):
            for i in range(10):
                category = list(CATEGORIES)[(i + day) % 5]
                region = REGIONS[(i + day) % 4]
                low, high = CATEGORIES[category]
                writer.writerow([order_id, day, category, region,
                                 rng.randint(1, 4), rng.randint(low, high)])
                order_id += 1

if __name__ == "__main__":
    generate(Path(__file__).with_name("orders.csv"))

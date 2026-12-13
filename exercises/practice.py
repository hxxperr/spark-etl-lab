import argparse
import csv
import re
from datetime import date
from decimal import Decimal
from pathlib import Path


def validate_order(row):
    order_id = row["order_id"].strip(" ")

    if not order_id:
        return None, "missing_order_id"
    if not (bool(re.fullmatch(r"[0-9]{1,10}(\.[0-9]{1,2})?", row["amount"].strip(" ")))):
        return None, "invalid_amount"
    try:
        order_date = date.fromisoformat(row["order_date"].strip(" "))
    except ValueError:
        return None, "invalid_order_date"
    
    row["order_date"] = order_date
    row["amount"] = Decimal(row["amount"].strip(" ")).quantize(Decimal("0.01"))
    return row, None

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=Path("data/orders.csv"))
    parser.add_argument("--output", type=Path, default=Path("out/practice"))
    args = parser.parse_args()

    with open(args.input, encoding="utf-8-sig", newline="") as file:
        orders = list(csv.DictReader(file))

    clean_orders = []
    rejected_orders = []

    for row in orders:
        cleaned, reason = validate_order(row.copy())
        if cleaned:
            clean_orders.append(cleaned)
        else:
            rejected = row.copy()
            rejected["reason"] = reason
            rejected_orders.append(rejected)

    output_dir = args.output
    output_dir.mkdir(parents=True, exist_ok=True)

    with open(output_dir / "orders_clean.csv", "w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=["order_id", "customer_id", "order_date", "amount"],
        )
        writer.writeheader()
        writer.writerows(clean_orders)

    with open(output_dir / "orders_rejected.csv", "w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=["order_id", "customer_id", "order_date", "amount", "reason"],
        )
        writer.writeheader()
        writer.writerows(rejected_orders)

    total = sum(clean_order["amount"] for clean_order in clean_orders)
    print(
        f"input={len(orders)} clean={len(clean_orders)} "
        f"rejected={len(rejected_orders)} total={total:.2f}"
    )

if __name__ == "__main__":
    main()
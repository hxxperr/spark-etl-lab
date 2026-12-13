import argparse
import csv
import re
from datetime import date
from decimal import Decimal
from pathlib import Path

FIELDS = ("order_id", "customer_id", "order_date", "amount")
DATE_FORMAT = r"[0-9]{4}-[0-9]{2}-[0-9]{2}"
AMOUNT_FORMAT = r"[0-9]{1,10}(?:\.[0-9]{1,2})?"


def validate_order(row):
    """Return (cleaned_order, None) or (None, reason)."""
    order_id = row["order_id"].strip(" ")
    customer_id = row["customer_id"].strip(" ")
    date_text = row["order_date"].strip(" ")
    amount_text = row["amount"].strip(" ")

    if not order_id:
        return None, "missing_order_id"

    if not re.fullmatch(DATE_FORMAT, date_text):
        return None, "invalid_order_date"

    try:
        order_date = date.fromisoformat(date_text)
    except ValueError:
        return None, "invalid_order_date"

    if not re.fullmatch(AMOUNT_FORMAT, amount_text):
        return None, "invalid_amount"

    return {
        "order_id": order_id,
        "customer_id": customer_id,
        "order_date": order_date,
        "amount": Decimal(amount_text).quantize(Decimal("0.01")),
    }, None


def write_csv(path, fieldnames, rows):
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def run(input_path, output_dir):
    clean_orders = []
    rejected_orders = []

    with input_path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames != list(FIELDS):
            raise ValueError(f"Expected columns {FIELDS}, got {reader.fieldnames}")

        for row in reader:
            if None in row or any(row[field] is None for field in FIELDS):
                raise ValueError(f"Wrong number of fields on CSV line {reader.line_num}")

            cleaned, reason = validate_order(row)
            if reason is None:
                clean_orders.append(cleaned)
            else:
                rejected_orders.append({**row, "reason": reason})

    output_dir.mkdir(parents=True, exist_ok=True)
    write_csv(output_dir / "orders_clean.csv", FIELDS, clean_orders)
    write_csv(output_dir / "orders_rejected.csv", (*FIELDS, "reason"), rejected_orders)

    total = sum((row["amount"] for row in clean_orders), Decimal("0.00"))
    return len(clean_orders), len(rejected_orders), total


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=Path("data/orders.csv"))
    parser.add_argument("--output", type=Path, default=Path("out/python"))
    args = parser.parse_args()

    clean_count, rejected_count, total = run(args.input, args.output)
    print(f"input={clean_count + rejected_count} clean={clean_count} "
          f"rejected={rejected_count} total={total:.2f}")


if __name__ == "__main__":
    main()

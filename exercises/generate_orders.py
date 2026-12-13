import csv
from pathlib import Path


def main():
    fields = ("order_id", "customer_id", "order_date", "amount")
    valid_fields = {
        "customer_id": "C100",
        "order_date": "2026-12-01",
        "amount": "100.00",
    }
    rows = []

    for order_id in range(1, 91):
        rows.append(dict(valid_fields, order_id=str(order_id)))

    for _ in range(4):
        rows.append(dict(valid_fields, order_id=""))

    for order_id in range(91, 94):
        rows.append(dict(valid_fields, order_id=str(order_id), order_date="2026-02-30"))

    for order_id in range(94, 97):
        rows.append(dict(valid_fields, order_id=str(order_id), amount="abc"))

    output_path = Path(__file__).resolve().parents[1] / "data" / "orders_100.csv"
    with output_path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

    print(f"Wrote {len(rows)} orders to {output_path}")


if __name__ == "__main__":
    main()

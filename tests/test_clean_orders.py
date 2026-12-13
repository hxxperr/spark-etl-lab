import csv
import tempfile
import unittest
from datetime import date
from decimal import Decimal
from pathlib import Path

from etl.clean_orders import run, validate_order

FIXTURE = Path(__file__).resolve().parents[1] / "data" / "orders.csv"
VALID = {
    "order_id": "101",
    "customer_id": "C100",
    "order_date": "2026-12-01",
    "amount": "120.50",
}


class OrderChecks(unittest.TestCase):
    def test_valid_row(self):
        order, reason = validate_order(VALID)
        self.assertIsNone(reason)
        self.assertEqual(order["order_date"], date(2026, 12, 1))
        self.assertEqual(order["amount"], Decimal("120.50"))

    def test_blank_id(self):
        self.assertEqual(validate_order({**VALID, "order_id": " "}),
                         (None, "missing_order_id"))

    def test_impossible_date(self):
        self.assertEqual(validate_order({**VALID, "order_date": "2026-02-30"}),
                         (None, "invalid_order_date"))

    def test_bad_amount(self):
        for value in ("abc", "-10", "1.005", "1e2", "10000000000"):
            with self.subTest(value=value):
                self.assertEqual(validate_order({**VALID, "amount": value}),
                                 (None, "invalid_amount"))

    def test_output_and_second_run(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            expected = (3, 3, Decimal("250.00"))
            self.assertEqual(run(FIXTURE, output), expected)
            files = [output / "orders_clean.csv", output / "orders_rejected.csv"]
            original_bytes = [path.read_bytes() for path in files]

            with files[1].open(encoding="utf-8", newline="") as file:
                self.assertCountEqual(
                    [row["reason"] for row in csv.DictReader(file)],
                    ["missing_order_id", "invalid_order_date", "invalid_amount"],
                )

            self.assertEqual(run(FIXTURE, output), expected)
            self.assertEqual([path.read_bytes() for path in files], original_bytes)


if __name__ == "__main__":
    unittest.main()

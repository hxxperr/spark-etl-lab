import unittest

from exercises.practice import validate_order


class TestValidateOrder(unittest.TestCase):
    def test_missing_order_id(self):
        order = {
            "order_id": "",
            "customer_id": "C100",
            "order_date": "2026-12-01",
            "amount": "abc",
        }
        result = validate_order(order)
        self.assertEqual(result, (None, "missing_order_id"))

    def test_invalid_amount(self):
        order = {
            "order_id": "101",
            "customer_id": "C100",
            "order_date": "2026-12-01",
            "amount": "abc",
        }
        result = validate_order(order)
        self.assertEqual(result, (None, "invalid_amount"))

    def test_invalid_order_date(self):
        order = {
            "order_id": "101",
            "customer_id": "C100",
            "order_date": "2026-02-30",  # Invalid date
            "amount": "120.50",
        }
        result = validate_order(order)
        self.assertEqual(result, (None, "invalid_order_date"))

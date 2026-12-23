import unittest

from src.validator import validate_result

GOOD = {
    "category": "Bug Report",
    "priority": "Urgent",
    "sentiment": "Negative",
    "product": "Payment Page",
    "suggested_reply": "Thanks, we will look into it.",
}


class TestValidator(unittest.TestCase):
    def test_valid_result_passes(self):
        self.assertEqual(validate_result(GOOD)["category"], "Bug Report")

    def test_capitalization_is_fixed(self):
        result = validate_result(dict(GOOD, category="bug report", priority="URGENT"))
        self.assertEqual(result["category"], "Bug Report")
        self.assertEqual(result["priority"], "Urgent")

    def test_invalid_category_is_rejected(self):
        with self.assertRaises(ValueError):
            validate_result(dict(GOOD, category="Complaint"))

    def test_invalid_priority_is_rejected(self):
        with self.assertRaises(ValueError):
            validate_result(dict(GOOD, priority="Critical"))

    def test_invalid_sentiment_is_rejected(self):
        with self.assertRaises(ValueError):
            validate_result(dict(GOOD, sentiment="Angry"))

    def test_missing_field_is_rejected(self):
        incomplete = {k: v for k, v in GOOD.items() if k != "sentiment"}
        with self.assertRaises(ValueError):
            validate_result(incomplete)

    def test_empty_reply_is_rejected(self):
        with self.assertRaises(ValueError):
            validate_result(dict(GOOD, suggested_reply="  "))

    def test_missing_product_becomes_not_specified(self):
        self.assertEqual(validate_result(dict(GOOD, product=None))["product"], "Not Specified")

    def test_non_dictionary_is_rejected(self):
        with self.assertRaises(ValueError):
            validate_result("hello")


if __name__ == "__main__":
    unittest.main()
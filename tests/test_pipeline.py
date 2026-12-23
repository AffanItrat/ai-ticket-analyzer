import json
import unittest
from unittest.mock import patch

from src.pipeline import process_tickets


class FakeResponse:
    def __init__(self, text):
        self.text = text


class FakeModels:
    """Pretends to be the Gemini API so tests need no internet or API key."""

    def generate_content(self, model, contents, config):
        if "QUOTA" in contents:
            raise RuntimeError("429 quota exceeded")
        if "BADJSON" in contents:
            return FakeResponse("this is not json")
        if "BADCATEGORY" in contents:
            return FakeResponse(json.dumps({
                "category": "Complaint", "priority": "High", "sentiment": "Negative",
                "product": "X", "suggested_reply": "ok"}))
        return FakeResponse(json.dumps({
            "category": "Bug Report", "priority": "High", "sentiment": "Negative",
            "product": "Checkout", "suggested_reply": "We will look into it."}))


class FakeClient:
    models = FakeModels()


def make_rows(*messages):
    return [{"ticket_id": str(i + 1), "message": m} for i, m in enumerate(messages)]


@patch("src.pipeline.time.sleep", lambda seconds: None)  # skip real waiting
class TestPipeline(unittest.TestCase):
    def test_valid_message_is_analyzed(self):
        analyzed, skipped, errors = process_tickets(make_rows("The checkout page crashes"), FakeClient())
        self.assertEqual((len(analyzed), len(skipped), len(errors)), (1, 0, 0))
        self.assertEqual(analyzed[0]["category"], "Bug Report")

    def test_invalid_messages_are_skipped_with_reason(self):
        rows = make_rows("hello", "", "Flash sale! 50% off. Use promo code X.")
        analyzed, skipped, errors = process_tickets(rows, FakeClient())
        self.assertEqual((len(analyzed), len(skipped), len(errors)), (0, 3, 0))
        self.assertEqual([s["reason"] for s in skipped],
                         ["Greeting only", "Empty message", "Promotional broadcast"])

    def test_duplicate_is_skipped(self):
        rows = make_rows("The checkout page crashes", "the  CHECKOUT page crashes")
        analyzed, skipped, errors = process_tickets(rows, FakeClient())
        self.assertEqual(len(analyzed), 1)
        self.assertEqual(skipped[0]["reason"], "Duplicate of ticket 1")

    def test_api_failure_goes_to_errors_not_skipped(self):
        analyzed, skipped, errors = process_tickets(make_rows("QUOTA problem with login"), FakeClient())
        self.assertEqual((len(analyzed), len(skipped), len(errors)), (0, 0, 1))
        self.assertIn("RuntimeError", errors[0]["error"])

    def test_bad_json_goes_to_errors(self):
        analyzed, skipped, errors = process_tickets(make_rows("BADJSON login broken"), FakeClient())
        self.assertEqual(len(errors), 1)
        self.assertEqual(len(analyzed), 0)

    def test_invalid_ai_category_goes_to_errors(self):
        analyzed, skipped, errors = process_tickets(make_rows("BADCATEGORY login broken"), FakeClient())
        self.assertEqual(len(errors), 1)
        self.assertIn("Invalid category", errors[0]["error"])

    def test_one_failure_does_not_stop_the_others(self):
        rows = make_rows("QUOTA login broken", "The checkout page crashes")
        analyzed, skipped, errors = process_tickets(rows, FakeClient())
        self.assertEqual((len(analyzed), len(errors)), (1, 1))


if __name__ == "__main__":
    unittest.main()
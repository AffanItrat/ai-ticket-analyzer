import unittest

from src.filters import check_message, normalize


class TestFilters(unittest.TestCase):
    def test_official_case_2_greeting_plus_request_is_valid(self):
        text = "Hi team, it would be awesome if you could add a dark mode to the mobile app."
        is_valid, _ = check_message(text)
        self.assertTrue(is_valid)

    def test_official_case_3_greeting_is_rejected(self):
        is_valid, reason = check_message("Hello, hope you are having a nice day!")
        self.assertFalse(is_valid)
        self.assertEqual(reason, "Greeting only")

    def test_single_word_greetings_are_rejected(self):
        for text in ["hi", "Hello", "HEY"]:
            with self.subTest(text=text):
                self.assertFalse(check_message(text)[0])

    def test_empty_messages_are_rejected(self):
        for text in ["", "   ", None]:
            with self.subTest(text=text):
                is_valid, reason = check_message(text)
                self.assertFalse(is_valid)
                self.assertEqual(reason, "Empty message")

    def test_spam_is_rejected(self):
        text = "CONGRATULATIONS! You have won a free iPhone. Click here to claim your prize!"
        self.assertEqual(check_message(text), (False, "Spam"))

    def test_promo_is_rejected(self):
        text = "Flash sale! 50% off all plans. Use promo code SAVE50."
        self.assertEqual(check_message(text), (False, "Promotional broadcast"))

    def test_real_bug_report_is_valid(self):
        text = "The payment page crashes every time I click 'Checkout' on Chrome. Please fix this ASAP!"
        self.assertTrue(check_message(text)[0])

    def test_normalize_ignores_case_and_spaces(self):
        self.assertEqual(normalize("  Hello   WORLD "), normalize("hello world"))


if __name__ == "__main__":
    unittest.main()
import logging
import os

from dotenv import load_dotenv
from google import genai

from src.filters import check_message
from src.pipeline import analyze_one

CASES = [
    {
        "name": "Test case 1",
        "message": "The payment page crashes every time I click 'Checkout' on Chrome. Please fix this ASAP!",
        "expected": {"category": "Bug Report", "priority": "Urgent", "sentiment": "Negative"},
    },
    {
        "name": "Test case 2",
        "message": "Hi team, it would be awesome if you could add a dark mode to the mobile app.",
        "expected": {"category": "Feature Request", "priority": "Medium", "sentiment": "Positive"},
    },
    {
        "name": "Test case 3",
        "message": "Hello, hope you are having a nice day!",
        "expected": None,  # None means: should be ignored
    },
]

report = []


def say(text=""):
    print(text)
    report.append(text)


def run_case(client, case):
    say("=" * 60)
    say(case["name"])
    say("Input    : " + case["message"])

    is_valid, reason = check_message(case["message"])

    # Expected to be ignored
    if case["expected"] is None:
        say("Expected : Ignored / Non-Qualifying")
        say("Actual   : " + ("Ignored (" + reason + ")" if not is_valid else "Processed by AI"))
        passed = not is_valid
    else:
        expected = case["expected"]
        say("Expected : " + ", ".join(f"{k}={v}" for k, v in expected.items()))
        if not is_valid:
            say("Actual   : Wrongly ignored (" + reason + ")")
            passed = False
        else:
            try:
                actual = analyze_one(client, case["message"])
            except Exception as e:
                say(f"Actual   : PROCESSING ERROR {type(e).__name__}: {e}")
                passed = False
            else:
                say("Actual   : " + ", ".join(f"{k}={actual[k]}" for k in expected))
                say("Product  : " + actual["product"])
                say("Reply    : " + actual["suggested_reply"])
                passed = all(actual[k] == v for k, v in expected.items())

    say("Result   : " + ("PASS" if passed else "FAIL"))
    return passed


def main():
    logging.basicConfig(level=logging.WARNING)
    load_dotenv()
    client = genai.Client()

    results = [run_case(client, case) for case in CASES]

    say("=" * 60)
    say(f"OFFICIAL TESTS PASSED: {sum(results)} of {len(results)}")

    os.makedirs("output", exist_ok=True)
    with open("output/official_test_report.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(report) + "\n")
    print("Report saved to output/official_test_report.txt")


if __name__ == "__main__":
    main()
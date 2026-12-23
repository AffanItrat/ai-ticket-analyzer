import csv
import logging
import os

from dotenv import load_dotenv
from google import genai

from src.pipeline import process_tickets
from src.storage import save_results

INPUT_FILE = "data/tickets.csv"


def main():
    os.makedirs("output", exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
        handlers=[logging.StreamHandler(), logging.FileHandler("output/app.log", encoding="utf-8")],
    )
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("google_genai").setLevel(logging.WARNING)
    load_dotenv()
    client = genai.Client()

    with open(INPUT_FILE, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    analyzed, skipped, errors = process_tickets(rows, client)
    saved_files = save_results(analyzed, skipped, errors)

    print()
    print("=== SUMMARY ===")
    print("Total messages :", len(rows))
    print("Analyzed       :", len(analyzed))
    print("Skipped        :", len(skipped))
    print("Errors         :", len(errors))
    print()
    for item in analyzed:
        print(f"[{item['ticket_id']:>2}] {item['category']:<16} {item['priority']:<7} "
              f"{item['sentiment']:<8} {item['product']}")

    print()
    print("Saved files:")
    for path in saved_files:
        print("  ", path)


if __name__ == "__main__":
    main()
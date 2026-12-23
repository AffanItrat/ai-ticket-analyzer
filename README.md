# AI-Powered Customer Feedback & Support Ticket Analyzer

A proof-of-concept that reads customer messages from a CSV file, filters out invalid ones,
uses an AI model (Google Gemini) to extract structured information, and saves the results to
SQLite and CSV files.

## Features
- **Filtering:** rejects empty messages, greetings, spam, promotional broadcasts and exact
  duplicates, and records the reason. Messages like "Hi team, please add dark mode" are kept.
- **AI extraction:** category (Bug Report / Feature Request / Billing Issue / General Inquiry),
  priority (Low / Medium / High / Urgent), sentiment (Positive / Neutral / Negative),
  main product or feature, and a short suggested reply.
- **Validation:** every AI answer is checked against the allowed values. Invalid answers are never saved.
- **Error handling:** each AI call is retried once. Failures go to a separate `processing_errors`
  table, never mixed up with skipped (invalid) messages.
- **Output:** SQLite database plus CSV exports, and a log file.

## Tech stack
Python, `google-genai` (Gemini `gemini-3.5-flash-lite`), `python-dotenv`, SQLite, `unittest`.

## Setup
```bash
python -m venv venv
venv\Scripts\activate          # Windows (Mac/Linux: source venv/bin/activate)
pip install -r requirements.txt
```
Create a free API key at https://aistudio.google.com/apikey, copy `.env.example` to `.env`,
and put your key in it.

## Run
```bash
python main.py                      # process data/tickets.csv -> output/
python show_db.py                   # view the database contents
python -m unittest discover -s tests -v   # run unit tests (no API key needed)
python run_official_tests.py        # run the 3 official scenarios on the real AI
```

## Example
**Input:** `The payment page crashes every time I click 'Checkout' on Chrome. Please fix this ASAP!`

| category | priority | sentiment | product |
|---|---|---|---|
| Bug Report | Urgent | Negative | Payment Page |

Suggested reply: *We apologize for the inconvenience you are experiencing on the payment page,
and our team will look into this issue right away.*

**Input:** `Hello, hope you are having a nice day!` -> skipped (Greeting only)

Sample data: 17 messages -> 10 analyzed, 7 skipped, 0 errors (see `output/`).

## Architecture
```
data/tickets.csv -> filters.py -> pipeline.py -> ai_extractor.py (Gemini)
                                        |               |
                                        |         validator.py
                                        v               v
                                  storage.py -> output/ (SQLite + CSV)
```
| File | Role |
|---|---|
| `src/filters.py` | Rule-based filtering and duplicate normalisation |
| `src/ai_extractor.py` | Prompt and Gemini call, returns JSON |
| `src/validator.py` | Schema validation of AI output |
| `src/pipeline.py` | Orchestration, retries, 3 outcomes: analyzed / skipped / errors |
| `src/storage.py` | SQLite and CSV export |

## Limitations
Keyword-based filtering can misjudge unusual messages; duplicate detection is exact-match only;
AI answers can vary slightly between runs; the free API tier has rate limits; English only.
For production: near-duplicate detection, a review queue for errors, batching, monitoring.
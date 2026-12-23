import logging
import time

from src.ai_extractor import extract_features
from src.filters import check_message, normalize
from src.validator import validate_result

logger = logging.getLogger(__name__)

MAX_ATTEMPTS = 2          # try each AI call up to 2 times
PAUSE_BETWEEN_CALLS = 1   # seconds, to stay under free-tier rate limits


def analyze_one(client, message):
    """Call the AI and validate its answer. Retry once if anything goes wrong."""
    last_error = None
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            raw = extract_features(client, message)
            return validate_result(raw)
        except Exception as e:
            last_error = e
            logger.warning("Attempt %d failed: %s: %s", attempt, type(e).__name__, e)
            if attempt < MAX_ATTEMPTS:
                time.sleep(3)
    raise last_error


def process_tickets(rows, client):
    """Run every row through filter -> AI -> validation.

    Returns three lists:
      analyzed - messages the AI analyzed successfully
      skipped  - invalid messages (spam, greeting, empty, duplicate ...)
      errors   - valid messages where processing FAILED (not the customer's fault)
    """
    analyzed, skipped, errors = [], [], []
    seen = {}  # text -> ticket_id, for duplicate detection

    for row in rows:
        ticket_id = row["ticket_id"]
        message = row["message"]

        is_valid, reason = check_message(message)
        if is_valid:
            key = normalize(message)
            if key in seen:
                is_valid = False
                reason = "Duplicate of ticket " + seen[key]
            else:
                seen[key] = ticket_id

        if not is_valid:
            skipped.append({"ticket_id": ticket_id, "message": message, "reason": reason})
            logger.info("Ticket %s SKIPPED: %s", ticket_id, reason)
            continue

        try:
            result = analyze_one(client, message)
        except Exception as e:
            errors.append({
                "ticket_id": ticket_id,
                "message": message,
                "error": f"{type(e).__name__}: {e}",
            })
            logger.error("Ticket %s FAILED: %s: %s", ticket_id, type(e).__name__, e)
            continue

        analyzed.append({"ticket_id": ticket_id, "message": message, **result})
        logger.info("Ticket %s analyzed: %s / %s / %s", ticket_id,
                    result["category"], result["priority"], result["sentiment"])
        time.sleep(PAUSE_BETWEEN_CALLS)

    return analyzed, skipped, errors
import re

# Words that appear in greetings and small talk. If a message contains
# ONLY these words, there is nothing for us to analyze.
GREETING_WORDS = {
    "hi", "hello", "hey", "hiya", "greetings", "good", "morning", "afternoon",
    "evening", "team", "there", "all", "everyone", "hope", "you", "are", "is",
    "having", "a", "nice", "great", "day", "how", "doing", "thanks", "thank",
    "bye",
}

# Phrases that strongly suggest spam or promotional broadcasts.
SPAM_PHRASES = [
    "congratulations", "you have won", "claim your prize", "free iphone",
    "earn $", "work from home", "working from home", "act now", "lottery",
]
PROMO_PHRASES = [
    "% off", "promo code", "flash sale", "unsubscribe", "limited time offer",
    "buy now",
]


def check_message(text):
    """Decide if a message should be analyzed.

    Returns a pair: (is_valid, reason)
    Example: (False, "Empty message") or (True, "")
    """
    # Rule 1: empty messages
    if text is None or text.strip() == "":
        return False, "Empty message"

    lowered = text.lower()

    # Rule 2: spam
    for phrase in SPAM_PHRASES:
        if phrase in lowered:
            return False, "Spam"

    # Rule 3: promotional broadcasts
    for phrase in PROMO_PHRASES:
        if phrase in lowered:
            return False, "Promotional broadcast"

    # Rule 4: greetings only (no real content left after removing greeting words)
    words = re.findall(r"[a-z']+", lowered)
    real_words = [w for w in words if w not in GREETING_WORDS]
    if len(real_words) == 0:
        return False, "Greeting only"

    return True, ""
def normalize(text):
    """Make two messages comparable: lowercase, no extra spaces.

    "Hello   WORLD " and "hello world" become the same text.
    """
    return " ".join(text.lower().split())
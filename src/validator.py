ALLOWED_CATEGORIES = ["Bug Report", "Feature Request", "Billing Issue", "General Inquiry"]
ALLOWED_PRIORITIES = ["Low", "Medium", "High", "Urgent"]
ALLOWED_SENTIMENTS = ["Positive", "Neutral", "Negative"]

REQUIRED_KEYS = ["category", "priority", "sentiment", "product", "suggested_reply"]


def _match_allowed(value, allowed, field_name):
    """Return the official spelling of `value`, or raise an error if not allowed."""
    if isinstance(value, str):
        for option in allowed:
            if value.strip().lower() == option.lower():
                return option
    raise ValueError(f"Invalid {field_name}: {value!r} (allowed: {allowed})")


def validate_result(result):
    """Check the AI's answer. Return a clean dictionary, or raise ValueError."""
    if not isinstance(result, dict):
        raise ValueError("AI answer is not a JSON object")

    missing = [key for key in REQUIRED_KEYS if key not in result]
    if missing:
        raise ValueError(f"Missing fields: {missing}")

    reply = result["suggested_reply"]
    if not isinstance(reply, str) or reply.strip() == "":
        raise ValueError("suggested_reply is empty")

    product = result["product"]
    if not isinstance(product, str) or product.strip() == "":
        product = "Not Specified"
    product = product.strip()
    if product.lower() == "not specified":
        product = "Not Specified"
    elif product == product.lower():
        product = product[0].upper() + product[1:]  # "mobile app" -> "Mobile app"

    return {
        "category": _match_allowed(result["category"], ALLOWED_CATEGORIES, "category"),
        "priority": _match_allowed(result["priority"], ALLOWED_PRIORITIES, "priority"),
        "sentiment": _match_allowed(result["sentiment"], ALLOWED_SENTIMENTS, "sentiment"),
        "product": product,
        "suggested_reply": reply.strip(),
    }
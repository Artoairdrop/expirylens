"""ExpiryLens core logic: parse VisionPsy2 label answers, never guess a date.

The vision model returns free text; we ask it for JSON and then validate
strictly. Anything unparseable or low-confidence is marked UNCERTAIN and
routed to a human instead of being silently trusted.
"""
import json
import re
from datetime import date, timedelta

PROMPT = (
    "Read this packaged product label photo. Reply with ONLY a JSON object: "
    '{"product": string or null, "expiry_date": "YYYY-MM-DD" or null, '
    '"allergens": [strings], "confidence": "high"|"medium"|"low", '
    '"unreadable_parts": [strings]}. '
    "If the expiry date is blurry or partly hidden, set expiry_date to null "
    "and list it in unreadable_parts. Never guess a date."
)

DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def parse_model_answer(text):
    """Extract and validate the JSON object from a model answer."""
    if not text:
        return {"ok": False, "reason": "empty answer"}
    m = re.search(r"\{.*\}", text, re.S)
    if not m:
        return {"ok": False, "reason": "no JSON object in answer"}
    try:
        data = json.loads(m.group(0))
    except json.JSONDecodeError as e:
        return {"ok": False, "reason": f"invalid JSON: {e.msg}"}
    expiry = data.get("expiry_date")
    if isinstance(expiry, str) and expiry.strip().lower() in ("null", "none", ""):
        expiry = None  # model wrote the word null instead of JSON null
    if expiry is not None and not DATE_RE.match(str(expiry)):
        return {"ok": False, "reason": f"expiry_date not YYYY-MM-DD: {expiry!r}"}
    if expiry is not None:
        try:
            y, mo, d = map(int, expiry.split("-"))
            date(y, mo, d)
        except ValueError:
            return {"ok": False, "reason": f"expiry_date not a real date: {expiry!r}"}
    return {
        "ok": True,
        "product": data.get("product"),
        "expiry_date": expiry,
        "allergens": [str(a) for a in (data.get("allergens") or [])],
        "confidence": data.get("confidence") or "low",
        "unreadable_parts": [str(u) for u in (data.get("unreadable_parts") or [])],
    }


def verdict(parsed, today=None, warn_days=30):
    """Turn a parsed label into an action. Uncertain reads go to a human."""
    today = today or date.today()
    if not parsed.get("ok"):
        return {"status": "UNCERTAIN", "action": "ask human to retake photo",
                "detail": parsed.get("reason")}
    if parsed["expiry_date"] is None or parsed["confidence"] == "low" \
            or parsed["unreadable_parts"]:
        return {"status": "UNCERTAIN",
                "action": "human must confirm the expiry date",
                "detail": "model could not read it confidently"}
    y, mo, d = map(int, parsed["expiry_date"].split("-"))
    expiry = date(y, mo, d)
    if expiry < today:
        return {"status": "EXPIRED", "action": "do not use; discard or return",
                "days": (today - expiry).days}
    if expiry <= today + timedelta(days=warn_days):
        return {"status": "EXPIRING_SOON", "action": "use first",
                "days_left": (expiry - today).days}
    return {"status": "OK", "action": "store normally",
            "days_left": (expiry - today).days}

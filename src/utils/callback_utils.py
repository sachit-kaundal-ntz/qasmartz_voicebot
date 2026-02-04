import re
from datetime import datetime, timedelta
import pytz

def parse_call_time(text: str, timezone="Asia/Kolkata"):
    text = text.lower()
    now = datetime.now(pytz.timezone(timezone))

    minutes = re.search(r'(\d+)\s*minute', text)
    hours = re.search(r'(\d+)\s*hour', text)

    if minutes:
        return now + timedelta(minutes=int(minutes.group(1)))

    if hours:
        return now + timedelta(hours=int(hours.group(1)))

    if "now" in text or "right now" in text:
        return now + timedelta(seconds=10)

    raise ValueError("Unable to parse call time")


def is_schedule_intent(text: str) -> bool:
    keywords = [
        "call me after",
        "call me in",
        "later",
        "after"
    ]
    return any(k in text.lower() for k in keywords)

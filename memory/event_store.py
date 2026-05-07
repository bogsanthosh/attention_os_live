from collections import deque
from datetime import datetime

events = deque(maxlen=20)


def add_event(screen_text: str, window_title: str):
    events.append({
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "window_title": window_title,
        "screen_text": screen_text,
    })


def get_recent_events():
    return list(events)


def build_context_summary():
    return "\n\n".join([
        f"Time: {e['timestamp']}\nWindow: {e['window_title']}\nText:\n{e['screen_text'][:1000]}"
        for e in events
    ])
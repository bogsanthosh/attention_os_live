import threading
import time
import streamlit as st

from vision.screen_capture import capture_screen
from vision.ocr_reader import extract_text_from_image
from vision.window_tracker import get_active_window_title
from pathlib import Path

from memory.event_store import add_event, get_recent_events
from memory.sqlite_store import (
    save_event,
    get_events,
    clear_events,
)

from graph.workflow import build_graph


st.set_page_config(page_title="AttentionOS Live", layout="wide")

st.title("👁️ AttentionOS Live")

st.caption(
    "AI that observes real screen behavior and infers operational intent"
)

# -----------------------------------
# Session State
# -----------------------------------

if "capture_running" not in st.session_state:
    st.session_state.capture_running = False

if "history" not in st.session_state:
    st.session_state.history = []

if "current_frame" not in st.session_state:
    st.session_state.current_frame = 0

if "worker_started" not in st.session_state:
    st.session_state.worker_started = False


# -----------------------------------
# Sidebar
# -----------------------------------

st.sidebar.header("Controls")

persistent_history = st.sidebar.toggle(
    "Persistent Replay History",
    value=True
)

scan_interval = st.sidebar.slider(
    "Scan interval seconds",
    3,
    20,
    5
)

# -----------------------------------
# Clear History
# -----------------------------------

if st.sidebar.button("🗑 Clear Replay History"):

    clear_events()

    st.session_state.history = []
    st.session_state.current_frame = 0

    st.rerun()


# -----------------------------------
# Load Existing DB History
# -----------------------------------

if persistent_history and not st.session_state.history:

    db_events = get_events(limit=100)

    for event in db_events:

        st.session_state.history.append({
            "image_path": event["image_path"],
            "window_title": event["window_title"],
            "screen_text": event["screen_text"],
            "intent": event["intent"],
            "confidence": event["confidence"],
            "suggestion": event["suggestion"],
            "trace": [],
        })

    if st.session_state.history:
        st.session_state.current_frame = (
            len(st.session_state.history) - 1
        )


# -----------------------------------
# Background Worker
# -----------------------------------


# -----------------------------------
# Start / Stop
# -----------------------------------

BASE_DIR = Path(__file__).parent
CONTROL_FILE = BASE_DIR / "capture_control.txt"

if st.sidebar.button("▶ Start Monitoring"):
    Path(CONTROL_FILE).write_text("running")
    st.success("Monitoring started. Switch to another window.")

if st.sidebar.button("⏹ Stop Monitoring"):
    Path(CONTROL_FILE).write_text("stopped")
    st.warning("Monitoring stopped.")

if st.sidebar.button("🔄 Refresh Replay"):
    st.session_state.history = []

    db_events = get_events(limit=50)

    for event in db_events:
        st.session_state.history.append({
            "image_path": event["image_path"],
            "window_title": event["window_title"],
            "screen_text": event["screen_text"],
            "intent": event["intent"],
            "confidence": event["confidence"],
            "suggestion": event["suggestion"],
            "trace": [],
        })

    if st.session_state.history:
        st.session_state.current_frame = len(st.session_state.history) - 1

    st.rerun()    



# -------------------------------
# Replay Controls
# -------------------------------

st.subheader("Replay Controls")

col_prev, col_next, col_status = st.columns([1, 1, 3])

total_frames = len(st.session_state.history)

with col_prev:
    previous_disabled = total_frames == 0 or st.session_state.current_frame <= 0

    if st.button("⏮ Previous", disabled=previous_disabled):
        st.session_state.current_frame -= 1
        st.rerun()

with col_next:
    next_disabled = (
        total_frames == 0
        or st.session_state.current_frame >= total_frames - 1
    )

    if st.button("⏭ Next", disabled=next_disabled):
        st.session_state.current_frame += 1
        st.rerun()

with col_status:
    if total_frames > 0:
        current = min(st.session_state.current_frame + 1, total_frames)
        st.write(f"Frame {current} of {total_frames}")
    else:
        st.info("No frames captured yet")


# -----------------------------------
# Display Current Frame
# -----------------------------------

if st.session_state.history:

    frame = st.session_state.history[
        st.session_state.current_frame
    ]

    st.subheader(
        f"Replay Frame #{st.session_state.current_frame + 1}"
    )

    m1, m2, m3 = st.columns(3)

    m1.metric(
        "Detected Intent",
        str(frame["intent"])[:30]
    )

    m2.metric(
        "Confidence",
        frame["confidence"]
    )

    m3.metric(
        "Active Window",
        str(frame["window_title"])[:30]
    )

    col_left, col_right = st.columns(2)

    with col_left:

        st.subheader("Captured Screen")

        st.image(frame["image_path"])

        st.subheader("OCR Text")

        st.text_area(
            "Detected Text",
            frame["screen_text"],
            height=250
        )

    with col_right:

        st.subheader("AI Suggestion")

        st.write(frame["suggestion"])

        st.subheader("Agent Trace")

        for step in frame["trace"]:

            st.json(step)

else:

    st.info(
        "Start monitoring and switch to another window."
    )
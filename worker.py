import time
from pathlib import Path

import google.generativeai as genai
from dotenv import load_dotenv
import os
from vision.screen_capture import capture_screen
from vision.ocr_reader import extract_text_from_image
from vision.window_tracker import get_active_window_title
from memory.sqlite_store import save_event


BASE_DIR = Path(__file__).parent
load_dotenv(BASE_DIR / ".env")
api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")

print("ENV FILE:", BASE_DIR / ".env")
print("API KEY LOADED:", "YES" if api_key else "NO")

if not api_key:
    raise RuntimeError("Gemini API key not loaded. Check .env file location and variable name.")

CONTROL_FILE = BASE_DIR / "capture_control.txt"

load_dotenv()

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

model = genai.GenerativeModel("gemini-2.0-flash")


def is_running():
    return (
        CONTROL_FILE.exists()
        and CONTROL_FILE.read_text().strip().lower() == "running"
    )

def analyze_screen(screen_text: str, window_title: str):
    clean_text = screen_text[:1500]

    error_hint = "no"

    error_words = [
        "do not match",
        "not match",
        "failed",
        "error",
        "invalid",
        "timeout",
        "unauthorized",
        "exception",
        "traceback",
        "rejected",
        "denied",
        "cannot",
        "unable",
    ]

    if any(word in clean_text.lower() for word in error_words):
        error_hint = "yes"

    prompt = f"""
You are an AI screen analysis agent.

Analyze the OCR text from the user's real screen.

Window title:
{window_title}

OCR text:
{clean_text}

Important:
Error signal detected: {error_hint}

If Error signal detected is yes, do NOT classify this as normal browser activity.
You must identify the visible failure and provide a practical fix.

Return exactly this format:

Intent: <short intent label>
Confidence: <0.00 to 1.00>
Issue: <visible problem/error, or "none">
Suggestion: <practical next action>

Examples:
- If OCR says "Password do not match any user", classify as login_failure.
- If OCR says "failed", classify as automation_or_execution_failure.
- If OCR says "timeout", classify as timeout_or_api_failure.
- If OCR says "traceback", classify as python_debugging.
"""

    try:
        response = model.generate_content(prompt)
        output = response.text.strip()

        intent = "unclassified_activity"
        confidence = 0.50
        issue = "unknown"
        suggestion = output

        for line in output.splitlines():
            line = line.strip()

            if line.lower().startswith("intent:"):
                intent = line.split(":", 1)[1].strip()

            elif line.lower().startswith("confidence:"):
                raw = line.split(":", 1)[1].strip()
                try:
                    confidence = float(raw.replace("%", "")) / 100 if "%" in raw else float(raw)
                except:
                    confidence = 0.50

            elif line.lower().startswith("issue:"):
                issue = line.split(":", 1)[1].strip()

            elif line.lower().startswith("suggestion:"):
                suggestion = line.split(":", 1)[1].strip()

        return intent, confidence, f"Issue: {issue}\n\nSuggestion: {suggestion}"

    except Exception as e:
        print("LLM ERROR:", repr(e))
        return (
            "llm_analysis_failed",
            0.0,
            f"LLM analysis failed. Error: {repr(e)}",
        )

def analyze_once():
    image_path = capture_screen()
    screen_text = extract_text_from_image(image_path)
    window_title = get_active_window_title()

    print("Captured:", window_title)
    print("OCR length:", len(screen_text))

    intent, confidence, suggestion = analyze_screen(
        screen_text=screen_text,
        window_title=window_title,
    )

    print("Intent:", intent)
    print("Confidence:", confidence)

    save_event(
        window_title=window_title,
        screen_text=screen_text,
        image_path=image_path,
        intent=intent,
        confidence=confidence,
        suggestion=suggestion,
    )

    print("Saved to SQLite.")


print("AttentionOS worker started...")
print("Watching:", CONTROL_FILE)

while True:
    if is_running():
        analyze_once()
        time.sleep(3)
    else:
        time.sleep(1)
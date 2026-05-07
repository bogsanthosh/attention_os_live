import time
from datetime import datetime
from pathlib import Path

import pyautogui
import pygetwindow as gw


def get_browser_windows():
    windows = []

    for window in gw.getAllWindows():
        title = window.title or ""
        title_lower = title.lower()

        if not title.strip():
            continue

        if any(browser in title_lower for browser in ["chrome", "chromium", "edge"]):
            windows.append(window)

    return windows


def capture_all_browser_windows(output_dir: str = "screenshots"):
    Path(output_dir).mkdir(exist_ok=True)

    captured = []

    for index, window in enumerate(get_browser_windows(), start=1):
        try:
            if window.isMinimized:
                window.restore()

            window.activate()
            time.sleep(2.5)

            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            file_path = f"{output_dir}/browser_{index}_{timestamp}.png"

            screenshot = pyautogui.screenshot()
            screenshot.save(file_path)

            captured.append({
                "window_title": window.title,
                "image_path": file_path,
            })

        except Exception as e:
            print("Could not capture:", window.title, e)

    return captured
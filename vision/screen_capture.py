import pyautogui
from pathlib import Path
from datetime import datetime
from PIL import Image


def capture_screen(output_dir: str = "screenshots") -> str:
    Path(output_dir).mkdir(exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    file_path = f"{output_dir}/screen_{timestamp}.png"

    screenshot = pyautogui.screenshot()

    width, height = screenshot.size

    # Crop center area and ignore browser tabs/taskbar
    left = int(width * 0.08)
    top = int(height * 0.15)
    right = int(width * 0.92)
    bottom = int(height * 0.88)

    cropped = screenshot.crop((left, top, right, bottom))
    cropped.save(file_path)

    return file_path
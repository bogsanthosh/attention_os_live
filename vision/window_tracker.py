import pygetwindow as gw


def get_active_window_title() -> str:
    try:
        window = gw.getActiveWindow()
        if window:
            return window.title
        return "Unknown"
    except Exception:
        return "Unknown"
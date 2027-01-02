"""PrepPulse desktop application entry point.

Feature implementations are split into focused mixins/modules. Keep interview_app.py
independent; it is intentionally not imported or modified by this entry point.
"""

import argparse
import tkinter as tk

from app_components import *
from app_core import CoreMixin
from ui_pages import PagesMixin
from chat_feature import ChatMixin
from auto_typer import AutoTyperMixin
from screenshot_feature import ScreenshotMixin
from settings_page import SettingsMixin


class PrepPulseApp(
    CoreMixin,
    PagesMixin,
    ChatMixin,
    AutoTyperMixin,
    ScreenshotMixin,
    SettingsMixin,
):
    """Desktop app assembled from independently editable feature modules."""
    pass


def main() -> None:
    parser = argparse.ArgumentParser(description="PrepPulse Desktop Study Companion")
    parser.add_argument("--mode", choices=["study", "interview"], default=None, help="Initial workspace mode")
    args = parser.parse_args()

def initialize_window():

    try:
        hide_taskbar_button(root)
        check_and_run_card()

        audit("APPLICATION STARTED")

    except Exception as error:

        audit(f"INITIALIZATION ERROR: {error}")

        status_text.set("Initialization failed")


if __name__ == "__main__":
    root = tk.Tk()
    root.attributes("-topmost", True)
    PrepPulseApp(root)
    root.after(500, lambda: enable_screen_protection(root))
    root.mainloop()

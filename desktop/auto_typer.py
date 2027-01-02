from app_components import *

import ctypes
import random

import pyautogui
import pyperclip


class AutoTyperMixin:
    """
    Safe, user-triggered clipboard Auto-Typer.

    Text is pasted in chunks. The WPM setting controls the pause between
    chunks; it does not emulate physical key-by-key typing.
    """

    def _autotyper_cfg_int(self, key: str, default: int,
                           minimum: int, maximum: int) -> int:
        try:
            value = int(self.cfg.get(key, default))
        except (TypeError, ValueError):
            value = default
        return max(minimum, min(maximum, value))

    def _autotyper_cfg_float(self, key: str, default: float,
                             minimum: float, maximum: float) -> float:
        try:
            value = float(self.cfg.get(key, default))
        except (TypeError, ValueError):
            value = default
        return max(minimum, min(maximum, value))

    def update_autotyper_status(self, status: str) -> None:
        if not hasattr(self, "status_dot"):
            return

        styles = {
            "running": ("● Auto-Typing", "#34d399"),
            "paused": ("● Auto-Typer Paused", "#fbbf24"),
            "stopped": ("● Ready", self.theme()["ok"]),
            "completed": ("● Completed", "#34d399"),
        }
        label, color = styles.get(status, ("● Ready", self.theme()["ok"]))

        try:
            self.status_dot.config(text=label, fg=color)
        except Exception:
            pass

    def _autotyper_cancel_callback(self) -> None:
        after_id = getattr(self, "_autotyper_after_id", None)
        if after_id is not None:
            try:
                self.root.after_cancel(after_id)
            except Exception:
                pass
        self._autotyper_after_id = None

    def start_auto_typer(self) -> None:
        # A second click stops the current run.
        if getattr(self, "_auto_typing", False):
            self.stop_auto_typer()
            return

        text_to_type = str(getattr(self, "last_reply", "") or "").strip()
        if not text_to_type:
            self.toast("No AI response available!", "#fbbf24")
            return

        mode = str(self.cfg.get("autotyper_mode", "Human"))
        if mode.lower() == "shadow":
            self.toast(
                f"Preview ready: {len(text_to_type)} characters",
                "#34d399"
            )
            return

        self._auto_typing = True
        self._auto_paused = False
        self._autotyper_position = 0
        self._autotyper_text = text_to_type
        self._autotyper_target_hwnd = None
        self._autotyper_after_id = None

        self.update_autotyper_status("running")
        self.toast(
            "Select your destination text field. Countdown started.",
            "#fbbf24"
        )

        countdown = self._autotyper_cfg_int(
            "autotyper_countdown", 3, 1, 10
        )

        def tick(seconds: int) -> None:
            if not getattr(self, "_auto_typing", False):
                return
            if getattr(self, "_auto_paused", False):
                return

            if seconds > 0:
                self.toast(
                    f"Starting in {seconds} seconds...",
                    "#fbbf24"
                )
                self._autotyper_after_id = self.root.after(
                    1000, lambda: tick(seconds - 1)
                )
            else:
                self._autotyper_after_id = None
                self.run_auto_typer()

        tick(countdown)

    def _autotyper_escape_handler(self, event=None):
        if getattr(self, "_auto_typing", False):
            self.stop_auto_typer()
            return "break"
        return None

    def stop_auto_typer(self) -> None:
        was_active = getattr(self, "_auto_typing", False)
        self._auto_typing = False
        self._auto_paused = False
        self._autotyper_cancel_callback()
        self.update_autotyper_status("stopped")

        if was_active:
            self.toast("Auto-Typer stopped.", "#f87171")

    def pause_auto_typer(self) -> None:
        if not getattr(self, "_auto_typing", False):
            return

        self._auto_paused = not getattr(self, "_auto_paused", False)

        if self._auto_paused:
            self._autotyper_cancel_callback()
            self.update_autotyper_status("paused")
            self.toast("Auto-Typer paused.", "#fbbf24")
        else:
            self.update_autotyper_status("running")
            self.toast("Auto-Typer resumed.", "#34d399")
            self.run_auto_typer()

    def _autotyper_next_delay_ms(
        self,
        chunk_length: int,
        completed: int,
        total: int
    ) -> int:
        """
        Estimate a pause for the chunk just pasted.

        WPM uses the common five-characters-per-word convention. A small
        configurable minimum pause and bounded variation are then applied.
        """
        wpm = self._autotyper_cfg_int(
            "autotyper_wpm", 65, 20, 200
        )
        minimum_delay = self._autotyper_cfg_float(
            "autotyper_delay", 0.05, 0.01, 1.0
        )
        variation_ms = self._autotyper_cfg_int(
            "autotyper_delay_variation", 85, 0, 250
        )
        slowdown_pct = self._autotyper_cfg_int(
            "autotyper_slowdown", 10, 0, 50
        )

        # One standard word is treated as five characters.
        seconds = (max(1, chunk_length) * 60.0) / (wpm * 5.0)

        progress = min(1.0, max(0.0, completed / max(1, total)))
        seconds *= 1.0 + (slowdown_pct / 100.0) * progress
        seconds = max(minimum_delay, seconds)

        if variation_ms:
            seconds += random.uniform(
                -variation_ms / 1000.0,
                variation_ms / 1000.0
            )

        return max(50, int(max(minimum_delay, seconds) * 1000))

    def _autotyper_get_foreground_root(self):
        if not hasattr(ctypes, "windll"):
            raise RuntimeError("Auto-Typer is supported on Windows only.")

        user32 = ctypes.windll.user32
        foreground_hwnd = user32.GetForegroundWindow()
        if not foreground_hwnd:
            return None, None

        # Compare top-level windows, not individual child controls.
        foreground_root = user32.GetAncestor(foreground_hwnd, 2)
        own_root = user32.GetAncestor(self.root.winfo_id(), 2)
        return foreground_root, own_root

    def run_auto_typer(self) -> None:
        if not getattr(self, "_auto_typing", False):
            return
        if getattr(self, "_auto_paused", False):
            return

        self._autotyper_after_id = None

        try:
            foreground_root, own_root = self._autotyper_get_foreground_root()

            if not foreground_root:
                self.stop_auto_typer()
                return

            if foreground_root == own_root:
                self.stop_auto_typer()
                self.toast(
                    "Select another application before typing.",
                    "#f87171"
                )
                return

            if self._autotyper_target_hwnd is None:
                self._autotyper_target_hwnd = foreground_root
            elif foreground_root != self._autotyper_target_hwnd:
                self.stop_auto_typer()
                self.toast(
                    "Destination changed. Auto-Typer stopped.",
                    "#f87171"
                )
                return

            text_to_type = self._autotyper_text
            position = self._autotyper_position
            total = len(text_to_type)

            if position >= total:
                self._auto_typing = False
                self._auto_paused = False
                self.update_autotyper_status("completed")
                self.toast("Auto-Typer completed!", "#34d399")
                return

            chunk_size = self._autotyper_cfg_int(
                "autotyper_chunk_size", 100, 10, 500
            )
            chunk = text_to_type[position:position + chunk_size]

            # Keep the original clipboard-paste behavior for Unicode support.
            pyperclip.copy(chunk)
            pyautogui.hotkey("ctrl", "v")

            self._autotyper_position += len(chunk)
            completed = self._autotyper_position
            percentage = int((completed / max(1, total)) * 100)

            self.toast(
                f"Typing progress: {percentage}% ({completed}/{total})",
                "#34d399"
            )

            # Complete immediately after the final chunk; don't wait for a
            # needless final pacing interval.
            if completed >= total:
                self._auto_typing = False
                self._auto_paused = False
                self._autotyper_after_id = None
                self.update_autotyper_status("completed")
                self.toast("Auto-Typer completed!", "#34d399")
                return

            delay_ms = self._autotyper_next_delay_ms(
                len(chunk), completed, total
            )
            self._autotyper_after_id = self.root.after(
                delay_ms, self.run_auto_typer
            )

        except Exception as ex:
            self._auto_typing = False
            self._auto_paused = False
            self._autotyper_after_id = None
            self.update_autotyper_status("stopped")
            self.toast(f"Auto-Typer error: {ex}", "#f87171")

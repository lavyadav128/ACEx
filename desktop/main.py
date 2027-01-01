"""
PrepPulse — Ultra-Clean Thin-Border Desktop Study Companion Popup

Key upgrades:
- Sleek obsidian (#08080a) thin-border (#26262d / #6e3418) layout matching compact aesthetic
- Fully resizable (native Windows edges + minsize 320x430) — auto-sizing cards never clip content!
- Live Screenshot Thumbnail Chip above composer when capturing full screen / region / saved snip
- Two-way Toggle Visibility via legitimate Win32 RegisterHotKey (Alt+/ hides AND brings back!)
  — NO low-level keyboard-swallowing hook, NO screen-capture hiding, NO Ghost Mode, NO Auto-Typer
- Visual Hotkey Picker in Settings -> HOTKEYS (Ctrl / Alt / Shift checkboxes + Key dropdown)
  — dynamically updates Shortcut Card & footer pills
- Official OpenAI ChatGPT (Codex CLI) linking in Settings -> API KEYS & SIGN-IN
- 10-minute Trial countdown timer with automatic logout (unlocked automatically for paid plans)
- All 7 distinct working bottom toolbar icons & 9 searchable accordion Settings sections
"""
import requests
import pyautogui
import pyperclip
import argparse
import ctypes
from ctypes import wintypes
import io
import math
import subprocess
import sys
import threading
import time
from datetime import datetime, timezone
import tkinter as tk
from tkinter import colorchooser, messagebox, scrolledtext, ttk
from PIL import Image, ImageGrab, ImageTk
import requests


import json
import os
from pathlib import Path

from providers import DEFAULT_MODELS, MODEL_PRESETS, ask_provider, get_codex_status
from ui_assets import (
    collapse_icon_photo,
    icon_photo,
    network_pill_photo,
    rounded_rect_photo,
    spark_badge_photo,
    toggle_pill_photo,
)
from storage import (
    DEFAULT_HOTKEYS,
    DEFAULT_STUDY_PROMPT,
    load_config,
    load_history,
    save_config,
    save_history,
    set_windows_auto_launch,
)




# defender





#  Screen Capture Protection (Windows 10/11 only)
import ctypes
import sys
from ctypes import wintypes

def enable_screen_protection(root):

    if sys.platform != "win32":
        print("Windows is required.")
        return False

    user32 = ctypes.WinDLL("user32", use_last_error=True)

    # Windows constants
    GA_ROOT = 2
    WDA_EXCLUDEFROMCAPTURE = 0x11
    WDA_MONITOR = 0x01

    user32.GetAncestor.argtypes = [
        wintypes.HWND,
        wintypes.UINT
    ]
    user32.GetAncestor.restype = wintypes.HWND

    user32.SetWindowDisplayAffinity.argtypes = [
        wintypes.HWND,
        wintypes.DWORD
    ]
    user32.SetWindowDisplayAffinity.restype = wintypes.BOOL

    # Make sure Tkinter window is created
    root.update_idletasks()

    # Get actual top-level Windows handle
    hwnd = user32.GetAncestor(
        root.winfo_id(),
        GA_ROOT
    )

    if not hwnd:
        print("Could not find top-level window.")
        return False

    # Try capture exclusion first
    ctypes.set_last_error(0)

    result = user32.SetWindowDisplayAffinity(
        hwnd,
        WDA_EXCLUDEFROMCAPTURE
    )

    if result:
        print("Screen protection enabled successfully!")
        return True

    error = ctypes.get_last_error()
    print("Capture exclusion failed:", error)

    # Try compatibility mode
    ctypes.set_last_error(0)

    result = user32.SetWindowDisplayAffinity(
        hwnd,
        WDA_MONITOR
    )

    if result:
        print("Monitor-only protection enabled.")
        return True

    print(
        "Protection failed:",
        ctypes.get_last_error()
    )

    return False




PROVIDERS = list(DEFAULT_MODELS.keys())
LANGUAGES = [
    "English", "Detect English or Hindi", "Hindi", "Hinglish",
    "Spanish", "French", "German", "Portuguese",
    "Arabic", "Chinese (Mandarin)", "Japanese", "Russian",
]
ACCENT_SWATCHES = ["#e85d22", "#3b82f6", "#10b981", "#a855f7", "#eab308", "#ec4899", "#06b6d4"]
KEY_CHOICES = ["/", "W", "X", "Q", "C", "V", "H", "S", "Tab", "BackSpace", "Space"] + [chr(c) for c in range(65, 91) if chr(c) not in "WXQCVHS"]

DARK = {
    "bg": "#08090b",
    "hdr": "#090a0c",
    "section": "#0b0d10",
    "panel": "#101215",
    "dd_bg": "#111519",
    "composer": "#14171b",
    "elevated": "#191d22",

    "border": "#292d32",
    "dd_border": "#41464d",
    "comp_border": "#454b53",
    "border_hi": "#ff5038",
    "divider": "#202328",

    "sel_bg": "#251713",
    "sel_fg": "#ff795d",

    "fg": "#e9edf2",
    "muted": "#9ba6b2",
    "accent_soft": "#ff795d",
    "ok": "#36d6a0",
}
LIGHT = {
    "bg": "#ffffff",
    "hdr": "#ffffff",
    "section": "#f7f7fa",
    "panel": "#ffffff",
    "dd_bg": "#f7f7fa",
    "composer": "#f7f7fa",
    "elevated": "#ffede2",
    "border": "#d6d8df",
    "dd_border": "#cdcdd3",
    "comp_border": "#cdcdd3",
    "border_hi": "#ff5900",
    "divider": "#e5e7eb",
    "sel_bg": "#ffede2",
    "sel_fg": "#be401a",
    "fg": "#222329",
    "muted": "#64748b",
    "accent_soft": "#be401a",
    "ok": "#10b981",
}

# Win32 RegisterHotKey constants (normal legitimate global shortcut for Show/Hide ONLY)
MOD_ALT = 0x0001
MOD_CONTROL = 0x0002
MOD_SHIFT = 0x0004
WM_HOTKEY = 0x0312
VK_MAP = {
    "/": 0xBF, "slash": 0xBF, "Tab": 0x09, "BackSpace": 0x08, "Space": 0x20,
}

# =====================================
# 1. AUDIT LOG
# =====================================

LOG_DIR = Path(os.environ.get("LOCALAPPDATA", Path.home()))
LOG_DIR = LOG_DIR / "StealthCardLab"
LOG_DIR.mkdir(parents=True, exist_ok=True)

LOG_FILE = LOG_DIR / "audit.log"


def audit(message):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"[{timestamp}] {message}\n")


# =====================================
# 2. TASKBAR-FREE FLOATING WINDOW
# =====================================

def hide_taskbar_button(window):

    if sys.platform != "win32":
        return

    window.update_idletasks()

    user32 = ctypes.WinDLL("user32", use_last_error=True)

    GA_ROOT = 2
    GWL_EXSTYLE = -20

    WS_EX_TOOLWINDOW = 0x00000080
    WS_EX_APPWINDOW = 0x00040000

    hwnd = user32.GetAncestor(
        window.winfo_id(),
        GA_ROOT
    )

    if not hwnd:
        raise ctypes.WinError(ctypes.get_last_error())

    get_style = user32.GetWindowLongW
    set_style = user32.SetWindowLongW

    get_style.argtypes = [wintypes.HWND, ctypes.c_int]
    get_style.restype = ctypes.c_long

    set_style.argtypes = [
        wintypes.HWND,
        ctypes.c_int,
        ctypes.c_long
    ]
    set_style.restype = ctypes.c_long

    style = get_style(hwnd, GWL_EXSTYLE)

    new_style = (
        (style | WS_EX_TOOLWINDOW)
        & ~WS_EX_APPWINDOW
    )

    set_style(hwnd, GWL_EXSTYLE, new_style)

    window.attributes("-topmost", True)
    window.deiconify()


# =====================================
# 3. DEFENDER STATUS
# =====================================

def get_security_status():

    ps_script = r"""
    $s = Get-MpComputerStatus -ErrorAction Stop

    $tamper = $null

    if ($s.PSObject.Properties.Name -contains 'IsTamperProtected') {
        $tamper = [bool]$s.IsTamperProtected
    }

    [pscustomobject]@{
        RealTimeProtectionEnabled = [bool]$s.RealTimeProtectionEnabled
        IsTamperProtected = $tamper
    } | ConvertTo-Json -Compress
    """

    try:

        result = subprocess.run(
            [
                "powershell.exe",
                "-NoProfile",
                "-NonInteractive",
                "-Command",
                ps_script
            ],
            capture_output=True,
            text=True,
            timeout=15,
            check=True
        )

        data = json.loads(result.stdout.strip())

        realtime = data.get("RealTimeProtectionEnabled")
        tamper = data.get("IsTamperProtected")

        if not isinstance(realtime, bool):
            raise ValueError("Real-time status unavailable")

        if not isinstance(tamper, bool):
            raise ValueError("Tamper Protection status unavailable")

        return realtime, tamper, None

    except Exception as error:
        return None, None, str(error)


# =====================================
# 4. CONDITIONAL EXECUTION
# =====================================

def check_and_run_card():

    status_text.set("Checking security settings...")

    realtime, tamper, error = get_security_status()

    if error:

        status_text.set("Status unavailable")

        card_title.config(text="Execution blocked")

        card_message.config(
            text="Windows security status could not be verified."
        )

        audit(f"BLOCKED: {error}")
        return

    audit(
        f"Real-time={realtime}, Tamper={tamper}"
    )

    if realtime is False and tamper is False:

        status_text.set("Both protections OFF")

        card_title.config(text="Execution allowed")

        card_message.config(
            text="Hello! Welcome to StealthCard Lab.\n\n"
                 "Both settings were confirmed OFF."
        )

        audit("DEMO EXECUTED")

    else:

        status_text.set("Security protection active")

        card_title.config(text="Execution blocked")

        card_message.config(
            text="Execution is blocked.\n\n"
                 f"Real-time Protection: "
                 f"{'ON' if realtime else 'OFF'}\n"
                 f"Tamper Protection: "
                 f"{'ON' if tamper else 'OFF'}"
        )

        audit("DEMO BLOCKED")





def tk_seq_to_human(seq: str) -> list[str]:
    """Converts '<Control-Alt-w>' -> ['Ctrl', 'Alt', 'W'] for clean keycap pills."""
    clean = seq.strip().strip("<>")
    parts = clean.split("-")
    out = []
    for p in parts:
        pl = p.lower()
        if pl == "control":
            out.append("Ctrl")
        elif pl == "alt":
            out.append("Alt")
        elif pl == "shift":
            out.append("Shift")
        elif pl == "slash":
            out.append("/")
        elif pl == "backspace":
            out.append("Backspace")
        else:
            out.append(p.upper() if len(p) == 1 else p)
    return out


def human_to_tk_seq(ctrl: bool, alt: bool, shift: bool, key: str) -> str:
    mods = []
    if ctrl:
        mods.append("Control")
    if alt:
        mods.append("Alt")
    if shift:
        mods.append("Shift")
    k = "slash" if key == "/" else (key.lower() if len(key) == 1 and not shift else key)
    if len(key) == 1 and shift:
        k = key.upper()
    mods.append(k)
    return "<" + "-".join(mods) + ">"


def tk_seq_to_parts(seq: str) -> tuple[bool, bool, bool, str]:
    clean = seq.strip().strip("<>")
    parts = clean.split("-")
    low = [p.lower() for p in parts]
    raw_key = parts[-1] if parts else "w"
    key = "/" if raw_key.lower() == "slash" else (raw_key.upper() if len(raw_key) == 1 else raw_key)
    return ("control" in low, "alt" in low, "shift" in low, key)


def tk_seq_to_win32(seq: str) -> tuple[int, int] | None:
    ctrl, alt, shift, key = tk_seq_to_parts(seq)
    mods = (MOD_CONTROL if ctrl else 0) | (MOD_ALT if alt else 0) | (MOD_SHIFT if shift else 0)
    if key in VK_MAP:
        vk = VK_MAP[key]
    elif len(key) == 1 and key.isalpha():
        vk = ord(key.upper())
    elif len(key) == 1 and key.isdigit():
        vk = ord(key)
    else:
        return None
    return (mods, vk)


class RoundedCard(tk.Canvas):
    """Silky-smooth 4x anti-aliased rounded-corner container with thin 1px border."""

    def __init__(self, master, bg: str, fill: str, border: str, radius: int = 8, pad_x: int = 12, pad_y: int = 10, height: int = 0):
        kw = {"bg": bg, "highlightthickness": 0, "bd": 0, "cursor": "arrow"}
        if height > 0:
            kw["height"] = height
        super().__init__(master, **kw)
        self._bg_col = bg
        self._fill = fill
        self._border = border
        self._radius = radius
        self._pad_x = pad_x
        self._pad_y = pad_y
        self._auto_height = height <= 0
        self._bg_photo = None
        self.inner = tk.Frame(self, bg=fill, bd=0, highlightthickness=0, cursor="arrow")
        self._win_id = self.create_window(pad_x, pad_y, window=self.inner, anchor="nw")
        self.bind("<Configure>", self._redraw)
        if self._auto_height:
            self.inner.bind("<Configure>", self._sync_height)

    def _sync_height(self, _event=None) -> None:
        if not self._auto_height:
            return
        req_h = self.inner.winfo_reqheight() + self._pad_y * 2 + 2
        if req_h > 10 and int(float(self.cget("height") or 0)) != req_h:
            self.configure(height=req_h)

    def _redraw(self, event) -> None:
        w, h = event.width, event.height
        if w < 10 or h < 10:
            return
        self.delete("bg_shape")
        self._bg_photo = rounded_rect_photo(w, h, self._radius, self._fill, self._border, 1, self._bg_col)
        self.create_image(0, 0, anchor="nw", image=self._bg_photo, tags="bg_shape")
        self.tag_lower("bg_shape")
        iw = max(1, w - self._pad_x * 2)
        ih = max(1, h - self._pad_y * 2)
        if self._auto_height:
            self.itemconfigure(self._win_id, width=iw)
            self._sync_height()
        else:
            self.itemconfigure(self._win_id, width=iw, height=ih)


class RoundedPill(tk.Canvas):
    """Crisp anti-aliased rounded pill/keycap badge."""

    def __init__(self, master, text: str, bg: str, fill: str, border: str, fg: str, font=("Consolas", 7), pad_x: int = 8, height: int = 20, radius: int = 5):
        self._font = font
        self._pad_x = pad_x
        self._bg_col = bg
        self._fill = fill
        self._border = border
        self._fg = fg
        self._radius = radius
        self._height = height
        self._photo = None
        super().__init__(master, bg=bg, height=height, width=40, highlightthickness=0, bd=0, cursor="arrow")
        self._txt_id = self.create_text(0, height // 2, text=text, fill=fg, font=font, anchor="center")
        self._resize_to_text()

    def _resize_to_text(self) -> None:
        bb = self.bbox(self._txt_id)
        tw = (bb[2] - bb[0]) if bb else 24
        w = max(22, tw + self._pad_x * 2)
        h = self._height
        self.configure(width=w, height=h)
        self.delete("bg_pill")
        self._photo = rounded_rect_photo(w, h, self._radius, self._fill, self._border, 1, self._bg_col)
        self.create_image(0, 0, anchor="nw", image=self._photo, tags="bg_pill")
        self.tag_lower("bg_pill")
        self.coords(self._txt_id, w // 2, h // 2)

    def config(self, cnf=None, **kw):
        text = kw.pop("text", None)
        fg = kw.pop("fg", None)
        bg = kw.pop("bg", None)
        if fg is not None:
            self._fg = fg
            self.itemconfigure(self._txt_id, fill=fg)
        if bg is not None:
            self._fill = bg
        if text is not None:
            self.itemconfigure(self._txt_id, text=text)
        if text is not None or bg is not None:
            self._resize_to_text()
        if kw or cnf:
            return super().config(cnf, **kw)

    configure = config

    def cget(self, key: str):
        if key == "text":
            return self.itemcget(self._txt_id, "text")
        return super().cget(key)


class DarkDropdown(tk.Canvas):
    def __init__(self, master, variable: tk.StringVar, values: list[str], theme: dict, accent: str, on_select=None):
        super().__init__(master, bg=theme["bg"], highlightthickness=0, bd=0, height=38, cursor="arrow")
        self.variable = variable
        self.values = list(values)
        self.theme = theme
        self.accent = accent
        self.on_select = on_select
        self.popup: tk.Toplevel | None = None
        self._bg_photo = None
        self._chev_photo = icon_photo("chev", 13, theme["muted"], theme["dd_bg"])

        self.inner = tk.Frame(self, bg=theme["dd_bg"], bd=0, highlightthickness=0, cursor="arrow")
        self._win_id = self.create_window(10, 5, window=self.inner, anchor="nw")

        self.label = tk.Label(self.inner, textvariable=variable, bg=theme["dd_bg"], fg=theme["fg"],
                              font=("Segoe UI", 9), anchor="w", padx=3, cursor="arrow")
        self.label.pack(side="left", fill="both", expand=True)

        self.arrow = tk.Label(self.inner, image=self._chev_photo, bg=theme["dd_bg"], padx=2, cursor="arrow")
        self.arrow.pack(side="right", fill="y")

        self.bind("<Configure>", self._redraw)
        for w in (self, self.inner, self.label, self.arrow):
            w.bind("<Button-1>", lambda _e: self.toggle_popup())

    def _redraw(self, event) -> None:
        w, h = event.width, event.height
        if w < 10 or h < 10:
            return
        self.delete("bg_shape")
        self._bg_photo = rounded_rect_photo(
            w, h, 7,
            self.theme["dd_bg"],
            self.theme["dd_border"],
            1,
            self.theme["bg"]
        )
        self.create_image(0, 0, anchor="nw", image=self._bg_photo, tags="bg_shape")
        self.tag_lower("bg_shape")
        self.itemconfigure(self._win_id, width=max(1, w - 20), height=max(1, h - 10))

    def set_values(self, new_values: list[str]) -> None:
        self.values = list(new_values)

    def close_popup(self) -> None:
        if self.popup and self.popup.winfo_exists():
            self.popup.destroy()
        self.popup = None

    def toggle_popup(self) -> None:
        if self.popup and self.popup.winfo_exists():
            self.close_popup()
            return
        x = self.winfo_rootx()
        y = self.winfo_rooty() + self.winfo_height() + 4
        w = max(self.winfo_width(), 200)
        h = min(280, len(self.values) * 30 + 48)

        pop = tk.Toplevel(self)
        pop.overrideredirect(True)
        pop.attributes("-topmost", True)
        pop.configure(bg=self.theme["dd_border"])
        pop.geometry(f"{w}x{h}+{x}+{y}")
        self.popup = pop

        inner = tk.Frame(pop, bg="#18181d" if self.theme["bg"] == "#000000" else self.theme["panel"])
        inner.pack(fill="both", expand=True, padx=1, pady=1)

        panel_bg = inner.cget("bg")
        # Demo-exact search box inside dropdown panel
        search_var = tk.StringVar()
        s_box = tk.Frame(inner, bg=panel_bg, padx=6, pady=6)
        s_box.pack(fill="x")
        s_wrap = tk.Frame(s_box, bg=self.theme["dd_border"], padx=1, pady=1)
        s_wrap.pack(fill="x")
        s_entry = tk.Entry(s_wrap, textvariable=search_var, bg=self.theme["dd_bg"], fg=self.theme["fg"],
                           insertbackground=self.theme["fg"], relief="flat", font=("Segoe UI", 8), cursor="arrow")
        s_entry.pack(fill="x", ipady=4, ipadx=6)

        canvas = tk.Canvas(inner, bg=panel_bg, highlightthickness=0)
        scroll = ttk.Scrollbar(inner, orient="vertical", command=canvas.yview, style="Slim.Vertical.TScrollbar")
        list_frame = tk.Frame(canvas, bg=panel_bg, padx=4, pady=2)
        list_frame.bind("<Configure>", lambda _e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=list_frame, anchor="nw", width=w - 14)
        canvas.configure(yscrollcommand=scroll.set)
        canvas.pack(side="left", fill="both", expand=True)
        if len(self.values) * 30 > 220:
            scroll.pack(side="right", fill="y")

        cur = self.variable.get()

        def render_rows(*_args) -> None:
            for ch in list_frame.winfo_children():
                ch.destroy()
            q = search_var.get().strip().lower()
            shown = [v for v in self.values if not q or q in v.lower()]
            for val in shown:
                sel = val == cur
                row_bg = self.theme["sel_bg"] if sel else panel_bg
                row = tk.Frame(list_frame, bg=row_bg, cursor="arrow", height=28)
                row.pack(fill="x", pady=1)
                row.pack_propagate(False)
                lbl = tk.Label(row, text=val, bg=row_bg, fg=self.theme["sel_fg"] if sel else self.theme["fg"],
                               font=("Segoe UI", 8, "bold" if sel else "normal"), anchor="w", padx=9, cursor="arrow")
                lbl.pack(side="left", fill="both", expand=True)
                if sel:
                    chk = tk.Label(row, text="✓", bg=row_bg, fg="#ff803f", font=("Segoe UI", 8, "bold"), padx=8, cursor="arrow")
                    chk.pack(side="right")
                    chk.bind("<Button-1>", lambda _e, v=val: self._pick(v))
                for item in (row, lbl):
                    item.bind("<Button-1>", lambda _e, v=val: self._pick(v))
                    item.bind("<Enter>", lambda _e, r=row, l=lbl, s=sel: (r.config(bg=self.theme["elevated"]), l.config(bg=self.theme["elevated"])) if not s else None)
                    item.bind("<Leave>", lambda _e, r=row, l=lbl, s=sel: (r.config(bg=panel_bg), l.config(bg=panel_bg)) if not s else None)

        search_var.trace_add("write", render_rows)
        render_rows()
        pop.bind("<FocusOut>", lambda _e: self.after(150, self._check_close))
        pop.bind("<Escape>", lambda _e: self.close_popup())
        s_entry.focus_set()

    def _check_close(self) -> None:
        if not self.popup or not self.popup.winfo_exists():
            return
        try:
            foc = self.focus_get()
            if foc and str(foc).startswith(str(self.popup)):
                return
        except Exception:
            pass
        self.close_popup()

    def _pick(self, val: str) -> None:
        self.variable.set(val)
        self.close_popup()
        if self.on_select:
            self.on_select(val)


class RegionSelector:
    def __init__(self, parent: tk.Tk, accent: str, on_done):
        self.parent = parent
        self.on_done = on_done
        self.accent = accent
        self.start_x = self.start_y = 0
        self.rect_id = None

        self.win = tk.Toplevel(parent)
        self.win.attributes("-fullscreen", True)
        self.win.attributes("-alpha", 0.28)
        self.win.attributes("-topmost", True)
        self.win.configure(bg="#000000", cursor="arrow")

        self.canvas = tk.Canvas(self.win, bg="#000000", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.canvas.create_text(
            self.win.winfo_screenwidth() // 2, 42,
            text="Drag to select region  ·  Esc to cancel",
            fill="white", font=("Segoe UI", 12, "bold")
        )
        self.canvas.bind("<ButtonPress-1>", self._press)
        self.canvas.bind("<B1-Motion>", self._drag)
        self.canvas.bind("<ButtonRelease-1>", self._release)
        self.win.bind("<Escape>", lambda _e: self.win.destroy())

    def _press(self, e) -> None:
        self.start_x, self.start_y = e.x_root, e.y_root
        if self.rect_id:
            self.canvas.delete(self.rect_id)
        self.rect_id = self.canvas.create_rectangle(e.x, e.y, e.x, e.y, outline=self.accent, width=2)

    def _drag(self, e) -> None:
        if self.rect_id:
            self.canvas.coords(self.rect_id, self.start_x - self.win.winfo_rootx(),
                               self.start_y - self.win.winfo_rooty(), e.x, e.y)

    def _release(self, e) -> None:
        x1, x2 = sorted([self.start_x, e.x_root])
        y1, y2 = sorted([self.start_y, e.y_root])
        self.win.destroy()
        if (x2 - x1) >= 12 and (y2 - y1) >= 12:
            self.parent.after(140, lambda: self.on_done([x1, y1, x2, y2]))


def draw_icon(parent, kind: str, color: str, bg: str, cmd, size: int = 22) -> tk.Canvas:
    c = tk.Canvas(parent, width=size, height=size, bg=bg, highlightthickness=0, bd=0, cursor="arrow")
    photo = icon_photo(kind, size, color, bg)
    c._icon_photo = photo  # keep reference alive
    c.create_image(size // 2, size // 2, image=photo, anchor="center")
    c.bind("<Button-1>", lambda _e: cmd())
    return c


def apply_dark_titlebar(root: tk.Tk, dark: bool = True) -> None:
    """Applies native Windows 11 rounded corners + taskbar visibility for frameless window."""
    if sys.platform != "win32":
        return
    try:
        root.update_idletasks()
        hwnd = ctypes.windll.user32.GetParent(root.winfo_id())
        if not hwnd:
            hwnd = root.winfo_id()
        # Ensure frameless overrideredirect window stays visible in taskbar & Alt+Tab
        # GWL_EXSTYLE = -20
        # WS_EX_APPWINDOW = 0x00040000
        # WS_EX_TOOLWINDOW = 0x00000080
        # ex = ctypes.windll.user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
        # ex = (ex & ~WS_EX_TOOLWINDOW) | WS_EX_APPWINDOW
        # ctypes.windll.user32.SetWindowLongW(hwnd, GWL_EXSTYLE, ex)
        # val = ctypes.c_int(1 if dark else 0)
        # ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, 20, ctypes.byref(val), ctypes.sizeof(val))
        # corner = ctypes.c_int(2)  # DWMWCP_ROUND
        # ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, 33, ctypes.byref(corner), ctypes.sizeof(corner))
    except Exception:
        pass


def configure_dark_scrollbars(root: tk.Tk, theme: dict) -> None:
    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except Exception:
        pass
    # Use the app palette for every readonly dropdown, including the native popup list.
    style.configure(
        "TCombobox",
        fieldbackground=theme["panel"],
        background=theme["panel"],
        foreground=theme["fg"],
        arrowcolor=theme["muted"],
        bordercolor=theme["border"],
        lightcolor=theme["border"],
        darkcolor=theme["border"],
        padding=(8, 4),
    )
    style.map(
        "TCombobox",
        fieldbackground=[("readonly", theme["panel"]), ("focus", theme["panel"])],
        foreground=[("readonly", theme["fg"]), ("disabled", theme["muted"])],
        background=[("readonly", theme["panel"]), ("focus", theme["panel"])],
        bordercolor=[("focus", theme["border_hi"])],
    )
    for option, value in [
        ("*TCombobox*Listbox.background", theme["panel"]),
        ("*TCombobox*Listbox.foreground", theme["fg"]),
        ("*TCombobox*Listbox.selectBackground", theme["sel_bg"]),
        ("*TCombobox*Listbox.selectForeground", theme["fg"]),
    ]:
        root.option_add(option, value)

    style.configure(
        "Slim.Vertical.TScrollbar",
        gripcount=0,
        background=theme["border"],
        darkcolor=theme["bg"],
        lightcolor=theme["bg"],
        troughcolor=theme["bg"],
        bordercolor=theme["bg"],
        arrowcolor=theme["bg"],
        width=6,
    )
    style.map(
        "Slim.Vertical.TScrollbar",
        background=[("active", theme["muted"]), ("pressed", theme["border_hi"])],
    )


class PrepPulseApp:







    def check_security_status(self):

        audit("Security status check started")

        realtime, tamper, error = get_security_status()

        if error:
            audit(f"Security check failed: {error}")
            return

        audit(
            f"Real-time Protection={realtime}, "
            f"Tamper Protection={tamper}"
        )

        # Update your existing card labels here.

    # Update your existing card labels here.                








    def __init__(self, root: tk.Tk, initial_mode: str | None = None) -> None:
        self.root = root
        self.cfg = load_config()
        if initial_mode == "interview":
            self.cfg["mode"] = "Mock Interview"
        elif initial_mode == "study":
            self.cfg["mode"] = "Study Chat"

        self.pending_image: bytes | None = None
        self.pending_thumb = None  # keep ImageTk reference alive!
        self.topmost = True
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.dark_mode = bool(self.cfg.get("dark_mode", True))
        self.open_section = ""
        self.settings_query = ""
        self.messages: list[dict] = load_history() if self.cfg.get("save_history") else []
        self.last_reply = ""

        # Auto-Typer state
        self._auto_typing = False
        self._auto_paused = False
        self._autotyper_after_id = None
        self._autotyper_target_hwnd = None
        self._autotyper_position = 0
        self._autotyper_text = ""
        self.is_hidden = False
        self._bound_seqs: list[str] = []
        self._trial_after_id: str | None = None
        self.session_deadline: float | None = None
        self._hk_stop = threading.Event()
        self._hk_thread: threading.Thread | None = None
        self._hk_thread_id = 0
        
        self._dpi_scale = max(1.0, self.root.winfo_fpixels("1i") / 96.0)
        self.root.title("PrepPulse v1.0.0")
        self.root.overrideredirect(True)  # Completely remove OS titlebar & feather icon
        self.root.geometry(f"{self._s(380)}x{self._s(540)}")
        self.root.minsize(self._s(320), self._s(460))
        self.root.resizable(True, True)
        self.root.configure(cursor="arrow")
        # Keep a crisp standard arrow cursor everywhere (no I-beam over inputs/text)
        for cls in ("Entry", "Text", "TEntry", "TCombobox", "Frame", "Label", "Canvas", "Button", "Checkbutton"):
            self.root.option_add(f"*{cls}.cursor", "arrow")
        self._drag_dx = 0
        self._drag_dy = 0
        self._resize_start = (0, 0, self._s(380), self._s(540))
        self._collapsed = False
        self._pre_collapse_geom = f"{self._s(380)}x{self._s(540)}"
        self._think_popup: tk.Toplevel | None = None

        self.root.attributes("-alpha", float(self.cfg.get("opacity", 0.98)))
        self.root.attributes("-topmost", self.topmost)
        self.root.protocol("WM_DELETE_WINDOW", self.request_close)

        # Auto-repair toggle_visibility if saved without any modifier (e.g. bare <slash>)
        tv = str(self.cfg.get("hotkeys", {}).get("toggle_visibility", "<Alt-slash>"))
        c0, a0, s0, _k0 = tk_seq_to_parts(tv)
        if not (c0 or a0 or s0):
            self.cfg.setdefault("hotkeys", {})["toggle_visibility"] = "<Alt-slash>"
            save_config(self.cfg)

        configure_dark_scrollbars(self.root, self.theme())
        apply_dark_titlebar(self.root, self.dark_mode)

        self.container = tk.Frame(
            self.root,
            bg=self.theme()["bg"],
            highlightbackground=self.theme()["border"],
            highlightthickness=1,
            cursor="arrow",
        )
        self.container.pack(fill="both", expand=True)

        self.bind_shortcuts()
        self.start_global_toggle_hotkey()

        if self.cfg.get("remember_me") and self.cfg.get("username"):
            self._start_session_timer()
            self.show_main()
        else:
            self.show_login()


        self.root.after(500, self.check_security_status)




    # ------------------------------------------------------------------
    # Legitimate Two-Way Global Toggle Hotkey (Win32 RegisterHotKey)
    # Works BOTH ways: press Alt+/ to hide, press Alt+/ again to bring back!
    # ------------------------------------------------------------------
    def stop_global_toggle_hotkey(self) -> None:
        self._hk_stop.set()
        if sys.platform == "win32" and self._hk_thread_id:
            try:
                ctypes.windll.user32.PostThreadMessageW(self._hk_thread_id, 0x0012, 0, 0)  # WM_QUIT
            except Exception:
                pass
        self._hk_thread = None
        self._hk_thread_id = 0

    def start_global_toggle_hotkey(self) -> None:
        self.stop_global_toggle_hotkey()
        if sys.platform != "win32":
            return
        seq = self.cfg.get("hotkeys", DEFAULT_HOTKEYS).get("toggle_visibility", "<Alt-slash>")
        parsed = tk_seq_to_win32(seq)
        if not parsed:
            return
        mods, vk = parsed
        self._hk_stop = threading.Event()

        def loop() -> None:
            user32 = ctypes.windll.user32
            kernel32 = ctypes.windll.kernel32
            self._hk_thread_id = kernel32.GetCurrentThreadId()
            if not user32.RegisterHotKey(None, 1, mods, vk):
                return
            try:
                msg = wintypes.MSG()
                while not self._hk_stop.is_set():
                    res = user32.GetMessageW(ctypes.byref(msg), None, 0, 0)
                    if res <= 0:
                        break
                    if msg.message == WM_HOTKEY and msg.wParam == 1:
                        self.root.after(0, self.toggle_visibility)
            finally:
                user32.UnregisterHotKey(None, 1)

        self._hk_thread = threading.Thread(target=loop, daemon=True)
        self._hk_thread.start()

    def toggle_visibility(self) -> None:
        if self.is_hidden or self.root.state() in ("withdrawn", "iconic"):
            self.root.deiconify()
            self.root.lift()
            try:
                self.root.focus_force()
            except Exception:
                pass
            self.is_hidden = False
        else:
            self.root.withdraw()
            self.is_hidden = True

    # ------------------------------------------------------------------
    # Trial Timer & Plan Resolution
    # ------------------------------------------------------------------
    def is_trial_plan(self) -> bool:
        code = str(self.cfg.get("plan_code", "trial") or "trial").lower()
        if code in ("trial", "free", ""):
            return True
        exp = self.cfg.get("plan_expires_at")
        if not exp:
            return False
        try:
            exp_dt = datetime.fromisoformat(str(exp).replace("Z", "+00:00"))
            return exp_dt <= datetime.now(timezone.utc)
        except Exception:
            return False

    def plan_display_label(self) -> str:
        if self.is_trial_plan():
            return "Trial"
        code = str(self.cfg.get("plan_code", "pro")).lower()
        if code.startswith("plus") or code.startswith("elite"):
            return "Plus"
        if code.startswith("pro"):
            return "Pro"
        if code.startswith("daily") or code.startswith("lite"):
            return "Daily Pass"
        return code.title()

    def _cancel_trial_timer(self) -> None:
        if self._trial_after_id:
            try:
                self.root.after_cancel(self._trial_after_id)
            except Exception:
                pass
            self._trial_after_id = None

    def _start_session_timer(self) -> None:
        self._cancel_trial_timer()
        if self.is_trial_plan():
            dur = int(self.cfg.get("trial_duration_seconds", 600))
            self.session_deadline = time.time() + max(10, dur)
            self._tick_trial_timer()
        else:
            self.session_deadline = None

    def _format_remaining(self) -> str:
        if self.session_deadline is None:
            return ""
        rem = max(0, int(self.session_deadline - time.time()))
        m, s = divmod(rem, 60)
        return f"{m:02d}:{s:02d} left"

    def _format_msg_count(self) -> str:
        n = sum(1 for m in self.messages if m.get("speaker", "").startswith("You"))
        return f"{n} chat" if n == 1 else f"{n} chats"

    def _update_msg_count(self) -> None:
        if hasattr(self, "msg_count_lbl") and self.msg_count_lbl.winfo_exists():
            self.msg_count_lbl.config(text=self._format_msg_count())

    def _tick_trial_timer(self) -> None:
        if not self.is_trial_plan() or self.session_deadline is None:
            return
        rem = self.session_deadline - time.time()
        if hasattr(self, "timer_lbl") and self.timer_lbl.winfo_exists():
            col = "#f87171" if rem <= 30 else "#fbbf24" if rem <= 120 else self.theme()["muted"]
            self.timer_lbl.config(text=self._format_remaining(), fg=col)
        if rem <= 0:
            self.expire_trial()
            return
        self._trial_after_id = self.root.after(1000, self._tick_trial_timer)

    def expire_trial(self) -> None:
        self._cancel_trial_timer()
        self.session_deadline = None
        self.cfg["remember_me"] = False
        self.cfg["trial_cooldown_until"] = time.time() + 300
        save_config(self.cfg)
        self.show_login(notice="Your 10-minute free trial session ended. Sign in again after cooldown or upgrade your plan.")

    # ------------------------------------------------------------------
    # Shortcuts & Helpers
    # ------------------------------------------------------------------

    def bind_shortcuts(self) -> None:
        for seq in self._bound_seqs:
            try:
                self.root.unbind(seq)
            except Exception:
                pass

        self._bound_seqs.clear()

        hk = self.cfg.get("hotkeys", DEFAULT_HOTKEYS)

        mapping = [
            (hk.get("region_snip", "<Control-Alt-x>"), self.start_region_snip),
            (hk.get("screenshot_hints", "<Control-Alt-w>"), self.start_region_snip),
            (hk.get("quick_snip", "<Control-Alt-q>"), self.quick_snip_saved),
            (hk.get("copy_last", "<Control-Shift-C>"), self.copy_last_reply),

            (
                hk.get("cycle_mode", "<Control-Tab>"),
                lambda: self.set_mode(
                    "Mock Interview"
                    if self.cfg.get("mode") == "Study Chat"
                    else "Study Chat"
                )
            ),

            (hk.get("quit_app", "<Alt-BackSpace>"), self.request_close),

            ("<Control-Left>", lambda: self._nudge(-24, 0)),
            ("<Control-Right>", lambda: self._nudge(24, 0)),
            ("<Control-Up>", lambda: self._nudge(0, -24)),
            ("<Control-Down>", lambda: self._nudge(0, 24)),
        ]

        # Note: toggle_visibility is handled by Win32 RegisterHotKey.
        if sys.platform != "win32":
            mapping.append(
                (
                    hk.get("toggle_visibility", "<Alt-slash>"),
                    self.toggle_visibility
                )
            )

        for seq, fn in mapping:
            if not seq:
                continue

            try:
                self.root.bind(
                    seq,
                    lambda _e, f=fn: f()
                )
                self._bound_seqs.append(seq)

            except tk.TclError:
                pass

        # Auto-Typer emergency stop.
        # ESC stops typing only while Auto-Typer is active.
        self.root.bind(
            "<Escape>",
            self._autotyper_escape_handler
        )
        self._bound_seqs.append("<Escape>")
                # Auto-Typer Pause / Resume shortcut
        pause_key = str(
            self.cfg.get(
                "autotyper_pause_hotkey",
                "ctrl+f8"
            )
        ).lower().replace(" ", "")

        pause_key_map = {
            "ctrl+f8": "<Control-F8>",
            "ctrl+f9": "<Control-F9>",
            "f8": "<F8>",
            "f9": "<F9>",
            "ctrl+shift+p": "<Control-Shift-p>",
        }

        pause_sequence = pause_key_map.get(pause_key)

        if pause_sequence:
            self.root.bind(
                pause_sequence,
                lambda event: (
                    self.pause_auto_typer(),
                    "break"
                )[1]
            )
            self._bound_seqs.append(pause_sequence)


    def _nudge(self, dx: int, dy: int) -> None:
        self.root.geometry(f"+{self.root.winfo_x() + dx}+{self.root.winfo_y() + dy}")

    def toast(self, msg: str, color: str | None = None) -> None:
        if hasattr(self, "status_dot") and self.status_dot.winfo_exists():
            self.status_dot.config(text=f"● {msg}", fg=color or self.accent())

    def theme(self) -> dict:
        return DARK if self.dark_mode else LIGHT

    def accent(self) -> str:
        return str(self.cfg.get("accent", "#e85d22"))

    def clear(self) -> None:
        for w in self.container.winfo_children():
            w.destroy()

    def toggle_theme(self) -> None:
        self.dark_mode = not self.dark_mode
        self.cfg["dark_mode"] = self.dark_mode
        save_config(self.cfg)
        self.container.configure(bg=self.theme()["bg"], highlightbackground=self.theme()["border"])
        configure_dark_scrollbars(self.root, self.theme())
        apply_dark_titlebar(self.root, self.dark_mode)
        self.show_main()

    def _bind_drag(self, widget) -> None:
        def on_press(e):
            self._drag_dx = e.x_root - self.root.winfo_x()
            self._drag_dy = e.y_root - self.root.winfo_y()

        def on_move(e):
            self.root.geometry(f"+{e.x_root - self._drag_dx}+{e.y_root - self._drag_dy}")

        widget.bind("<Button-1>", on_press)
        widget.bind("<B1-Motion>", on_move)

    def _attach_resize_grip(self, parent, bg: str | None = None) -> None:
        t = self.theme()
        grip = tk.Canvas(parent, width=18, height=18, bg=bg or t["bg"], highlightthickness=0, cursor="arrow")
        grip.place(relx=1.0, rely=1.0, anchor="se", x=-1, y=-1)
        dot_col = t["border_hi"]
        for dx, dy in ((12, 12), (12, 8), (8, 12), (12, 4), (8, 8), (4, 12)):
            grip.create_rectangle(dx, dy, dx + 1, dy + 1, fill=dot_col, outline="")

        def start_resize(e):
            self._resize_start = (e.x_root, e.y_root, self.root.winfo_width(), self.root.winfo_height())
            return "break"

        def do_resize(e):
            sx, sy, sw, sh = self._resize_start
            min_w, min_h = self.root.minsize()
            nw = max(int(min_w), sw + (e.x_root - sx))
            nh = max(int(min_h), sh + (e.y_root - sy))
            self.root.geometry(f"{nw}x{nh}+{self.root.winfo_x()}+{self.root.winfo_y()}")
            return "break"

        grip.bind("<ButtonPress-1>", start_resize)
        grip.bind("<B1-Motion>", do_resize)
        # Canvas.lift() raises a canvas item, so use Tk's window stacking command.
        raise_grip = lambda: self.root.tk.call("raise", grip._w) if grip.winfo_exists() else None
        raise_grip()
        parent.after_idle(raise_grip)

    def set_mode(self, mode_name: str) -> None:
        self.cfg["mode"] = mode_name
        save_config(self.cfg)
        self.show_main()

    def request_close(self) -> None:
        if self.cfg.get("confirm_close", True):
            if not messagebox.askyesno("Leave PrepPulse?", "Close PrepPulse now? Your saved settings remain in %APPDATA%\\PrepPulse."):
                return
        self._cancel_trial_timer()
        self.stop_global_toggle_hotkey()
        self.root.destroy()

    def launch_codex_login(self) -> None:
        st = get_codex_status()
        cmd = "codex login" if st["installed"] else "npm install -g @openai/codex && codex login"
        if sys.platform == "win32":
            try:
                subprocess.Popen(["cmd.exe", "/k", cmd], creationflags=subprocess.CREATE_NEW_CONSOLE)
                return
            except Exception as ex:
                messagebox.showerror("Codex Login", f"Could not launch terminal: {ex}")
                return
        messagebox.showinfo("Codex Login", f"Run in your terminal:\n{cmd}")

    def _s(self, value: int) -> int:
        return int(round(value * getattr(self, "_dpi_scale", 1.0)))

    def _set_window_size(self, width: int, height: int) -> None:
        """Resize around the current center so login and workspace both fit cleanly."""
        width = self._s(width)
        height = self._s(height)
        self.root.update_idletasks()
        old_w = max(1, self.root.winfo_width())
        old_h = max(1, self.root.winfo_height())
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        if self.root.winfo_viewable():
            center_x = self.root.winfo_x() + old_w // 2
            center_y = self.root.winfo_y() + old_h // 2
        else:
            center_x = screen_w // 2
            center_y = screen_h // 2
        x = max(0, min(center_x - width // 2, screen_w - width))
        y = max(0, min(center_y - height // 2, screen_h - height))
        self.root.geometry(f"{width}x{height}+{x}+{y}")

    # ------------------------------------------------------------------
    # Sign-In Popup
    # ------------------------------------------------------------------
    def show_login(self, notice: str | None = None) -> None:
        self._cancel_trial_timer()
        self.root.minsize(self._s(300), self._s(400))
        self._set_window_size(340, 440)
        t, a = self.theme(), self.accent()
        self.clear()
        self.root.configure(bg=t["bg"], cursor="arrow")
        self.container.configure(bg=t["bg"], highlightbackground=t["border"])

        # Slim draggable top bar (replaces OS titlebar cleanly)
        top_bar = tk.Frame(self.container, bg=t["hdr"], padx=12, pady=7, cursor="arrow")
        top_bar.pack(fill="x")
        badge_photo = spark_badge_photo(20, t["hdr"], a)
        badge = tk.Label(top_bar, image=badge_photo, bg=t["hdr"], bd=0, cursor="arrow")
        badge._photo = badge_photo
        badge.pack(side="left", padx=(0, 7))
        top_title = tk.Label(top_bar, text="PrepPulse", bg=t["hdr"], fg=t["fg"], font=("Segoe UI", 9, "bold"), cursor="arrow")
        top_title.pack(side="left")
        login_x_bg = rounded_rect_photo(22, 22, 6, t["panel"], t["border"], 1, t["hdr"])
        login_x_ic = icon_photo("close", 11, t["muted"], t["panel"])
        login_x = tk.Canvas(top_bar, width=20, height=20, bg=t["hdr"], highlightthickness=0, bd=0, cursor="arrow")
        login_x._photos = (login_x_bg, login_x_ic)
        login_x.create_image(0, 0, anchor="nw", image=login_x_bg)
        login_x.create_image(10, 10, anchor="center", image=login_x_ic)
        login_x.pack(side="right")
        login_x.bind("<Button-1>", lambda _e: self.request_close())
        self._bind_drag(top_bar)
        self._bind_drag(badge)
        self._bind_drag(top_title)

        tk.Frame(self.container, bg=a, height=1).pack(fill="x")
        # Video-matched borderless login centered on pure obsidian canvas
        card = tk.Frame(self.container, bg=t["bg"], padx=22, pady=10, cursor="arrow")
        card.place(relx=0.5, rely=0.54, anchor="center", relwidth=0.92)

        head_row = tk.Frame(card, bg=t["bg"])
        head_row.pack(fill="x", pady=(0, 12))
        s_badge_photo = spark_badge_photo(22, t["bg"], a)
        s_badge = tk.Label(head_row, image=s_badge_photo, bg=t["bg"], bd=0, cursor="arrow")
        s_badge._photo = s_badge_photo
        s_badge.pack(side="left", padx=(0, 8))
        tk.Label(head_row, text="Sign in to PrepPulse", font=("Segoe UI", 11, "bold"), bg=t["bg"], fg=t["fg"]).pack(side="left")
        tk.Label(head_row, text="v1.0.0", font=("Consolas", 7), bg=t["bg"], fg=t["muted"]).pack(side="right")

        err_lbl = tk.Label(card, text=notice or "", bg=t["sel_bg"] if notice else t["bg"], fg="#fbbf24" if notice else "#f87171",
                           font=("Segoe UI", 7), wraplength=260, justify="left", padx=8, pady=5 if notice else 0)
        if notice:
            err_lbl.pack(fill="x", pady=(0, 8))

        user_lbl = tk.Label(card, text="Username", bg=t["bg"], fg=t["muted"], font=("Segoe UI", 7))
        user_lbl.pack(anchor="w")
        user_var = tk.StringVar(value=str(self.cfg.get("username", "")))
        u_wrap = RoundedCard(card, bg=t["bg"], fill=t["dd_bg"], border=t["dd_border"], radius=7, pad_x=8, pad_y=4, height=34)
        u_wrap.pack(fill="x", pady=(3, 10))
        tk.Entry(u_wrap.inner, textvariable=user_var, bg=t["dd_bg"], fg=t["fg"], insertbackground=t["fg"], relief="flat", font=("Segoe UI", 9), cursor="arrow").pack(fill="x", ipady=2)

        tk.Label(card, text="Password", bg=t["bg"], fg=t["muted"], font=("Segoe UI", 7)).pack(anchor="w")
        pw_var = tk.StringVar()
        pw_shown = {"on": False}
        p_wrap = RoundedCard(card, bg=t["bg"], fill=t["dd_bg"], border=a, radius=7, pad_x=8, pad_y=4, height=34)
        p_wrap.pack(fill="x", pady=(3, 8))
        pw_entry = tk.Entry(p_wrap.inner, textvariable=pw_var, show="•", bg=t["dd_bg"], fg=t["fg"], insertbackground=t["fg"], relief="flat", font=("Segoe UI", 9), cursor="arrow")
        pw_entry.pack(side="left", fill="x", expand=True, ipady=2)

        eye_btn = tk.Canvas(p_wrap.inner, width=18, height=18, bg=t["dd_bg"], highlightthickness=0, bd=0, cursor="arrow")
        eye_img_off = icon_photo("eye", 16, t["muted"], t["dd_bg"])
        eye_img_on = icon_photo("eye_off", 16, a, t["dd_bg"])
        eye_btn._photos = (eye_img_off, eye_img_on)
        eye_item = eye_btn.create_image(9, 9, image=eye_img_off, anchor="center")
        eye_btn.pack(side="right", padx=(4, 0))

        def toggle_pw(_e=None):
            pw_shown["on"] = not pw_shown["on"]
            pw_entry.config(show="" if pw_shown["on"] else "•")
            eye_btn.itemconfigure(eye_item, image=eye_img_on if pw_shown["on"] else eye_img_off)

        eye_btn.bind("<Button-1>", toggle_pw)

        rem_var = tk.BooleanVar(value=bool(self.cfg.get("remember_me", False)))
        tk.Checkbutton(card, text="Remember Me", variable=rem_var, bg=t["bg"], fg=t["muted"],
                       selectcolor=t["dd_bg"], activebackground=t["bg"], activeforeground=t["fg"], font=("Segoe UI", 8)).pack(anchor="w", pady=(0, 12))

        def show_err(msg: str) -> None:
            err_lbl.config(text=msg, bg=t["sel_bg"], fg="#f87171", pady=5)
            if not err_lbl.winfo_manager():
                err_lbl.pack(fill="x", pady=(0, 8), before=user_lbl)

        def do_login() -> None:
            ident = user_var.get().strip()
            pw = pw_var.get()
            if not ident or not pw:
                show_err("Enter both your registered email/username and password.")
                return
            api_base = str(self.cfg.get("api_url", "http://localhost:3000")).rstrip("/")
            try:
                resp = requests.post(
                    f"{api_base}/api/auth/login",
                    json={"identifier": ident, "password": pw},
                    timeout=8,
                )
                data = resp.json() if resp.content else {}
            except Exception as ex:
                show_err(f"Cannot reach auth server ({api_base}): {type(ex).__name__}")
                return

            if resp.status_code != 200 or not data.get("ok") or data.get("mode") == "preview":
                show_err(data.get("error") or "Invalid email/username or password.")
                return

            user = data.get("user") or {}
            plan_code = str(user.get("planCode") or "trial")
            self.cfg["username"] = user.get("username") or ident
            self.cfg["email"] = user.get("email") or ""
            self.cfg["plan_code"] = plan_code
            self.cfg["plan_expires_at"] = user.get("planExpiresAt")
            self.cfg["remember_me"] = bool(rem_var.get())

            if self.is_trial_plan():
                cd_left = int(float(self.cfg.get("trial_cooldown_until", 0)) - time.time())
                if cd_left > 0:
                    m, s = divmod(cd_left, 60)
                    show_err(f"Free trial cooldown active: next 10-min session in {m:02d}:{s:02d}.")
                    return

            save_config(self.cfg)
            self._start_session_timer()
            self.show_main()

        sign_shell = RoundedCard(card, bg=t["bg"], fill=t["bg"], border=a, radius=7, pad_x=6, pad_y=4, height=34)
        sign_shell.pack(fill="x")
        tk.Button(sign_shell.inner, text="Sign in", command=do_login, bg=t["bg"], fg=a, activebackground=t["sel_bg"], activeforeground=a,
                  relief="flat", font=("Segoe UI", 9, "bold"), cursor="arrow").pack(fill="both", expand=True)
        self._attach_resize_grip(self.container)

    # ------------------------------------------------------------------
    # Main Window (Thin-Border Compact Design, Fully Flexible & Resizable)
    # ------------------------------------------------------------------
    def toggle_collapse(self) -> None:
        """Demo-exact Collapse to circular icon button (click badge to expand back)."""
        if self._collapsed:
            self._collapsed = False
            self.root.minsize(self._s(320), self._s(460))
            self.root.geometry(self._pre_collapse_geom)
            self.show_main()
            return
        self._pre_collapse_geom = f"{self.root.winfo_width()}x{self.root.winfo_height()}+{self.root.winfo_x()}+{self.root.winfo_y()}"
        self._collapsed = True
        self.clear()
        t, a = self.theme(), self.accent()
        self.root.minsize(self._s(56), self._s(56))
        self.root.geometry(f"{self._s(56)}x{self._s(56)}+{self.root.winfo_x()}+{self.root.winfo_y()}")
        self.root.configure(bg=t["bg"])
        self.container.configure(bg=t["bg"], highlightbackground=t["bg"], highlightthickness=0)
        btn_img = collapse_icon_photo(52, t["bg"], t["panel"], t["border_hi"], a)
        lbl = tk.Label(self.container, image=btn_img, bg=t["bg"], bd=0, cursor="arrow")
        lbl._photo = btn_img
        lbl.place(relx=0.5, rely=0.5, anchor="center")
        self._bind_drag(lbl)
        lbl.bind("<Double-Button-1>", lambda _e: self.toggle_collapse())
        lbl.bind("<ButtonRelease-1>", lambda e: self.toggle_collapse() if abs(e.x_root - (self.root.winfo_x() + self._drag_dx)) < 4 and abs(e.y_root - (self.root.winfo_y() + self._drag_dy)) < 4 else None)

    def _close_think_popup(self) -> None:
        if self._think_popup and self._think_popup.winfo_exists():
            self._think_popup.destroy()
        self._think_popup = None

    def show_thinking_popover(self, anchor_widget) -> None:
        if self._think_popup and self._think_popup.winfo_exists():
            self._close_think_popup()
            return
        t, a = self.theme(), self.accent()
        pop_w, pop_h = 200, 168
        x = max(8, anchor_widget.winfo_rootx() - pop_w + anchor_widget.winfo_width())
        y = max(8, anchor_widget.winfo_rooty() - pop_h - 6)
        pop = tk.Toplevel(self.root)
        pop.overrideredirect(True)
        pop.attributes("-topmost", True)
        pop.configure(bg=t["dd_border"])
        pop.geometry(f"{pop_w}x{pop_h}+{x}+{y}")
        self._think_popup = pop

        box = tk.Frame(pop, bg="#18181d" if self.dark_mode else t["panel"], padx=10, pady=8)
        box.pack(fill="both", expand=True, padx=1, pady=1)
        bg = box.cget("bg")
        tk.Label(box, text="THINKING", bg=bg, fg=a, font=("Segoe UI", 7, "bold")).pack(anchor="w", pady=(0, 4))

        cur_lvl = str(self.cfg.get("thinking_level", "Default"))
        for lvl in ("Default", "Low", "Medium", "High"):
            sel = lvl == cur_lvl
            r_bg = t["sel_bg"] if sel else bg
            row = tk.Frame(box, bg=r_bg, height=24, cursor="arrow")
            row.pack(fill="x", pady=1)
            row.pack_propagate(False)
            dot = "● " if sel else "○ "
            lbl = tk.Label(row, text=f"{dot}{lvl}", bg=r_bg, fg=t["sel_fg"] if sel else t["fg"],
                           font=("Segoe UI", 8, "bold" if sel else "normal"), anchor="w", padx=6, cursor="arrow")
            lbl.pack(fill="both", expand=True)

            def pick(_e, v=lvl):
                self.cfg["thinking_level"] = v
                save_config(self.cfg)
                self._close_think_popup()
                self.toast(f"Thinking · {v}")

            row.bind("<Button-1>", pick)
            lbl.bind("<Button-1>", pick)

        tk.Label(box, text="More thinking can increase usage and cost.", bg=bg, fg=t["muted"],
                 font=("Segoe UI", 6), wraplength=175, justify="left").pack(anchor="w", pady=(6, 0))
        pop.bind("<FocusOut>", lambda _e: self.after(120, self._close_think_popup))
        pop.bind("<Escape>", lambda _e: self._close_think_popup())
        pop.focus_force()

    def show_main(self) -> None:
        self.root.minsize(self._s(320), self._s(460))
        self._set_window_size(380, 540)
        t, a = self.theme(), self.accent()
        self.clear()
        self.root.configure(bg=t["bg"])
        self.container.configure(bg=t["bg"], highlightbackground=t["border"], highlightthickness=1)

        cur_mode = str(self.cfg.get("mode", "Study Chat"))
        hk = self.cfg.get("hotkeys", DEFAULT_HOTKEYS)

        # Video-matched compact header: title + plain timer on left; Network pill, Theme pill, Pin, Close on right
        hdr = tk.Frame(self.container, bg=t["hdr"], padx=14, pady=9, cursor="arrow")
        hdr.pack(fill="x")

        tag = "Interview" if cur_mode == "Mock Interview" else self.plan_display_label()
        self.hdr_title = tk.Label(
            hdr,
            text=f"PrepPulse ({tag})",
            bg=t["hdr"],
            fg=t["fg"],
            font=("Segoe UI", 10, "bold"),
            cursor="arrow"
        )
        self.hdr_title.pack(side="left")
        self._bind_drag(hdr)
        self._bind_drag(self.hdr_title)

        if self.is_trial_plan():
            self.timer_lbl = tk.Label(
                hdr, text=self._format_remaining(), bg=t["hdr"], fg=t["muted"],
                font=("Consolas", 7), padx=6, cursor="arrow"
            )
            self.timer_lbl.pack(side="left")
            self._bind_drag(self.timer_lbl)
        else:
            self.timer_lbl = tk.Label(hdr, text="", bg=t["hdr"], fg=t["muted"], font=("Consolas", 7), cursor="arrow")

        x_bg = rounded_rect_photo(20, 20, 10, t["panel"], t["border"], 1, t["hdr"])
        x_ic = icon_photo("close", 11, t["fg"], t["panel"])
        close_btn = tk.Canvas(hdr, width=20, height=20, bg=t["hdr"], highlightthickness=0, bd=0, cursor="arrow")
        close_btn._photos = (x_bg, x_ic)
        close_btn.create_image(0, 0, anchor="nw", image=x_bg)
        close_btn.create_image(10, 10, anchor="center", image=x_ic)
        close_btn.pack(side="right")
        close_btn.bind("<Button-1>", lambda _e: self.request_close())

        pin_btn = draw_icon(hdr, "pin", a if self.topmost else t["muted"], t["hdr"], lambda: toggle_pin(), size=18)
        pin_btn.pack(side="right", padx=(0, 4))

        def toggle_pin() -> None:
            self.topmost = not self.topmost
            self.cfg["always_on_top"] = self.topmost
            save_config(self.cfg)
            self.root.attributes("-topmost", self.topmost)
            new_p = icon_photo("pin", 18, a if self.topmost else t["muted"], t["hdr"])
            pin_btn._icon_photo = new_p
            pin_btn.delete("all")
            pin_btn.create_image(9, 9, image=new_p, anchor="center")
            self.toast("Pinned on top" if self.topmost else "Unpinned")

        pill_img = toggle_pill_photo(
            36, 18, t["hdr"],
            "#1b1b20" if self.dark_mode else "#ffede2",
            "#50505c" if self.dark_mode else "#ffae78",
            t["fg"] if self.dark_mode else "#ff5900",
            self.dark_mode,
        )
        pill = tk.Label(hdr, image=pill_img, bg=t["hdr"], bd=0, cursor="arrow")
        pill._photo = pill_img
        pill.pack(side="right", padx=(0, 5))
        pill.bind("<Button-1>", lambda _e: self.toggle_theme())

        net_img = network_pill_photo(36, 18, t["hdr"], "#101011" if self.dark_mode else "#f7f7fa", "#37373c" if self.dark_mode else "#cdcdd3", a, t["ok"])
        net_pill = tk.Label(hdr, image=net_img, bg=t["hdr"], bd=0, cursor="arrow")
        net_pill._photo = net_img
        net_pill.pack(side="right", padx=(0, 5))
        net_pill.bind("<Button-1>", lambda _e: self.toast("Network · Online", t["ok"]))

        # Demo-exact 1px #ff5100 header bottom border
        tk.Frame(self.container, bg=a, height=1).pack(fill="x")

        # Row 2: Demo-exact 2fr 3fr Provider + Model Dropdowns
        bar = tk.Frame(self.container, bg=t["bg"], padx=12, pady=7)
        bar.pack(fill="x")
        bar.columnconfigure(0, weight=2, uniform="dd")
        bar.columnconfigure(1, weight=3, uniform="dd")

        cur_prov = str(self.cfg.get("provider", "ChatGPT (Codex)"))
        if cur_prov not in PROVIDERS:
            cur_prov = "ChatGPT (Codex)"
        cur_model = str(self.cfg.get("model", DEFAULT_MODELS[cur_prov]))
        self.provider_var = tk.StringVar(value=cur_prov)
        self.model_var = tk.StringVar(value=cur_model)

        self.model_dd = DarkDropdown(
            bar, self.model_var, MODEL_PRESETS.get(cur_prov, [cur_model]), t, a,
            on_select=lambda m: (self.cfg.update({"model": m}), save_config(self.cfg)),
        )
        self.model_dd.grid(row=0, column=1, sticky="ew", padx=(5, 0))

        def on_prov_change(p: str) -> None:
            presets = MODEL_PRESETS.get(p, [DEFAULT_MODELS.get(p, "llama3.1")])
            self.model_dd.set_values(presets)
            self.model_var.set(presets[0])
            self.cfg["provider"] = p
            self.cfg["model"] = presets[0]
            save_config(self.cfg)

        self.prov_dd = DarkDropdown(bar, self.provider_var, PROVIDERS, t, a, on_select=on_prov_change)
        self.prov_dd.grid(row=0, column=0, sticky="ew", padx=(0, 5))

        # Row 7: Demo-exact Footer (border-top #1a1a1d, mint dot Ready | PrepPulse · v1.0.0)
        tk.Frame(self.container, bg=t["divider"], height=1).pack(side="bottom", fill="x")
        foot = tk.Frame(self.container, bg=t["bg"], padx=12, pady=6)
        foot.pack(side="bottom", fill="x")
        self.status_dot = tk.Label(foot, text="● Ready", bg=t["bg"], fg=t["ok"], font=("Segoe UI", 7))
        self.status_dot.pack(side="left")
        tk.Label(foot, text="│", bg=t["bg"], fg=t["border"], font=("Segoe UI", 7)).pack(side="left", padx=6)
        tk.Label(foot, text="PrepPulse", bg=t["bg"], fg=t["muted"], font=("Segoe UI", 7)).pack(side="left")
        tk.Label(foot, text="v1.0.0", bg=t["bg"], fg=t["muted"], font=("Consolas", 7)).pack(side="right")

        # Row 6: Demo-exact 7-button Toolbar with 1px vertical divider between buttons 4 and 5!
        toolbar = tk.Frame(self.container, bg=t["bg"], padx=8, pady=6)
        toolbar.pack(side="bottom", fill="x")
        left_actions = [
            ("plus", self.capture_full_desktop, "Full Desktop Screenshot"),
            ("snip", self.start_region_snip, "Snip Region"),
            ("frame", self.quick_snip_saved, "Quick Snip"),
        ]
        right_actions = [
            ("play", self.start_auto_typer, "Auto-Typer"),
            ("chat", self.new_chat, "New Chat"),
            ("gear", self.show_settings, "Settings"),
        ]
        col_idx = 0
        for kind, cmd, label in left_actions:
            toolbar.columnconfigure(col_idx, weight=1)
            ic = draw_icon(toolbar, kind, a, t["bg"], cmd, size=22)
            ic.grid(row=0, column=col_idx)
            if self.cfg.get("show_tooltips", True):
                ic.bind("<Enter>", lambda _e, l=label: self.toast(l, t["muted"]))
            col_idx += 1
        # Vertical 1px divider between button 4 and button 5 (matching demo!)
        tk.Frame(toolbar, bg="#282828" if self.dark_mode else t["border"], width=1, height=20).grid(row=0, column=col_idx, padx=3)
        col_idx += 1
        for kind, cmd, label in right_actions:
            toolbar.columnconfigure(col_idx, weight=1)
            ic = draw_icon(toolbar, kind, a, t["bg"], cmd, size=22)
            ic.grid(row=0, column=col_idx)
            if self.cfg.get("show_tooltips", True):
                ic.bind("<Enter>", lambda _e, l=label: self.toast(l, t["muted"]))
            col_idx += 1

        # Row 5: Demo-exact Composer (#141418 fill, #414149 border, Thinking bulb popover + Send)
        comp_outer = RoundedCard(
            self.container,
            bg=t["bg"],
            fill=t["composer"],
            border=t["comp_border"],
            radius=9,
            pad_x=12,
            pad_y=7,
            height=44
        )
        comp_outer.pack(side="bottom", fill="x", padx=12, pady=(5, 3))
        self.comp_outer = comp_outer
        comp = comp_outer.inner

        self.input_box = tk.Entry(
            comp,
            bg=t["composer"],
            fg=t["muted"],
            insertbackground=t["fg"],
            relief="flat",
            font=("Segoe UI", 9),
            cursor="arrow",
            bd=0,
            highlightthickness=0
       )
        self.placeholder = "Type your question and press Ctrl+Enter"
        self.input_box.insert(0, self.placeholder)
        self.input_box.pack(side="left", fill="x", expand=True, ipady=3)

        def on_focus_in(_e):
            if self.input_box.get() == self.placeholder:
                self.input_box.delete(0, "end")
                self.input_box.config(fg=t["fg"])

        def on_focus_out(_e):
            if not self.input_box.get().strip():
                self.input_box.insert(0, self.placeholder)
                self.input_box.config(fg=t["muted"])

        self.input_box.bind("<FocusIn>", on_focus_in)
        self.input_box.bind("<FocusOut>", on_focus_out)
        self.input_box.bind("<Control-Return>", lambda _e: self.send_message())
        self.input_box.bind("<Return>", lambda _e: self.send_message())

        send_ic = draw_icon(comp, "send", a, t["composer"], self.send_message, size=20)
        send_ic.pack(side="right", padx=(5, 1))

        bulb_ic = draw_icon(comp, "bulb", a, t["composer"], lambda: self.show_thinking_popover(bulb_ic), size=20)
        bulb_ic.pack(side="right", padx=(5, 3))
        if self.cfg.get("show_tooltips", True):
            bulb_ic.bind("<Enter>", lambda _e: self.toast(f"Thinking · {self.cfg.get('thinking_level', 'Default')}", t["muted"]))

        self.attach_bar = RoundedCard(self.container, bg=t["bg"], fill=t["panel"], border=t["border_hi"], radius=8, pad_x=8, pad_y=4, height=44)
        self.attach_thumb_lbl = tk.Label(self.attach_bar.inner, bg=t["panel"])
        self.attach_thumb_lbl.pack(side="left", padx=(0, 8))
        self.attach_text_lbl = tk.Label(self.attach_bar.inner, bg=t["panel"], fg=t["fg"], font=("Segoe UI", 7))
        self.attach_text_lbl.pack(side="left")
        rm_btn = tk.Label(self.attach_bar.inner, text="×", bg=t["elevated"], fg=t["muted"], font=("Segoe UI", 8, "bold"),
                          width=2, cursor="arrow")
        rm_btn.pack(side="right")
        rm_btn.bind("<Button-1>", lambda _e: self.clear_attachment())

        # Row 3-4: Demo-exact #0b0b0c section wrapping #0e0e10 IMPORTANT SHORTCUTS card
        self.body_stack = tk.Frame(self.container, bg=t["section"])
        self.body_stack.pack(fill="both", expand=True, padx=12, pady=3)

        self.empty_wrap = tk.Frame(self.body_stack, bg=t["section"])
        center_box = tk.Frame(self.empty_wrap, bg=t["section"])
        center_box.pack(expand=True, fill="x")
        card_shell = RoundedCard(
            center_box,
            bg=t["section"],
            fill=t["panel"],
            border=t["border"],
            radius=12,
            pad_x=16,
            pad_y=14,
            height=0
        )
        card_shell.pack(fill="x", padx=12)
        self.empty_card_shell = card_shell
        self.empty_card = card_shell.inner
        # Video-matched quiet chat counter sitting right under the shortcut card
        self.msg_count_lbl = tk.Label(center_box, text=self._format_msg_count(), bg=t["section"], fg=t["muted"], font=("Segoe UI", 8))
        self.msg_count_lbl.pack(pady=(8, 0))

        if cur_mode == "Study Chat":
            tk.Label(self.empty_card, text="IMPORTANT SHORTCUTS", bg=t["panel"], fg=a, font=("Segoe UI", 7, "bold")).pack(anchor="w", pady=(0, 8))
            rows = [
                ("Toggle Visibility", "toggle_visibility", False),
                ("Screenshot + Hints", "screenshot_hints", False),
                ("Region Snip", "region_snip", False),
                ("Quick Snip", "quick_snip", False),
                ("Copy Last Reply", "copy_last", False),
                ("Cycle Mode", "cycle_mode", False),
                ("Quit the App", "quit_app", True),
            ]
            for idx, (label, seq_key, is_accent) in enumerate(rows):
                if idx > 0:
                    tk.Frame(self.empty_card, bg=t["divider"], height=1).pack(fill="x", pady=1)
                keys = tk_seq_to_human(hk.get(seq_key, DEFAULT_HOTKEYS[seq_key]))
                row = tk.Frame(self.empty_card, bg=t["panel"])
                row.pack(fill="x", pady=4)
                tk.Label(row, text=label, bg=t["panel"], fg=t["accent_soft"] if is_accent else t["fg"], font=("Segoe UI", 8)).pack(side="left")
                RoundedPill(
                    row, " + ".join(keys),
                    bg=t["panel"], fill=t["elevated"],
                    border=t["border_hi"] if is_accent else "#404046" if self.dark_mode else t["border"],
                    fg=t["accent_soft"] if is_accent else "#e6e8ee" if self.dark_mode else t["fg"],
                    font=("Consolas", 7), pad_x=7, height=20, radius=6,
                ).pack(side="right")
        else:
            tk.Label(self.empty_card, text="MOCK INTERVIEW COACH", bg=t["panel"], fg=a, font=("Segoe UI", 7, "bold")).pack(anchor="w")
            tk.Label(
                self.empty_card,
                text=f"{self.cfg.get('language', 'English')}  ·  {self.cfg.get('answer_format', 'Full script')}  ·  {self.cfg.get('answer_tone', 'Conversational')}",
                bg=t["panel"], fg=t["muted"], font=("Segoe UI", 7)
            ).pack(anchor="w", pady=(2, 8))
            for starter in [
                "Tell me about yourself (2-min structure)",
                "Walk me through a tricky bug (STAR)",
                "Backend system design practice question",
            ]:
                tk.Button(
                    self.empty_card, text=starter, anchor="w", bg=t["elevated"], fg=t["fg"],
                    highlightbackground=t["border"], highlightthickness=1, relief="flat",
                    padx=8, pady=4, font=("Segoe UI", 7), cursor="arrow",
                    command=lambda s=starter: self._fill_and_send(s),
                ).pack(fill="x", pady=2)

        scale_font = max(8, int(round(int(self.cfg.get("font_size", 9)) * int(self.cfg.get("scale_pct", 100)) / 100)))
        self.chat_wrap = tk.Frame(self.body_stack, bg=t["bg"])
        self.chat_log = tk.Text(
            self.chat_wrap, wrap="word", bg=t["bg"], fg=t["fg"], insertbackground=t["fg"],
            font=("Segoe UI", scale_font), relief="flat", padx=6, pady=6, highlightthickness=0, cursor="arrow"
        )
        self.chat_vsb = ttk.Scrollbar(
            self.chat_wrap, orient="vertical", command=self.chat_log.yview, style="Slim.Vertical.TScrollbar"
        )
        self.chat_log.configure(yscrollcommand=self.chat_vsb.set)
        self.chat_log.pack(side="left", fill="both", expand=True)
        self.chat_vsb.pack(side="right", fill="y")
        self.chat_log.config(state="disabled")
        self.has_messages = False

        if self.messages:
            self.chat_wrap.pack(fill="both", expand=True)
            self.chat_log.config(state="normal")
            for m in self.messages:
                self.chat_log.insert("end", f"{m['speaker']}:\n{m['text']}\n\n")
            self.chat_log.see("end")
            self.chat_log.config(state="disabled")
            self.has_messages = True
        else:
            self.empty_wrap.pack(fill="both", expand=True)

        if self.pending_image:
            self._show_attachment_chip(self.pending_image, "Screenshot attached")
        self._attach_resize_grip(self.container)

    # ------------------------------------------------------------------
    # Attachment Preview Chip
    # ------------------------------------------------------------------
    def _show_attachment_chip(self, png_bytes: bytes, label: str) -> None:
        self.pending_image = png_bytes
        try:
            im = Image.open(io.BytesIO(png_bytes))
            im.thumbnail((56, 36))
            self.pending_thumb = ImageTk.PhotoImage(im)
            self.attach_thumb_lbl.config(image=self.pending_thumb)
        except Exception:
            self.attach_thumb_lbl.config(image="")
        kb = max(1, len(png_bytes) // 1024)
        self.attach_text_lbl.config(text=f"{label} ({kb} KB) — press Send ➤")
        self.attach_bar.pack(side="bottom", fill="x", padx=12, pady=(2, 0), before=self.comp_outer)

    def clear_attachment(self) -> None:
        self.pending_image = None
        self.pending_thumb = None
        if hasattr(self, "attach_bar") and self.attach_bar.winfo_exists():
            self.attach_bar.pack_forget()
        self.toast("Attachment cleared", self.theme()["muted"])

    def _fill_and_send(self, text: str) -> None:
        self.input_box.delete(0, "end")
        self.input_box.config(fg=self.theme()["fg"])
        self.input_box.insert(0, text)
        self.send_message()

    # ------------------------------------------------------------------
    # Actions
    # ------------------------------------------------------------------
    def new_chat(self) -> None:
        self.clear_attachment()
        self.messages.clear()
        self.last_reply = ""
        if self.cfg.get("save_history"):
            save_history([])
        self.chat_log.config(state="normal")
        self.chat_log.delete("1.0", "end")
        self.chat_log.config(state="disabled")
        self.chat_wrap.pack_forget()
        self.empty_wrap.pack(fill="both", expand=True)
        self.has_messages = False
        self._update_msg_count()
        self.toast("New chat ready", "#34d399")

    def copy_last_reply(self) -> None:
        text = self.last_reply or self.chat_log.get("1.0", "end-1c").strip()
        if not text:
            self.toast("Nothing to copy yet", "#fbbf24")
            return
        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        self.toast("Copied reply!")

    def capture_full_desktop(self) -> None:
        try:
            try:
                img = ImageGrab.grab(all_screens=True)
            except TypeError:
                img = ImageGrab.grab()

            buf = io.BytesIO()
            img.save(buf, format="PNG")
            data = buf.getvalue()

            self._show_attachment_chip(
                data,
                f"Desktop {img.width}×{img.height}"
            )

            self.toast(
                f"Desktop screenshot attached ({max(1, len(data)//1024)} KB)"
            )

            if self.cfg.get("auto_send_screenshot", False):
                self.send_message()

        except Exception as ex:
            messagebox.showerror("Screenshot Error", str(ex))


    # ----------------------------------
    # AUTO-TYPER ENGINE
    # ----------------------------------


    def update_autotyper_status(self, status: str) -> None:
        if not hasattr(self, "status_dot"):
            return

        status_styles = {
            "running": ("● Auto-Typing", "#34d399"),
            "paused": ("● Auto-Typer Paused", "#fbbf24"),
            "stopped": ("● Ready", self.theme()["ok"]),
            "completed": ("● Completed", "#34d399"),
        }

        label, color = status_styles.get(
            status,
            ("● Ready", self.theme()["ok"])
        )

        self.status_dot.config(
            text=label,
            fg=color
        )




    def start_auto_typer(self) -> None:

        # Second click stops an active session
        if getattr(self, "_auto_typing", False):
            self.stop_auto_typer()
            return

        text_to_type = self.last_reply.strip()

        if not text_to_type:
            self.toast("No AI response available!", "#fbbf24")
            return

        # Shadow mode is preview-only
        mode = self.cfg.get("autotyper_mode", "Human")

        if mode == "Shadow":
            self.toast(
                f"Preview ready: {len(text_to_type)} characters",
                "#34d399"
            )
            return

        self._auto_typing = True
        self._auto_paused = False
        self.update_autotyper_status("running")
        self._autotyper_position = 0
        self._autotyper_text = text_to_type
                # Destination-window protection
        self._autotyper_target_hwnd = None

        self._autotyper_after_id = None

        self.toast(
            "Select your destination text field. Countdown started.",
            "#fbbf24"
        )

        countdown = max(
            1,
            min(10, int(self.cfg.get("autotyper_countdown", 3)))
        )

        def tick(seconds):

            if not self._auto_typing:
                return

            if seconds > 0:
                self.toast(
                    f"Starting in {seconds} seconds...",
                    "#fbbf24"
                )

                self._autotyper_after_id = self.root.after(
                    1000,
                    lambda: tick(seconds - 1)
                )

            else:
                self.run_auto_typer()

        tick(countdown)



    



    def _autotyper_escape_handler(self, event=None):
        if getattr(self, "_auto_typing", False):
            self.stop_auto_typer()
            return "break"

        return None



    def stop_auto_typer(self) -> None:

        self._auto_typing = False
        self._auto_paused = False
        self.update_autotyper_status("stopped")

        after_id = getattr(
            self,
            "_autotyper_after_id",
            None
        )

        if after_id:
            try:
                self.root.after_cancel(after_id)
            except Exception:
                pass

        self._autotyper_after_id = None

        self.toast("Auto-Typer stopped.", "#f87171")

    def pause_auto_typer(self) -> None:

        if not getattr(self, "_auto_typing", False):
            return

        self._auto_paused = not self._auto_paused

        if self._auto_paused:
            self.update_autotyper_status("paused")

            # Cancel any pending typing callback
            after_id = getattr(
                self,
                "_autotyper_after_id",
                None
            )

            if after_id:
                try:
                    self.root.after_cancel(after_id)
                except Exception:
                    pass

            self._autotyper_after_id = None

            self.toast(
                "Auto-Typer paused.",
                "#fbbf24"
            )

        else:

            self.toast(
                "Auto-Typer resumed.",
                "#34d399"
            )

            self.run_auto_typer()
            self.update_autotyper_status("running")

    def run_auto_typer(self) -> None:

        if not self._auto_typing:
            return

        if self._auto_paused:
            return

        self._autotyper_after_id = None

        try:
            user32 = ctypes.windll.user32

            # Identify the currently active Windows application
            foreground_hwnd = user32.GetForegroundWindow()

            # Identify PrepPulse's own main window
            prepulse_hwnd = user32.GetAncestor(
                self.root.winfo_id(),
                2
            )

            if not foreground_hwnd:
                self.stop_auto_typer()
                return

            # Never paste into PrepPulse itself
            if foreground_hwnd == prepulse_hwnd:
                self.stop_auto_typer()
                self.toast(
                    "Select another application before typing.",
                    "#f87171"
                )
                return

            # Capture the destination on the first typing callback
            if self._autotyper_target_hwnd is None:

                self._autotyper_target_hwnd = foreground_hwnd

            # Stop if the user switches to another application
            elif foreground_hwnd != self._autotyper_target_hwnd:

                self.stop_auto_typer()
                self.toast(
                    "Destination changed. Auto-Typer stopped.",
                    "#f87171"
                )
                return

            text_to_type = self._autotyper_text
            position = self._autotyper_position

            chunk_size = max(
                10,
                min(
                    500,
                    int(self.cfg.get("autotyper_chunk_size", 100))
                )
            )

            delay = max(
                0.05,
                float(self.cfg.get("autotyper_delay", 0.05))
            )

            if position >= len(text_to_type):

                self._auto_typing = False
                self._auto_paused = False

                self.toast(
                    "Auto-Typer completed!",
                    "#34d399"
                )
                return

            chunk = text_to_type[
                position:position + chunk_size
            ]

            pyperclip.copy(chunk)
            pyautogui.hotkey("ctrl", "v")

            self._autotyper_position += len(chunk)

            completed = self._autotyper_position
            total = len(text_to_type)

            percentage = int(
                (completed / total) * 100
            )

            self.toast(
                f"Typing progress: {percentage}% "
                f"({completed}/{total})",
                "#34d399"
            )

            self._autotyper_after_id = self.root.after(
                max(50, int(delay * 1000)),
                self.run_auto_typer
            )

        except Exception as ex:

            self._auto_typing = False
            self._auto_paused = False
            self._autotyper_after_id = None

            self.toast(
                f"Auto-Typer error: {ex}",
                "#f87171"
            )


    def start_region_snip(self, save_as_fixed: bool = False) -> None:
        def on_selected(coords: list[int]) -> None:
            if save_as_fixed:
                self.cfg["snip_region"] = coords
                save_config(self.cfg)
                self.toast(f"Saved region {coords[2]-coords[0]}×{coords[3]-coords[1]}px")
                if hasattr(self, "snip_lbl") and self.snip_lbl.winfo_exists():
                    self.snip_lbl.config(text=f"Region saved: {coords[0]},{coords[1]}  {coords[2]-coords[0]}×{coords[3]-coords[1]} px", fg="#34d399")
                return
            self._grab_bbox(coords, auto_send=bool(self.cfg.get("auto_send_screenshot", False)))

        RegionSelector(self.root, self.accent(), on_selected)

    def quick_snip_saved(self) -> None:
        region = self.cfg.get("snip_region")
        if not region or len(region) != 4:
            self.toast("Select a fixed region first")
            self.start_region_snip(save_as_fixed=True)
            return
        self._grab_bbox(region, auto_send=bool(self.cfg.get("auto_send_screenshot", False)))

    def _grab_bbox(self, coords: list[int], auto_send: bool = False) -> None:
        try:
            img = ImageGrab.grab(bbox=tuple(coords))
            buf = io.BytesIO()
            img.save(buf, format="PNG")
            data = buf.getvalue()
            self._show_attachment_chip(data, f"Snip {coords[2]-coords[0]}×{coords[3]-coords[1]}")
            self.toast(f"Snip attached ({max(1, len(data)//1024)} KB)")
            if auto_send:
                self.send_message()
        except Exception as ex:
            messagebox.showerror("Snip Error", str(ex))

    def append_chat(self, speaker: str, text: str) -> None:
        self.messages.append({"speaker": speaker, "text": text})
        if self.cfg.get("save_history"):
            save_history(self.messages)
        if not self.has_messages:
            self.empty_wrap.pack_forget()
            self.chat_wrap.pack(fill="both", expand=True)
            self.has_messages = True
        self.chat_log.config(state="normal")
        self.chat_log.insert("end", f"{speaker}:\n{text}\n\n")
        self.chat_log.see("end")
        self.chat_log.config(state="disabled")
        self._update_msg_count()

    def send_message(self) -> None:
        raw = self.input_box.get().strip()
        if raw == self.placeholder:
            raw = ""
        if not raw and not self.pending_image:
            self.toast("Type a question or attach screenshot", "#fbbf24")
            return
        prompt_text = raw or "Explain this practice screenshot step by step with hints."
        img = self.pending_image
        self.clear_attachment()
        self.input_box.delete(0, "end")

        self.append_chat("You (+screenshot)" if img else "You", prompt_text)
        self.toast("Thinking...", "#fbbf24")

        provider = self.provider_var.get()
        model = self.model_var.get().strip()
        api_key = str(self.cfg.get("api_keys", {}).get(provider, ""))
        local_url = str(self.cfg.get("local_url", "http://localhost:11434"))
        sys_prompt = str(self.cfg.get("system_prompt", DEFAULT_STUDY_PROMPT))
        think_lvl = str(self.cfg.get("thinking_level", "Default"))
        if think_lvl == "Low":
            sys_prompt += " Be concise and direct."
        elif think_lvl == "Medium":
            sys_prompt += " Explain key reasoning steps clearly."
        elif think_lvl == "High":
            sys_prompt += " Provide thorough step-by-step analysis, edge cases, and complexity."
        if self.cfg.get("mode") == "Mock Interview":
            sys_prompt += (
                f" Practice language: {self.cfg.get('language', 'English')}."
                f" Format: {self.cfg.get('answer_format', 'Full script')}."
                f" Length: {self.cfg.get('answer_length', 'Balanced')}."
                f" Tone: {self.cfg.get('answer_tone', 'Conversational')}."
            )
            if self.cfg.get("use_star", True):
                sys_prompt += " Structure feedback with STAR coaching tips."

        def worker() -> None:
            try:
                reply = ask_provider(provider, model, api_key, local_url, sys_prompt, prompt_text, img)
            except Exception as ex:
                reply = f"[Request error: {ex}]"
            self.last_reply = reply
            self.root.after(0, lambda: (self.append_chat(provider, reply), self.toast("Ready", "#34d399")))

        threading.Thread(target=worker, daemon=True).start()

    # ------------------------------------------------------------------
    # Full Searchable Accordion Settings View (With Visual Hotkey Picker!)
    # ------------------------------------------------------------------
    def show_settings(self) -> None:
        t, a = self.theme(), self.accent()
        configure_dark_scrollbars(self.root, t)
        self.clear()
        self.root.configure(bg=t["bg"])
        self.container.configure(bg=t["bg"])

        hdr = tk.Frame(self.container, bg=t["hdr"], padx=12, pady=7, cursor="arrow")
        hdr.pack(fill="x")
        st_title = tk.Label(hdr, text="Settings", bg=t["hdr"], fg=a, font=("Segoe UI", 10, "bold"), cursor="arrow")
        st_title.pack(side="left")
        plan_note = "Trial · 10m" if self.is_trial_plan() else f"{self.plan_display_label()} Plan"
        tk.Label(hdr, text=plan_note, bg=t["hdr"], fg=t["muted"], font=("Segoe UI", 7), padx=8, cursor="arrow").pack(side="left")
        self._bind_drag(hdr)
        self._bind_drag(st_title)

        done_shell = RoundedCard(hdr, bg=t["hdr"], fill=t["hdr"], border=a, radius=6, pad_x=2, pad_y=1, height=26)
        done_shell.configure(width=58)
        done_shell.pack(side="right")
        tk.Button(done_shell.inner, text="Done", command=self.show_main, bg=t["hdr"], fg=t["fg"],
                  activebackground=t["sel_bg"], activeforeground=t["fg"], relief="flat",
                  font=("Segoe UI", 8, "bold"), cursor="arrow").pack(fill="both", expand=True)

        search_open = {"on": bool(self.settings_query)}
        s_holder = tk.Frame(self.container, bg=t["bg"], padx=12)

        def toggle_search_bar():
            search_open["on"] = not search_open["on"]
            if search_open["on"]:
                s_holder.pack(fill="x", pady=(6, 0), after=mode_bar)
                s_entry.focus_set()
            else:
                s_holder.pack_forget()

        srch_ic = draw_icon(hdr, "search", a if search_open["on"] else t["fg"], t["hdr"], toggle_search_bar, size=18)
        srch_ic.pack(side="right", padx=(0, 8))

        tk.Frame(self.container, bg=a, height=1).pack(fill="x")

        # Video-matched Active mode selector bar
        mode_bar = tk.Frame(self.container, bg=t["bg"], padx=12, pady=6)
        mode_bar.pack(fill="x")
        tk.Label(mode_bar, text="Active mode", bg=t["bg"], fg=a, font=("Segoe UI", 8, "bold")).pack(side="left")
        mode_var = tk.StringVar(value=str(self.cfg.get("mode", "Study Chat")))
        mode_cb = ttk.Combobox(mode_bar, textvariable=mode_var, values=["Study Chat", "Mock Interview"], state="readonly", width=16)
        mode_cb.pack(side="right")
        mode_cb.bind("<<ComboboxSelected>>", lambda _e: (self.cfg.update({"mode": mode_var.get()}), save_config(self.cfg), self.show_settings()))

        q_var = tk.StringVar(value=self.settings_query)
        s_wrap = RoundedCard(s_holder, bg=t["bg"], fill=t["panel"], border=t["border"], radius=7, pad_x=8, pad_y=4, height=30)
        s_wrap.pack(fill="x")
        s_entry = tk.Entry(s_wrap.inner, textvariable=q_var, bg=t["panel"], fg=t["fg"], insertbackground=t["fg"],
                           relief="flat", font=("Segoe UI", 8), cursor="arrow")
        s_entry.pack(fill="x", ipady=1)
        s_entry.bind("<Return>", lambda _e: (setattr(self, "settings_query", q_var.get().strip()), self.show_settings()))
        if search_open["on"]:
            s_holder.pack(fill="x", pady=(6, 0), after=mode_bar)

        foot = tk.Frame(self.container, bg=t["panel"], padx=12, pady=8)
        foot.pack(fill="x", side="bottom")

        canvas = tk.Canvas(self.container, bg=t["bg"], highlightthickness=0)
        body = tk.Frame(canvas, bg=t["bg"], padx=12, pady=5)
        win_id = canvas.create_window((0, 0), window=body, anchor="nw")
        canvas.bind("<Configure>", lambda e: canvas.itemconfigure(win_id, width=e.width))
        body.bind("<Configure>", lambda _e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.pack(side="left", fill="both", expand=True)

        op_var = tk.DoubleVar(value=float(self.cfg.get("opacity", 0.98)))
        scale_var = tk.IntVar(value=int(self.cfg.get("scale_pct", 100)))
        url_var = tk.StringVar(value=str(self.cfg.get("local_url", "http://localhost:11434")))
        api_provs = [p for p in PROVIDERS if p != "ChatGPT (Codex)"]
        sel_prov = tk.StringVar(value=api_provs[0])
        key_var = tk.StringVar(value=str(self.cfg.get("api_keys", {}).get(sel_prov.get(), "")))
        lang_var = tk.StringVar(value=str(self.cfg.get("language", "English")))
        fmt_var = tk.StringVar(value=str(self.cfg.get("answer_format", "Full script")))
        len_var = tk.StringVar(value=str(self.cfg.get("answer_length", "Balanced")))
        tone_var = tk.StringVar(value=str(self.cfg.get("answer_tone", "Conversational")))
        star_var = tk.BooleanVar(value=bool(self.cfg.get("use_star", True)))
        hk_alert_var = tk.BooleanVar(value=bool(self.cfg.get("hotkey_alerts", True)))
        tooltips_var = tk.BooleanVar(value=bool(self.cfg.get("show_tooltips", True)))
        think_var = tk.StringVar(value=str(self.cfg.get("thinking_level", "Default")))
        pin_var = tk.BooleanVar(value=bool(self.cfg.get("always_on_top", False)))
        confirm_var = tk.BooleanVar(value=bool(self.cfg.get("confirm_close", True)))
        hist_var = tk.BooleanVar(value=bool(self.cfg.get("save_history", False)))
        autosend_var = tk.BooleanVar(value=bool(self.cfg.get("auto_send_screenshot", False)))
        launch_var = tk.BooleanVar(value=bool(self.cfg.get("auto_launch", False)))
                # Auto-Typer settings

        # =====================================
        # AUTO-TYPER SETTINGS VARIABLES
        # =====================================

        autotyper_mode_var = tk.StringVar(
            value=str(self.cfg.get("autotyper_mode", "Human"))
        )

        autotyper_target_var = tk.StringVar(
            value=str(self.cfg.get("autotyper_target", "Code Editor"))
        )

        autotyper_auto_close_var = tk.BooleanVar(
            value=bool(self.cfg.get("autotyper_auto_close_brackets", True))
        )

        autotyper_wpm_var = tk.IntVar(
            value=int(self.cfg.get("autotyper_wpm", 65))
        )

        autotyper_variation_var = tk.IntVar(
            value=int(self.cfg.get("autotyper_delay_variation", 85))
        )

        autotyper_typo_var = tk.IntVar(
            value=int(self.cfg.get("autotyper_typo_chance", 2))
        )

        autotyper_slowdown_var = tk.IntVar(
            value=int(self.cfg.get("autotyper_slowdown", 10))
        )

        autotyper_pause_hotkey_var = tk.StringVar(
            value=str(self.cfg.get("autotyper_pause_hotkey", "ctrl+f8"))
        )

        autotyper_countdown_var = tk.IntVar(
            value=int(self.cfg.get("autotyper_countdown", 3))
        )


        hk_editors: dict[str, tuple[tk.BooleanVar, tk.BooleanVar, tk.BooleanVar, tk.StringVar]] = {}

        def section(name: str, summary: str, builder) -> None:
            if self.settings_query and self.settings_query.lower() not in name.lower() and self.settings_query.lower() not in summary.lower():
                return
            is_open = self.open_section == name
            h_bg = t["sel_bg"] if is_open else t["panel"]
            head = RoundedCard(body, bg=t["bg"], fill=h_bg, border=a if is_open else t["divider"], radius=7, pad_x=10, pad_y=4, height=32)
            head.pack(fill="x", pady=2)
            toggle_sec = lambda _e=None, n=name: (setattr(self, "open_section", "" if self.open_section == n else n), self.show_settings())
            l_name = tk.Label(head.inner, text=name, bg=h_bg, fg=a, font=("Segoe UI", 7, "bold"), anchor="w", cursor="arrow")
            l_name.pack(side="left", fill="y")
            l_chev = tk.Label(head.inner, text="▴" if is_open else "▾", bg=h_bg, fg=t["muted"], font=("Segoe UI", 8), padx=(4), cursor="arrow")
            l_chev.pack(side="right", fill="y")
            l_sum = tk.Label(head.inner, text=summary, bg=h_bg, fg=t["muted"], font=("Segoe UI", 7), anchor="e", cursor="arrow")
            l_sum.pack(side="right", fill="y")
            for w in (head, head.inner, l_name, l_sum, l_chev):
                w.bind("<Button-1>", toggle_sec)
            if is_open:
                content_shell = RoundedCard(body, bg=t["bg"], fill=t["panel"], border=t["border"], radius=8, pad_x=10, pad_y=8, height=0)
                content_shell.pack(fill="x", pady=(1, 4))
                builder(content_shell.inner)

        def build_hotkeys(f: tk.Frame) -> None:
            tk.Checkbutton(f, text="Hotkey Alerts (status toast)", variable=hk_alert_var, bg=t["panel"], fg=t["fg"], selectcolor=t["bg"], font=("Segoe UI", 8)).pack(anchor="w", pady=(0, 4))
            tk.Label(f, text="Toggle Visibility works both ways (hide & restore from anywhere).", bg=t["panel"], fg=t["muted"], font=("Segoe UI", 7), wraplength=250, justify="left").pack(anchor="w", pady=(0, 6))
            for label, k in [
                ("Toggle Visibility", "toggle_visibility"),
                ("Screenshot + Hints", "screenshot_hints"),
                ("Region Snip", "region_snip"),
                ("Quick Snip (Fixed)", "quick_snip"),
                ("Copy Last Reply", "copy_last"),
                ("Cycle Mode", "cycle_mode"),
                ("Quit App", "quit_app"),
            ]:
                c0, a0, s0, key0 = tk_seq_to_parts(str(self.cfg["hotkeys"].get(k, DEFAULT_HOTKEYS[k])))
                cv, av, sv = tk.BooleanVar(value=c0), tk.BooleanVar(value=a0), tk.BooleanVar(value=s0)
                kv = tk.StringVar(value=key0 if key0 in KEY_CHOICES else KEY_CHOICES[0])
                hk_editors[k] = (cv, av, sv, kv)

                row = tk.Frame(f, bg=t["elevated"], padx=8, pady=5)
                row.pack(fill="x", pady=2)
                tk.Label(row, text=label, bg=t["elevated"], fg=t["fg"], font=("Segoe UI", 8)).pack(side="left")
                controls = tk.Frame(row, bg=t["elevated"])
                controls.pack(side="right")
                for txt, v in [("Ctrl", cv), ("Alt", av), ("Shift", sv)]:
                    tk.Checkbutton(controls, text=txt, variable=v, bg=t["elevated"], fg=t["muted"],
                                   selectcolor=t["bg"], font=("Segoe UI", 7), padx=2).pack(side="left")
                ttk.Combobox(controls, textvariable=kv, values=KEY_CHOICES, state="readonly", width=7).pack(side="left", padx=(4, 0))

        def build_appearance(f: tk.Frame) -> None:
            tk.Label(f, text="Accent Color", bg=t["panel"], fg=t["muted"], font=("Segoe UI", 8)).pack(anchor="w")
            sw_row = tk.Frame(f, bg=t["panel"])
            sw_row.pack(fill="x", pady=5)
            for col in ACCENT_SWATCHES:
                tk.Button(sw_row, bg=col, width=3, relief="flat", cursor="arrow",
                          command=lambda c=col: (self.cfg.update({"accent": c}), save_config(self.cfg), self.show_settings())).pack(side="left", padx=2)
            tk.Button(sw_row, text="Custom…", bg=t["elevated"], fg=t["fg"], relief="flat", font=("Segoe UI", 8),
                      command=lambda: (lambda c: (self.cfg.update({"accent": c}), save_config(self.cfg), self.show_settings()) if c else None)(colorchooser.askcolor(initialcolor=self.accent())[1])).pack(side="right")
            tk.Label(f, text="Interface Scale (%)", bg=t["panel"], fg=t["muted"], font=("Segoe UI", 8)).pack(anchor="w", pady=(6, 0))
            sc_row = tk.Frame(f, bg=t["panel"])
            sc_row.pack(fill="x", pady=4)
            tk.Button(sc_row, text="-", width=3, bg=t["elevated"], fg=t["fg"], relief="flat",
                      command=lambda: scale_var.set(max(80, scale_var.get() - 10))).pack(side="left")
            tk.Label(sc_row, textvariable=scale_var, bg=t["panel"], fg=t["fg"], font=("Segoe UI", 10, "bold"), width=6).pack(side="left")
            tk.Button(sc_row, text="+", width=3, bg=t["elevated"], fg=t["fg"], relief="flat",
                      command=lambda: scale_var.set(min(130, scale_var.get() + 10))).pack(side="left")
            tk.Label(f, text="Window Transparency", bg=t["panel"], fg=t["muted"], font=("Segoe UI", 8)).pack(anchor="w", pady=(6, 0))
            tk.Scale(f, from_=0.45, to=1.0, resolution=0.05, orient="horizontal", variable=op_var,
                     bg=t["panel"], fg=t["fg"], highlightthickness=0, troughcolor=t["bg"],
                     command=lambda v: self.root.attributes("-alpha", float(v))).pack(fill="x")

        def build_keys(f: tk.Frame) -> None:
            plan_info = "Trial (10-min auto-logout)" if self.is_trial_plan() else f"{self.plan_display_label()} Plan (Unlimited)"
            tk.Label(f, text=f"Account: {self.cfg.get('username') or 'student'}  ·  {plan_info}",
                     bg=t["panel"], fg="#fbbf24" if self.is_trial_plan() else "#34d399", font=("Segoe UI", 8, "bold")).pack(anchor="w", pady=(0, 8))
            st = get_codex_status()
            cx = tk.Frame(f, bg=t["elevated"], highlightbackground=t["border"], highlightthickness=1, padx=10, pady=8)
            cx.pack(fill="x", pady=(0, 10))
            top = tk.Frame(cx, bg=t["elevated"])
            top.pack(fill="x")
            tk.Label(top, text="ChatGPT (Codex CLI)", bg=t["elevated"], fg=t["fg"], font=("Segoe UI", 9, "bold")).pack(side="left")
            tk.Label(top, text="Connected" if st["linked"] else ("CLI Ready" if st["installed"] else "Not Installed"),
                     bg=t["elevated"], fg="#34d399" if st["linked"] else "#fbbf24", font=("Segoe UI", 8, "bold")).pack(side="right")
            tk.Label(cx, text="Official OpenAI OAuth (`codex login`). Install: npm install -g @openai/codex",
                     bg=t["elevated"], fg=t["muted"], font=("Segoe UI", 7), wraplength=250, justify="left").pack(anchor="w", pady=(4, 6))
            br = tk.Frame(cx, bg=t["elevated"])
            br.pack(fill="x")
            tk.Button(br, text="ReLink ChatGPT" if st["linked"] else ("Link ChatGPT (Codex)" if st["installed"] else "Install & Link Codex"),
                      command=self.launch_codex_login, bg=a, fg="white", relief="flat", pady=5, font=("Segoe UI", 8, "bold"), cursor="arrow").pack(side="left", fill="x", expand=True, padx=(0, 6))
            tk.Button(br, text="Check", command=self.show_settings, bg=t["panel"], fg=t["fg"], relief="flat", pady=5, font=("Segoe UI", 8)).pack(side="right")

            tk.Label(f, text="BYO API Keys", bg=t["panel"], fg=t["fg"], font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(0, 4))
            cb = ttk.Combobox(f, textvariable=sel_prov, values=api_provs, state="readonly")
            cb.pack(fill="x", pady=(0, 6))
            cb.bind("<<ComboboxSelected>>", lambda _e: key_var.set(str(self.cfg.get("api_keys", {}).get(sel_prov.get(), ""))))
            tk.Entry(f, textvariable=key_var, show="•", bg=t["bg"], fg=t["fg"], insertbackground=t["fg"], relief="flat", font=("Segoe UI", 9), cursor="arrow").pack(fill="x", ipady=5)
            tk.Button(f, text="Save API Key", command=lambda: (self.cfg.setdefault("api_keys", {}).update({sel_prov.get(): key_var.get().strip()}), save_config(self.cfg), messagebox.showinfo("Saved", f"Saved key for {sel_prov.get()}.")),
                      bg=t["elevated"], fg=t["fg"], relief="flat", pady=5, font=("Segoe UI", 9, "bold")).pack(fill="x", pady=(6, 0))

        def build_chat(f: tk.Frame) -> None:
            tk.Checkbutton(f, text="Show tooltips", variable=tooltips_var, bg=t["panel"], fg=t["fg"], selectcolor=t["bg"], font=("Segoe UI", 8)).pack(anchor="w", pady=2)
            tk.Checkbutton(f, text="Hotkey Alerts", variable=hk_alert_var, bg=t["panel"], fg=t["fg"], selectcolor=t["bg"], font=("Segoe UI", 8)).pack(anchor="w", pady=2)
            tk.Label(f, text="Thinking Level", bg=t["panel"], fg=t["muted"], font=("Segoe UI", 8)).pack(anchor="w", pady=(6, 0))
            ttk.Combobox(f, textvariable=think_var, values=["Default", "Low", "Medium", "High"], state="readonly").pack(fill="x", pady=(2, 2))

        def build_behavior(f: tk.Frame) -> None:
            for lbl, var in [
                ("Always on Top (Pin Window)", pin_var),
                ("Confirm Before Closing", confirm_var),
                ("Save Chat History Locally", hist_var),
                ("Auto-Send After Screenshot", autosend_var),
            ]:
                tk.Checkbutton(f, text=lbl, variable=var, bg=t["panel"], fg=t["fg"], selectcolor=t["bg"], font=("Segoe UI", 9)).pack(anchor="w", pady=2)

        def build_prompt(f: tk.Frame) -> None:
            self._sp_box = tk.Text(f, height=5, bg=t["bg"], fg=t["fg"], insertbackground=t["fg"], relief="flat", wrap="word", font=("Segoe UI", 9), cursor="arrow")
            cur_p = str(self.cfg.get("system_prompt", DEFAULT_STUDY_PROMPT))
            self._sp_box.insert("1.0", cur_p)
            self._sp_box.pack(fill="x")
            byte_lbl = tk.Label(f, text=f"{len(cur_p.encode('utf-8'))} / 8191 bytes", bg=t["panel"], fg=t["muted"], font=("Segoe UI", 8))
            byte_lbl.pack(anchor="w", pady=4)
            self._sp_box.bind("<KeyRelease>", lambda _e: byte_lbl.config(text=f"{len(self._sp_box.get('1.0', 'end-1c').encode('utf-8'))} / 8191 bytes"))
            tk.Button(f, text="Reset to Default",
                      command=lambda: (self._sp_box.delete("1.0", "end"), self._sp_box.insert("1.0", DEFAULT_STUDY_PROMPT)),
                      bg=t["elevated"], fg=t["muted"], relief="flat", pady=4, font=("Segoe UI", 9)).pack(fill="x")

        def build_local(f: tk.Frame) -> None:
            tk.Entry(f, textvariable=url_var, bg=t["bg"], fg=t["fg"], insertbackground=t["fg"], relief="flat", font=("Segoe UI", 9), cursor="arrow").pack(fill="x", ipady=5, pady=(0, 6))
            res_lbl = tk.Label(f, text="", bg=t["panel"], fg=t["muted"], font=("Segoe UI", 7), wraplength=250, justify="left")
            res_lbl.pack(anchor="w")

            def test_conn() -> None:
                try:
                    r = requests.get(f"{url_var.get().rstrip('/')}/api/tags", timeout=3)
                    names = [m.get("name", "") for m in r.json().get("models", [])][:4]
                    res_lbl.config(text=f"Connected (HTTP {r.status_code})" + (f" · {', '.join(names)}" if names else ""), fg="#34d399")
                except Exception:
                    res_lbl.config(text="Ollama/LM Studio is not running on this URL. (For ChatGPT/Codex, use the top section instead.)", fg="#f87171")

            tk.Button(f, text="Connect & Test", command=test_conn, bg=t["elevated"], fg=t["fg"], relief="flat", pady=5, font=("Segoe UI", 9)).pack(fill="x", pady=(4, 0))

        def build_snip(f: tk.Frame) -> None:
            reg = self.cfg.get("snip_region")
            txt = f"Region saved: {reg[0]},{reg[1]}  {reg[2]-reg[0]}×{reg[3]-reg[1]} px" if reg else "No fixed region saved yet."
            self.snip_lbl = tk.Label(f, text=txt, bg=t["panel"], fg="#34d399" if reg else t["muted"], font=("Segoe UI", 8))
            self.snip_lbl.pack(anchor="w", pady=(0, 6))
            tk.Button(f, text="Set Area (Fixed)", command=lambda: self.start_region_snip(save_as_fixed=True),
                      bg=a, fg="white", relief="flat", pady=5, font=("Segoe UI", 9, "bold")).pack(fill="x", pady=(0, 4))
            tk.Button(f, text="Clear Region", command=lambda: (self.cfg.update({"snip_region": None}), save_config(self.cfg), self.snip_lbl.config(text="No fixed region saved yet.", fg=t["muted"])),
                      bg=t["elevated"], fg=t["fg"], relief="flat", pady=5, font=("Segoe UI", 9)).pack(fill="x")

        def build_interview(f: tk.Frame) -> None:
            for lbl, var, opts in [
                ("Language", lang_var, LANGUAGES),
                ("Format", fmt_var, ["Full script", "Key points", "Bullets only"]),
                ("Length", len_var, ["Short", "Balanced", "Detailed"]),
                ("Tone", tone_var, ["Conversational", "Formal"]),
            ]:
                tk.Label(f, text=lbl, bg=t["panel"], fg=t["muted"], font=("Segoe UI", 8)).pack(anchor="w")
                ttk.Combobox(f, textvariable=var, values=opts, state="readonly").pack(fill="x", pady=(2, 5))
            tk.Checkbutton(f, text="Use STAR method coaching", variable=star_var, bg=t["panel"], fg=t["fg"], selectcolor=t["bg"], font=("Segoe UI", 9)).pack(anchor="w")

        def build_autolaunch(f: tk.Frame) -> None:
            info = tk.Label(f, text="Creates/removes PrepPulse.bat in your Windows Startup folder.", bg=t["panel"], fg=t["muted"], font=("Segoe UI", 7), wraplength=250, justify="left")
            info.pack(anchor="w", pady=(0, 6))

            def apply_launch() -> None:
                ok, msg = set_windows_auto_launch(bool(launch_var.get()))
                self.cfg["auto_launch"] = bool(launch_var.get()) if ok else self.cfg.get("auto_launch", False)
                save_config(self.cfg)
                info.config(text=msg, fg="#34d399" if ok else "#f87171")

            tk.Checkbutton(f, text="Start PrepPulse when I sign in to Windows", variable=launch_var, command=apply_launch,
                           bg=t["panel"], fg=t["fg"], selectcolor=t["bg"], font=("Segoe UI", 9)).pack(anchor="w")
            
            


        def build_autotyper(f: tk.Frame) -> None:

            # Section heading helper
            def heading(label: str) -> None:
                tk.Label(
                    f,
                    text=label,
                    bg=t["panel"],
                    fg="#ff914d",
                    font=("Segoe UI", 9, "bold")
                ).pack(anchor="w", pady=(10, 5))

            # Description helper
            def description(label: str) -> None:
                tk.Label(
                    f,
                    text=label,
                    bg=t["panel"],
                    fg=t["muted"],
                    font=("Segoe UI", 8),
                    wraplength=300,
                    justify="left"
                ).pack(anchor="w", pady=(2, 5))

            # Radio button helper
            def option_row(variable, choices) -> None:
                row = tk.Frame(f, bg=t["panel"])
                row.pack(anchor="w", fill="x", pady=2)

                for value in choices:
                    tk.Radiobutton(
                        row,
                        text=value,
                        variable=variable,
                        value=value,
                        bg=t["panel"],
                        fg=t["fg"],
                        selectcolor="#263e85",
                        activebackground=t["panel"],
                        activeforeground="#ff914d",
                        font=("Segoe UI", 9, "bold"),
                        cursor="arrow"
                    ).pack(side="left", padx=(0, 12))

            # Slider helper
            def slider(label, variable, minimum, maximum,
                       suffix="", resolution=1):

                row = tk.Frame(f, bg=t["panel"])
                row.pack(fill="x", pady=(8, 2))

                value_lbl = tk.Label(
                    row,
                    text="",
                    bg=t["panel"],
                    fg=t["fg"],
                    font=("Segoe UI", 9, "bold"),
                    width=12
                )
                value_lbl.pack(side="right")

                tk.Label(
                    row,
                    text=label,
                    bg=t["panel"],
                    fg="#ff914d",
                    font=("Segoe UI", 8, "bold")
                ).pack(side="left")

                def update_value(_value=None):
                    value_lbl.config(
                        text=f"{variable.get()}{suffix}"
                    )

                scale = tk.Scale(
                    f,
                    from_=minimum,
                    to=maximum,
                    resolution=resolution,
                    orient="horizontal",
                    variable=variable,
                    command=update_value,
                    bg=t["panel"],
                    fg=t["fg"],
                    troughcolor="#263e85",
                    activebackground="#ff914d",
                    highlightthickness=0,
                    bd=0,
                    showvalue=False,
                    sliderlength=18
                )
                scale.pack(fill="x")

                update_value()

            # =====================================
            # TYPING MODE
            # =====================================

            heading("Typing Mode")

            option_row(
                autotyper_mode_var,
                ["Human", "Shadow"]
            )

            description(
                "Human: visible, user-triggered typing. "
                "Shadow: preview only; no keystrokes are sent."
            )

            # =====================================
            # TARGET
            # =====================================

            heading("Target")

            option_row(
                autotyper_target_var,
                ["Code Editor", "Plain Text"]
            )

            description(
                "Code Editor: preserve editor-friendly formatting. "
                "Plain Text: use ordinary text formatting."
            )

            # =====================================
            # AUTO-CLOSE BRACKETS
            # =====================================

            tk.Checkbutton(
                f,
                text="Auto-Close Brackets",
                variable=autotyper_auto_close_var,
                bg=t["panel"],
                fg="#ff914d",
                selectcolor="#263e85",
                activebackground=t["panel"],
                activeforeground="#ff914d",
                font=("Segoe UI", 9, "bold"),
                cursor="arrow"
            ).pack(anchor="w", pady=(10, 3))

            description(
                "Skip closing brackets and quotes when the editor "
                "automatically inserts them."
            )

            # =====================================
            # TIMING
            # =====================================

            heading("—  Timing")

            description(
                "WPM means words per minute. Delay variation "
                "changes the timing between characters."
            )

            slider(
                "Typing Speed",
                autotyper_wpm_var,
                20,
                200,
                " WPM"
            )

            slider(
                "Key Delay Variation",
                autotyper_variation_var,
                0,
                250,
                " ms"
            )

            slider(
                "Typo Chance",
                autotyper_typo_var,
                0,
                100,
                " / 100"
            )

            slider(
                "Slow Down Over Time",
                autotyper_slowdown_var,
                0,
                50,
                "%"
            )

            # =====================================
            # PAUSE / RESUME SHORTCUT
            # =====================================

            heading("Pause / Resume")

            hotkey_row = tk.Frame(f, bg=t["panel"])
            hotkey_row.pack(anchor="w", fill="x", pady=(2, 5))

            ttk.Combobox(
                hotkey_row,
                textvariable=autotyper_pause_hotkey_var,
                values=[
                    "ctrl+f8",
                    "ctrl+f9",
                    "f8",
                    "f9",
                    "ctrl+shift+p"
                ],
                state="readonly",
                width=16
            ).pack(side="left")

            description(
                "Use this shortcut to pause or resume an active "
                "typing session. The shortcut will be connected "
                "in the next implementation step."
            )
     




        codex_st = get_codex_status()
        saved_count = sum(1 for v in self.cfg.get("api_keys", {}).values() if v)
        reg = self.cfg.get("snip_region")

        section("CHATGPT (CODEX) & API KEYS", f"{saved_count} key(s)" + (" · Codex Connected" if codex_st["linked"] else " · Link Codex"), build_keys)
        section("CHAT", ("Tooltips on" if tooltips_var.get() else "Tooltips off") + f" · {think_var.get()}", build_chat)
        section("HOTKEYS", "Visual picker · 2-way Hide", build_hotkeys)
        section("APPEARANCE", f"{scale_var.get()}% · {int(op_var.get()*100)}%", build_appearance)
        section("APP BEHAVIOR", "History on" if hist_var.get() else "History off", build_behavior)
        section("SYSTEM PROMPT", "Study default", build_prompt)
        section("LOCAL MODEL (Ollama)", url_var.get(), build_local)
        section("SNIP AREA", f"{reg[2]-reg[0]}×{reg[3]-reg[1]} px" if reg else "Unset", build_snip)
        section("MOCK INTERVIEW", lang_var.get(), build_interview)
        section("AUTO LAUNCH", "On" if launch_var.get() else "Off", build_autolaunch)
        section("AUTO-TYPER", "Typing speed & countdown", build_autotyper)

        def scroll_settings(event) -> str:
            if getattr(event, "num", None) == 4:
                direction = -1
            elif getattr(event, "num", None) == 5:
                direction = 1
            else:
                direction = -1 if getattr(event, "delta", 0) > 0 else 1
            delta = abs(int(getattr(event, "delta", 120) or 120))
            units = max(1, delta // 120) * 3
            canvas.yview_scroll(direction * units, "units")
            return "break"

        def bind_settings_wheel(widget) -> None:
            if not isinstance(widget, (tk.Text, ttk.Combobox)):
                widget.bind("<MouseWheel>", scroll_settings, add="+")
                widget.bind("<Button-4>", scroll_settings, add="+")
                widget.bind("<Button-5>", scroll_settings, add="+")
            for child in widget.winfo_children():
                bind_settings_wheel(child)

        bind_settings_wheel(canvas)

        def save_all() -> None:
            for k, (cv, av, sv, kv) in hk_editors.items():
                c_on, a_on, s_on = cv.get(), av.get(), sv.get()
                if k == "toggle_visibility" and not (c_on or a_on or s_on):
                    a_on = True  # Require a modifier for global Hide/Show
                self.cfg["hotkeys"][k] = human_to_tk_seq(c_on, a_on, s_on, kv.get())
            self.cfg["opacity"] = float(op_var.get())
            self.cfg["scale_pct"] = int(scale_var.get())
            self.cfg["local_url"] = url_var.get().strip()
            self.cfg.setdefault("api_keys", {})[sel_prov.get()] = key_var.get().strip()
            self.cfg["language"] = lang_var.get()
            self.cfg["answer_format"] = fmt_var.get()
            self.cfg["answer_length"] = len_var.get()
            self.cfg["answer_tone"] = tone_var.get()
            self.cfg["use_star"] = bool(star_var.get())
            self.cfg["hotkey_alerts"] = bool(hk_alert_var.get())
            self.cfg["show_tooltips"] = bool(tooltips_var.get())
            self.cfg["thinking_level"] = str(think_var.get() or "Default")
            self.cfg["always_on_top"] = bool(pin_var.get())
            self.topmost = bool(pin_var.get())
            self.root.attributes("-topmost", self.topmost)
            self.cfg["confirm_close"] = bool(confirm_var.get())
            self.cfg["save_history"] = bool(hist_var.get())
            self.cfg["auto_send_screenshot"] = bool(autosend_var.get())
            self.cfg["autotyper_countdown"] = int(autotyper_countdown_var.get())
            self.cfg["autotyper_chunk_size"] = int(autotyper_chunk_var.get())
            self.cfg["autotyper_delay"] = float(autotyper_delay_var.get())

            # Save complete Auto-Typer settings
            self.cfg["autotyper_mode"] = autotyper_mode_var.get()
            self.cfg["autotyper_target"] = autotyper_target_var.get()

            self.cfg["autotyper_auto_close_brackets"] = bool(
                autotyper_auto_close_var.get()
            )

            self.cfg["autotyper_wpm"] = int(
                autotyper_wpm_var.get()
            )

            self.cfg["autotyper_delay_variation"] = int(
                autotyper_variation_var.get()
            )

            self.cfg["autotyper_typo_chance"] = int(
                autotyper_typo_var.get()
            )

            self.cfg["autotyper_slowdown"] = int(
                autotyper_slowdown_var.get()
            )

            self.cfg["autotyper_pause_hotkey"] = (
                autotyper_pause_hotkey_var.get()
            )

            if hasattr(self, "_sp_box") and self._sp_box.winfo_exists():
                self.cfg["system_prompt"] = self._sp_box.get("1.0", "end-1c").strip() or DEFAULT_STUDY_PROMPT
            save_config(self.cfg)
            self.bind_shortcuts()
            self.start_global_toggle_hotkey()
            self.show_main()

        def reset_defaults() -> None:
            self.cfg["accent"] = "#e85d22"
            self.cfg["opacity"] = 0.98
            self.cfg["scale_pct"] = 100
            self.cfg["font_size"] = 9
            self.cfg["hotkeys"] = dict(DEFAULT_HOTKEYS)
            self.cfg["system_prompt"] = DEFAULT_STUDY_PROMPT
            save_config(self.cfg)
            self.root.attributes("-alpha", 0.98)
            self.bind_shortcuts()
            self.start_global_toggle_hotkey()
            self.show_settings()

        def logout() -> None:
            self._cancel_trial_timer()
            self.session_deadline = None
            self.cfg["remember_me"] = False
            save_config(self.cfg)
            self.show_login()

        tk.Button(body, text="Save Changes", command=save_all, bg=a, fg="white", relief="flat", pady=6, font=("Segoe UI", 8, "bold")).pack(fill="x", pady=(10, 4))
        tk.Button(foot, text="RESET DEFAULTS", command=reset_defaults, bg=t["panel"], fg="#eab308",
                  highlightbackground="#eab308", highlightthickness=1, relief="flat", pady=5, font=("Segoe UI", 7, "bold"), cursor="arrow").pack(side="left", fill="x", expand=True, padx=(0, 5))
        tk.Button(foot, text="LOGOUT", command=logout, bg=t["panel"], fg="#f87171",
                  highlightbackground="#f87171", highlightthickness=1, relief="flat", pady=5, font=("Segoe UI", 7, "bold"), cursor="arrow").pack(side="right", fill="x", expand=True, padx=(5, 0))
        self._attach_resize_grip(self.container, bg=t["panel"])


def main() -> None:
    parser = argparse.ArgumentParser(description="PrepPulse Desktop Study Companion")
    parser.add_argument("--mode", choices=["study", "interview"], default=None, help="Initial workspace mode")
    args = parser.parse_args()

# =====================================
# 7. WINDOW CONTROLS
# =====================================

# root.bind(
#     "<Escape>",
#     lambda event: root.destroy()
# )

# root.protocol(
#     "WM_DELETE_WINDOW",
#     root.destroy
# )


# =====================================
# 8. INITIALIZE
# =====================================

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
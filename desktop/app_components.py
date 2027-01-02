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
import ctypes
import sys
from ctypes import wintypes



# ============================================================
# Shared application configuration and constants
# These definitions were originally in main.py and are shared
# by the desktop feature mixins. Keep them here so `from
# app_components import *` exposes them to each feature module.
# ============================================================

PROVIDERS = list(DEFAULT_MODELS.keys())
LANGUAGES = [
    "English", "Detect English or Hindi", "Hindi", "Hinglish",
    "Spanish", "French", "German", "Portuguese",
    "Arabic", "Chinese (Mandarin)", "Japanese", "Russian",
]
ACCENT_SWATCHES = [
    "#e85d22", "#3b82f6", "#10b981", "#a855f7",
    "#eab308", "#ec4899", "#06b6d4",
]
KEY_CHOICES = ["/", "W", "X", "Q", "C", "V", "H", "S", "Tab", "BackSpace", "Space"] + [
    chr(c) for c in range(65, 91) if chr(c) not in "WXQCVHS"
]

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

# Win32 RegisterHotKey constants (global show/hide shortcut).
MOD_ALT = 0x0001
MOD_CONTROL = 0x0002
MOD_SHIFT = 0x0004
WM_HOTKEY = 0x0312
VK_MAP = {
    "/": 0xBF,
    "slash": 0xBF,
    "Tab": 0x09,
    "BackSpace": 0x08,
    "Space": 0x20,
}

# Audit log location.
LOG_DIR = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "StealthCardLab"
LOG_DIR.mkdir(parents=True, exist_ok=True)
LOG_FILE = LOG_DIR / "audit.log"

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


def audit(message):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"[{timestamp}] {message}\n")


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

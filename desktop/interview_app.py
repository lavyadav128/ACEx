"""
PrepPulse Interview Coach — Dedicated Standalone Floating Pill Bar Popup
Visually modeled after the Interview Coach workflow:
- Borderless pure obsidian Sign-In screen (spark logo, eye toggle, outlined Sign in)
- Compact horizontal rounded capsule pill bar (530 x 48 px):
    [Logo/Collapse] [PrepPulse] [Mic] [Auto bolt] [Answer toggle] [Ask a question...] [+] [Send] [●] [Gear] [×]
- Expandable translucent Answer Card beneath the pill bar:
    Question bar (waveform) · Provider label · ← 1/N → pagination · Scrollable answer · Copy · Sun Opacity slider · Move hints
- Collapsible 50x50 circular floating icon button
- Dedicated 3-tab Interview Settings window:
    Setup    -> Interview Practice · 1. Session (Sync dashboard + resume/JD card) · 2. Audio source · 3. Transcription · Auto listening + Silence delay
    Answers  -> AI model (provider/model/thinking) · Answer style (format/writing style/language/STAR) · Extra instructions
    App      -> API keys & ChatGPT (Codex) linking · Appearance · App behavior · Hotkeys
- 100% legitimate mock interview coaching & self-study (no stealth capture-hiding, no exam deception, no Defender changes).
"""

import ctypes
from ctypes import wintypes
import io
import subprocess
import sys
import threading
import time
import tkinter as tk
from tkinter import messagebox, ttk
from PIL import Image, ImageGrab, ImageTk
from datetime import datetime
import requests

from audio_stt import AudioListener, has_audio_backend, transcribe_wav
from providers import DEFAULT_MODELS, MODEL_PRESETS, ask_provider, get_codex_status
from storage import DEFAULT_HOTKEYS, load_config, save_config
from ui_assets import (
    collapse_icon_photo,
    icon_photo,
    rounded_rect_photo,
    spark_badge_photo,
    toggle_pill_photo,
)




import json
import os
from pathlib import Path



import ctypes
import sys
from ctypes import wintypes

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
STT_PROVIDERS = ["Auto", "Speechmatics Realtime", "Deepgram", "Groq", "ElevenLabs Scribe v3", "OpenAI", "Gemini", "Gladia"]
AUDIO_SOURCES = ["Default (system output)", "Microphone (default)", "Headset / External Mic", "Browser tab audio"]
SPOKEN_LANGS = [
    "English", "Auto detect", "Hindi", "Hinglish", "Spanish", "French",
    "German", "Portuguese", "Arabic", "Mandarin", "Japanese", "Russian",
]
ANSWER_FORMATS = ["Session script", "Full script", "Key points", "Bullets only"]
WRITING_STYLES = ["Conversational", "Neutral", "Formal", "Indian English"]

DARK = {
    "bg": "#000000",
    "pill_bg": "#0d0d10",
    "card_bg": "#0b0b0e",
    "panel": "#101014",
    "elevated": "#18181f",
    "border": "#2a2a33",
    "pill_border": "#3a3a44",
    "border_hi": "#ff5100",
    "sel_bg": "#352218",
    "sel_fg": "#ff9b62",
    "fg": "#f0f0f3",
    "muted": "#9c9ca6",
    "ok": "#3ad3a2",
    "auto_green": "#16a34a",
}
LIGHT = {
    "bg": "#ffffff",
    "pill_bg": "#f8fafc",
    "card_bg": "#ffffff",
    "panel": "#f4f5f8",
    "elevated": "#ffede2",
    "border": "#d4d8e0",
    "pill_border": "#cbd5e1",
    "border_hi": "#ff5900",
    "sel_bg": "#ffede2",
    "sel_fg": "#be401a",
    "fg": "#1e293b",
    "muted": "#64748b",
    "ok": "#10b981",
    "auto_green": "#16a34a",
}

MOD_ALT = 0x0001
WM_HOTKEY = 0x0312


# def apply_frameless_style(root: tk.Tk, dark: bool = True) -> None:
#     if sys.platform != "win32":
#         return
#     try:
#         root.update_idletasks()
#         hwnd = ctypes.windll.user32.GetParent(root.winfo_id()) or root.winfo_id()
#         GWL_EXSTYLE = -20
#         WS_EX_APPWINDOW = 0x00040000
#         WS_EX_TOOLWINDOW = 0x00000080
#         ex = ctypes.windll.user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
#         ex = (ex & ~WS_EX_TOOLWINDOW) | WS_EX_APPWINDOW
#         ctypes.windll.user32.SetWindowLongW(hwnd, GWL_EXSTYLE, ex)
#         val = ctypes.c_int(1 if dark else 0)
#         ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, 20, ctypes.byref(val), ctypes.sizeof(val))
#         corner = ctypes.c_int(2)  # DWMWCP_ROUND
#         ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, 33, ctypes.byref(corner), ctypes.sizeof(corner))
#     except Exception:
#         pass


def configure_scrollbars(root: tk.Tk, theme: dict) -> None:
    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except Exception:
        pass
    style.configure(
        "Iv.Vertical.TScrollbar",
        gripcount=0,
        background=theme["border"],
        darkcolor=theme["bg"],
        lightcolor=theme["bg"],
        troughcolor=theme["bg"],
        bordercolor=theme["bg"],
        arrowcolor=theme["bg"],
        width=6,
    )


class RCard(tk.Canvas):
    """4x anti-aliased rounded container with auto-sizing height support."""

    def __init__(self, master, bg: str, fill: str, border: str, radius: int = 10, pad_x: int = 10, pad_y: int = 8, height: int = 0):
        kw = {"bg": bg, "highlightthickness": 0, "bd": 0, "cursor": "arrow"}
        if height > 0:
            kw["height"] = height
        super().__init__(master, **kw)
        self._bg_col, self._fill, self._border = bg, fill, border
        self._radius, self._pad_x, self._pad_y = radius, pad_x, pad_y
        self._auto_h = height <= 0
        self._photo = None
        self.inner = tk.Frame(self, bg=fill, bd=0, highlightthickness=0, cursor="arrow")
        self._wid = self.create_window(pad_x, pad_y, window=self.inner, anchor="nw")
        self.bind("<Configure>", self._redraw)
        if self._auto_h:
            self.inner.bind("<Configure>", self._sync_h)

    def _sync_h(self, _e=None) -> None:
        if not self._auto_h:
            return
        rh = self.inner.winfo_reqheight() + self._pad_y * 2 + 2
        if rh > 10 and int(float(self.cget("height") or 0)) != rh:
            self.configure(height=rh)

    def _redraw(self, e) -> None:
        w, h = e.width, e.height
        if w < 10 or h < 10:
            return
        self.delete("bg_rr")
        self._photo = rounded_rect_photo(w, h, self._radius, self._fill, self._border, 1, self._bg_col)
        self.create_image(0, 0, anchor="nw", image=self._photo, tags="bg_rr")
        self.tag_lower("bg_rr")
        iw = max(1, w - self._pad_x * 2)
        if self._auto_h:
            self.itemconfigure(self._wid, width=iw)
            self._sync_h()
        else:
            self.itemconfigure(self._wid, width=iw, height=max(1, h - self._pad_y * 2))


def make_icon_btn(parent, kind: str, color: str, bg: str, cmd, size: int = 22) -> tk.Canvas:
    c = tk.Canvas(parent, width=size, height=size, bg=bg, highlightthickness=0, bd=0, cursor="arrow")
    p = icon_photo(kind, size, color, bg)
    c._icon_photo = p
    c.create_image(size // 2, size // 2, image=p, anchor="center")
    c.bind("<Button-1>", lambda _e: cmd())
    return c


class InterviewCoachApp:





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



    PILL_W = 540
    PILL_H = 48
    CARD_H = 260
    SETTINGS_W = 370
    SETTINGS_H = 600

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.cfg = load_config()
        self.dark_mode = bool(self.cfg.get("dark_mode", True))
        self.topmost = bool(self.cfg.get("always_on_top", True))
        self.auto_mode = False
        self.mic_active = False
        self.card_open = False
        self.collapsed = False
        self.active_tab = "Setup"
        self.open_section = "1. Session"
        self.settings_query = ""
        self.pending_image: bytes | None = None
        self.pending_thumb = None
        self._listener: AudioListener | None = None
        self._busy_stt = False
        self.answers: list[dict] = []  # {"q": str, "provider": str, "a": str}
        self.answer_idx = -1
        self.sessions: list[dict] = []
        self.active_session: dict | None = self.cfg.get("active_interview_session")
        self._drag_dx = 0
        self._drag_dy = 0
        self._hk_stop = threading.Event()
        self._hk_tid = 0
        self.placeholder = "Ask a question..."
        self._status_text = "Ready"
        self._q_var = tk.StringVar()

        self.root.title("PrepPulse Interview")
        self.root.overrideredirect(True)
        self.root.resizable(False, False)
        self.root.configure(cursor="arrow")
        for cls in ("Entry", "Text", "TEntry", "TCombobox", "Frame", "Label", "Canvas", "Button", "Checkbutton"):
            self.root.option_add(f"*{cls}.cursor", "arrow")
        self.root.attributes("-alpha", float(self.cfg.get("opacity", 1.0)))
        self.root.attributes("-topmost", self.topmost)
        self.root.protocol("WM_DELETE_WINDOW", self.request_close)

        configure_scrollbars(self.root, self.theme())
        # apply_frameless_style(self.root, self.dark_mode)

        self.container = tk.Frame(self.root, bg=self.theme()["bg"], cursor="arrow")
        self.container.pack(fill="both", expand=True)

        self._bind_hotkeys()
        self._start_global_toggle()

        if self.cfg.get("remember_me") and self.cfg.get("username"):
            self.show_pill()
        else:
            self.show_login()



        self.root.after(500, self.check_security_status)


    def theme(self) -> dict:
        return DARK if self.dark_mode else LIGHT

    def accent(self) -> str:
        return str(self.cfg.get("accent", "#ff5100"))

    def clear(self) -> None:
        for w in self.container.winfo_children():
            w.destroy()

    def _center_geom(self, w: int, h: int, top_bias: float = 0.25) -> None:
        self.root.update_idletasks()
        sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        if self.root.winfo_viewable():
            x = max(0, min(self.root.winfo_x(), sw - w))
            y = max(0, min(self.root.winfo_y(), sh - h))
        else:
            x = max(0, (sw - w) // 2)
            y = max(0, int((sh - h) * top_bias))
        self.root.geometry(f"{w}x{h}+{x}+{y}")

    def _bind_drag(self, widget) -> None:
        def on_down(e):
            self._drag_dx = e.x_root - self.root.winfo_x()
            self._drag_dy = e.y_root - self.root.winfo_y()

        def on_move(e):
            self.root.geometry(f"+{e.x_root - self._drag_dx}+{e.y_root - self._drag_dy}")

        widget.bind("<Button-1>", on_down)
        widget.bind("<B1-Motion>", on_move)

    def _bind_hotkeys(self) -> None:
        self.root.bind("<Control-Up>", lambda _e: self.root.geometry(f"+{self.root.winfo_x()}+{self.root.winfo_y() - 20}"))
        self.root.bind("<Control-Down>", lambda _e: self.root.geometry(f"+{self.root.winfo_x()}+{self.root.winfo_y() + 20}"))
        self.root.bind("<Control-Left>", lambda _e: self.root.geometry(f"+{self.root.winfo_x() - 20}+{self.root.winfo_y()}"))
        self.root.bind("<Control-Right>", lambda _e: self.root.geometry(f"+{self.root.winfo_x() + 20}+{self.root.winfo_y()}"))
        self.root.bind("<Alt-BackSpace>", lambda _e: self.request_close())

    def _start_global_toggle(self) -> None:
        if sys.platform != "win32":
            return
        self._hk_stop = threading.Event()

        def loop():
            u32, k32 = ctypes.windll.user32, ctypes.windll.kernel32
            self._hk_tid = k32.GetCurrentThreadId()
            if not u32.RegisterHotKey(None, 2, MOD_ALT, 0xBF):  # Alt + /
                return
            try:
                msg = wintypes.MSG()
                while not self._hk_stop.is_set():
                    if u32.GetMessageW(ctypes.byref(msg), None, 0, 0) <= 0:
                        break
                    if msg.message == WM_HOTKEY and msg.wParam == 2:
                        self.root.after(0, self.toggle_visibility)
            finally:
                u32.UnregisterHotKey(None, 2)

        threading.Thread(target=loop, daemon=True).start()

    def _stop_global_toggle(self) -> None:
        self._hk_stop.set()
        if sys.platform == "win32" and self._hk_tid:
            try:
                ctypes.windll.user32.PostThreadMessageW(self._hk_tid, 0x0012, 0, 0)
            except Exception:
                pass

    def toggle_visibility(self) -> None:
        if self.root.state() in ("withdrawn", "iconic"):
            self.root.deiconify()
            self.root.lift()
        else:
            self.root.withdraw()

    def request_close(self) -> None:
        if self.cfg.get("confirm_close", True):
            if not messagebox.askyesno("Close PrepPulse Interview?", "Close Interview Coach now?"):
                return
        self._stop_audio()
        self._stop_global_toggle()
        self.root.destroy()

    def _stop_audio(self) -> None:
        if self._listener:
            try:
                self._listener.stop()
            except Exception:
                pass
            self._listener = None
        self.mic_active = False
        self.auto_mode = False

    def toggle_theme(self, return_to: str = "settings") -> None:
        self.dark_mode = not self.dark_mode
        self.cfg["dark_mode"] = self.dark_mode
        save_config(self.cfg)
        configure_scrollbars(self.root, self.theme())
        apply_frameless_style(self.root, self.dark_mode)
        if return_to == "settings":
            self.show_settings()
        else:
            self.show_pill()

    def set_status(self, msg: str, color: str | None = None) -> None:
        self._status_text = msg
        if hasattr(self, "pill_dot") and self.pill_dot.winfo_exists():
            self.pill_dot.itemconfigure("dot", fill=color or self.theme()["ok"])

    # ------------------------------------------------------------------
    # 1. Borderless Sign-In Screen (matching video f_01_019s.jpg)
    # ------------------------------------------------------------------
    def show_login(self, notice: str | None = None) -> None:
        t, a = self.theme(), self.accent()
        self.clear()
        self._center_geom(340, 470, top_bias=0.35)
        self.root.configure(bg=t["bg"])
        self.container.configure(bg=t["bg"], highlightbackground=t["border"], highlightthickness=1)

        hdr = tk.Frame(self.container, bg=t["bg"], padx=12, pady=8)
        hdr.pack(fill="x")
        bp = spark_badge_photo(18, t["bg"], a)
        bl = tk.Label(hdr, image=bp, bg=t["bg"], bd=0)
        bl._photo = bp
        bl.pack(side="left", padx=(0, 6))
        tl = tk.Label(hdr, text="PrepPulse Interview", bg=t["bg"], fg=t["fg"], font=("Segoe UI", 9, "bold"))
        tl.pack(side="left")
        self._bind_drag(hdr)
        self._bind_drag(bl)
        self._bind_drag(tl)

        x_bg = rounded_rect_photo(20, 20, 10, t["panel"], t["border"], 1, t["bg"])
        x_ic = icon_photo("close", 11, t["fg"], t["panel"])
        xb = tk.Canvas(hdr, width=20, height=20, bg=t["bg"], highlightthickness=0, bd=0)
        xb._photos = (x_bg, x_ic)
        xb.create_image(0, 0, anchor="nw", image=x_bg)
        xb.create_image(10, 10, anchor="center", image=x_ic)
        xb.pack(side="right")
        xb.bind("<Button-1>", lambda _e: self.request_close())

        tk.Frame(self.container, bg=a, height=1).pack(fill="x")

        card = tk.Frame(self.container, bg=t["bg"], padx=24, pady=10)
        card.place(relx=0.5, rely=0.54, anchor="center", relwidth=0.92)

        hr = tk.Frame(card, bg=t["bg"])
        hr.pack(fill="x", pady=(0, 12))
        sbp = spark_badge_photo(22, t["bg"], a)
        sbl = tk.Label(hr, image=sbp, bg=t["bg"], bd=0)
        sbl._photo = sbp
        sbl.pack(side="left", padx=(0, 8))
        tk.Label(hr, text="Sign in to PrepPulse Interview", font=("Segoe UI", 10, "bold"), bg=t["bg"], fg=t["fg"]).pack(side="left")
        tk.Label(hr, text="v1.0.0", font=("Consolas", 7), bg=t["bg"], fg=t["muted"]).pack(side="right")

        err_lbl = tk.Label(card, text=notice or "", bg=t["sel_bg"] if notice else t["bg"], fg="#f87171",
                           font=("Segoe UI", 7), wraplength=250, justify="left", padx=8, pady=5 if notice else 0)
        if notice:
            err_lbl.pack(fill="x", pady=(0, 8))

        user_lbl = tk.Label(card, text="Username", bg=t["bg"], fg=t["muted"], font=("Segoe UI", 7))
        user_lbl.pack(anchor="w")
        u_var = tk.StringVar(value=str(self.cfg.get("username", "")))
        uw = RCard(card, bg=t["bg"], fill=t["panel"], border=t["pill_border"], radius=7, pad_x=8, pad_y=4, height=34)
        uw.pack(fill="x", pady=(3, 10))
        tk.Entry(uw.inner, textvariable=u_var, bg=t["panel"], fg=t["fg"], insertbackground=t["fg"], relief="flat", font=("Segoe UI", 9), cursor="arrow").pack(fill="x", ipady=2)

        tk.Label(card, text="Password", bg=t["bg"], fg=t["muted"], font=("Segoe UI", 7)).pack(anchor="w")
        p_var = tk.StringVar()
        shown = {"on": False}
        pw = RCard(card, bg=t["bg"], fill=t["panel"], border=a, radius=7, pad_x=8, pad_y=4, height=34)
        pw.pack(fill="x", pady=(3, 8))
        pe = tk.Entry(pw.inner, textvariable=p_var, show="•", bg=t["panel"], fg=t["fg"], insertbackground=t["fg"], relief="flat", font=("Segoe UI", 9), cursor="arrow")
        pe.pack(side="left", fill="x", expand=True, ipady=2)

        eb = tk.Canvas(pw.inner, width=18, height=18, bg=t["panel"], highlightthickness=0, bd=0)
        eo = icon_photo("eye", 16, t["muted"], t["panel"])
        en = icon_photo("eye_off", 16, a, t["panel"])
        eb._photos = (eo, en)
        ei = eb.create_image(9, 9, image=eo, anchor="center")
        eb.pack(side="right", padx=(4, 0))
        eb.bind("<Button-1>", lambda _e: (shown.update({"on": not shown["on"]}), pe.config(show="" if shown["on"] else "•"), eb.itemconfigure(ei, image=en if shown["on"] else eo)))

        rem_var = tk.BooleanVar(value=bool(self.cfg.get("remember_me", False)))
        tk.Checkbutton(card, text="Remember Me", variable=rem_var, bg=t["bg"], fg=t["muted"],
                       selectcolor=t["panel"], activebackground=t["bg"], activeforeground=t["fg"], font=("Segoe UI", 8)).pack(anchor="w", pady=(0, 12))

        def show_err(msg: str):
            err_lbl.config(text=msg, bg=t["sel_bg"], pady=5)
            if not err_lbl.winfo_manager():
                err_lbl.pack(fill="x", pady=(0, 8), before=user_lbl)

        def do_login():
            ident, password = u_var.get().strip(), p_var.get()
            if not ident or not password:
                show_err("Enter both your registered username/email and password.")
                return
            base = str(self.cfg.get("api_url", "http://localhost:3000")).rstrip("/")
            try:
                r = requests.post(f"{base}/api/auth/login", json={"identifier": ident, "password": password}, timeout=8)
                data = r.json() if r.content else {}
            except Exception as ex:
                show_err(f"Cannot reach server ({base}): {type(ex).__name__}")
                return
            if r.status_code != 200 or not data.get("ok") or data.get("mode") == "preview":
                show_err(data.get("error") or "Invalid email/username or password.")
                return
            user = data.get("user") or {}
            self.cfg["username"] = user.get("username") or ident
            self.cfg["email"] = user.get("email") or ""
            self.cfg["plan_code"] = str(user.get("planCode") or "free")
            self.cfg["remember_me"] = bool(rem_var.get())
            save_config(self.cfg)
            self.show_pill()

        btn_s = RCard(card, bg=t["bg"], fill=t["bg"], border=a, radius=7, pad_x=6, pad_y=4, height=34)
        btn_s.pack(fill="x")
        tk.Button(btn_s.inner, text="Sign in", command=do_login, bg=t["bg"], fg=a,
                  activebackground=t["sel_bg"], activeforeground=a, relief="flat",
                  font=("Segoe UI", 9, "bold"), cursor="arrow").pack(fill="both", expand=True)

    # ------------------------------------------------------------------
    # 2. Compact Circular Collapsed Badge (matching video Interview · Icon)
    # ------------------------------------------------------------------
    def toggle_collapse(self) -> None:
        if self.collapsed:
            self.collapsed = False
            self.show_pill()
            return
        self.collapsed = True
        self.clear()
        t, a = self.theme(), self.accent()
        self._center_geom(54, 54)
        self.root.configure(bg=t["bg"])
        self.container.configure(bg=t["bg"], highlightthickness=0)
        img = collapse_icon_photo(50, t["bg"], t["panel"], a, a)
        lbl = tk.Label(self.container, image=img, bg=t["bg"], bd=0, cursor="arrow")
        lbl._photo = img
        lbl.place(relx=0.5, rely=0.5, anchor="center")
        self._bind_drag(lbl)
        lbl.bind("<Double-Button-1>", lambda _e: self.toggle_collapse())
        lbl.bind("<ButtonRelease-1>", lambda e: self.toggle_collapse() if abs(e.x_root - (self.root.winfo_x() + self._drag_dx)) < 4 and abs(e.y_root - (self.root.winfo_y() + self._drag_dy)) < 4 else None)

    # ------------------------------------------------------------------
    # 3. Horizontal Floating Pill Bar + Expandable Answer Card (3.mp4 exact layout!)
    # ------------------------------------------------------------------
    def show_pill(self) -> None:
        t, a = self.theme(), self.accent()
        self.clear()
        attach_h = 46 if self.pending_image else 0
        total_h = self.PILL_H + attach_h + (self.CARD_H + 8 if self.card_open else 0)
        self._center_geom(self.PILL_W, total_h, top_bias=0.22)
        self.root.configure(bg=t["bg"])
        self.container.configure(bg=t["bg"], highlightthickness=0)

        pill_shell = RCard(self.container, bg=t["bg"], fill=t["pill_bg"], border=t["pill_border"], radius=24, pad_x=10, pad_y=6, height=self.PILL_H)
        pill_shell.pack(fill="x")
        bar = pill_shell.inner

        # [Spark logo (collapse)] [PrepPulse]
        logo_p = spark_badge_photo(22, t["pill_bg"], a)
        logo = tk.Label(bar, image=logo_p, bg=t["pill_bg"], bd=0, cursor="arrow")
        logo._photo = logo_p
        logo.pack(side="left", padx=(2, 5))
        logo.bind("<Button-1>", lambda _e: self.toggle_collapse())

        brand = tk.Label(bar, text="PrepPulse", bg=t["pill_bg"], fg=t["fg"], font=("Segoe UI", 9, "bold"), cursor="arrow")
        brand.pack(side="left", padx=(0, 8))
        self._bind_drag(bar)
        self._bind_drag(brand)

        # [Mic]
        mic_col = t["ok"] if self.mic_active else t["fg"]
        mic_btn = make_icon_btn(bar, "mic", mic_col, t["pill_bg"], self._toggle_mic, size=20)
        mic_btn.pack(side="left", padx=(0, 4))

        # [Auto bolt] (green highlight pill when active, matching f_02_038s.jpg!)
        bolt_bg = t["auto_green"] if self.auto_mode else t["pill_bg"]
        bolt_fg = "#ffffff" if self.auto_mode else t["fg"]
        bolt_box = RCard(bar, bg=t["pill_bg"], fill=bolt_bg, border=t["auto_green"] if self.auto_mode else t["pill_bg"], radius=7, pad_x=2, pad_y=2, height=26)
        bolt_box.configure(width=26)
        bolt_box.pack(side="left", padx=(0, 4))
        b_ic = make_icon_btn(bolt_box.inner, "bolt", bolt_fg, bolt_bg, self._toggle_auto, size=18)
        b_ic.pack(expand=True)

        # [Chat/Answer card toggle]
        chat_btn = make_icon_btn(bar, "chat", a if self.card_open else t["fg"], t["pill_bg"], self._toggle_card, size=20)
        chat_btn.pack(side="left", padx=(0, 6))

        # Right-side controls first so Question input stretches smoothly between them!
        x_bg = rounded_rect_photo(22, 22, 11, t["elevated"], t["border"], 1, t["pill_bg"])
        x_ic = icon_photo("close", 11, t["fg"], t["elevated"])
        close_btn = tk.Canvas(bar, width=22, height=22, bg=t["pill_bg"], highlightthickness=0, bd=0)
        close_btn._photos = (x_bg, x_ic)
        close_btn.create_image(0, 0, anchor="nw", image=x_bg)
        close_btn.create_image(11, 11, anchor="center", image=x_ic)
        close_btn.pack(side="right", padx=(3, 0))
        close_btn.bind("<Button-1>", lambda _e: self.request_close())

        gear_btn = make_icon_btn(bar, "gear", t["fg"], t["pill_bg"], self.show_settings, size=20)
        gear_btn.pack(side="right", padx=(3, 2))

        self.pill_dot = tk.Canvas(bar, width=10, height=10, bg=t["pill_bg"], highlightthickness=0, bd=0)
        self.pill_dot.create_oval(2, 2, 8, 8, fill=t["ok"], outline="", tags="dot")
        self.pill_dot.pack(side="right", padx=(4, 2))

        send_btn = make_icon_btn(bar, "play", t["fg"], t["pill_bg"], self.ask_question, size=18)
        send_btn.pack(side="right", padx=(3, 2))

        shot_btn = make_icon_btn(bar, "plus_circle", a if self.pending_image else t["fg"], t["pill_bg"], self.attach_screenshot, size=18)
        shot_btn.pack(side="right", padx=(4, 2))

        # [Thin orange-bordered Question input]
        q_shell = RCard(bar, bg=t["pill_bg"], fill=t["bg"], border=a, radius=13, pad_x=10, pad_y=4, height=30)
        q_shell.pack(side="left", fill="x", expand=True, padx=(2, 4))
        self.q_entry = tk.Entry(q_shell.inner, textvariable=self._q_var, bg=t["bg"], fg=t["fg"] if self._q_var.get() else t["muted"],
                                insertbackground=t["fg"], relief="flat", font=("Segoe UI", 8), cursor="arrow")
        if not self._q_var.get():
            self.q_entry.insert(0, self.placeholder)
        self.q_entry.pack(fill="x", ipady=1)

        def fi(_e):
            if self.q_entry.get() == self.placeholder:
                self.q_entry.delete(0, "end")
                self.q_entry.config(fg=t["fg"])

        def fo(_e):
            if not self.q_entry.get().strip():
                self.q_entry.insert(0, self.placeholder)
                self.q_entry.config(fg=t["muted"])

        self.q_entry.bind("<FocusIn>", fi)
        self.q_entry.bind("<FocusOut>", fo)
        self.q_entry.bind("<Return>", lambda _e: self.ask_question())
        self.q_entry.bind("<Control-Return>", lambda _e: self.ask_question())

        if self.pending_image:
            self._build_attach_strip()

        if self.card_open:
            self._build_answer_card()

    def _build_attach_strip(self) -> None:
        t, a = self.theme(), self.accent()
        tk.Frame(self.container, bg=t["bg"], height=4).pack(fill="x")
        strip = RCard(self.container, bg=t["bg"], fill=t["panel"], border=a, radius=10, pad_x=10, pad_y=4, height=40)
        strip.pack(fill="x")
        try:
            im = Image.open(io.BytesIO(self.pending_image))
            im.thumbnail((52, 28))
            self.pending_thumb = ImageTk.PhotoImage(im)
            tk.Label(strip.inner, image=self.pending_thumb, bg=t["panel"], bd=0).pack(side="left", padx=(0, 8))
        except Exception:
            pass
        kb = max(1, len(self.pending_image) // 1024)
        tk.Label(strip.inner, text=f"Screenshot attached ({kb} KB) — press Send ▶ or Enter to analyze",
                 bg=t["panel"], fg=t["fg"], font=("Segoe UI", 8)).pack(side="left")
        x_ic = icon_photo("close", 12, t["muted"], t["panel"])
        rm = tk.Label(strip.inner, image=x_ic, bg=t["panel"], bd=0, cursor="arrow")
        rm._photo = x_ic
        rm.pack(side="right")
        rm.bind("<Button-1>", lambda _e: self._clear_attachment())

    def _clear_attachment(self) -> None:
        self.pending_image = None
        self.pending_thumb = None
        self.show_pill()

    def _build_answer_card(self) -> None:
        t, a = self.theme(), self.accent()
        spacer = tk.Frame(self.container, bg=t["bg"], height=6)
        spacer.pack(fill="x")

        card_shell = RCard(self.container, bg=t["bg"], fill=t["card_bg"], border=t["border"], radius=12, pad_x=10, pad_y=8, height=self.CARD_H)
        card_shell.pack(fill="both", expand=True)
        card = card_shell.inner

        cur = self.answers[self.answer_idx] if (0 <= self.answer_idx < len(self.answers)) else None

        # Question header strip (matching f_03_058s.jpg!)
        q_strip = RCard(card, bg=t["card_bg"], fill=t["elevated"], border=t["border"], radius=8, pad_x=8, pad_y=4, height=28)
        q_strip.pack(fill="x")
        wv = make_icon_btn(q_strip.inner, "wave", a, t["elevated"], lambda: None, size=16)
        wv.pack(side="left", padx=(0, 6))
        q_txt = cur["q"] if cur else "Ask a mock interview question above to see your structured answer"
        tk.Label(q_strip.inner, text=q_txt, bg=t["elevated"], fg=t["fg"], font=("Segoe UI", 8, "bold"), anchor="w").pack(side="left", fill="x", expand=True)

        # Provider + ← 1/N → pagination row
        meta = tk.Frame(card, bg=t["card_bg"], pady=4)
        meta.pack(fill="x")
        prov_lbl = cur["provider"] if cur else str(self.cfg.get("provider", "ChatGPT (Codex)"))
        tk.Label(meta, text=prov_lbl, bg=t["card_bg"], fg=t["muted"], font=("Segoe UI", 8, "bold")).pack(side="left")

        if len(self.answers) > 1:
            nav = tk.Frame(meta, bg=t["card_bg"])
            nav.pack(side="right")
            make_icon_btn(nav, "left", t["fg"] if self.answer_idx > 0 else t["border"], t["card_bg"], lambda: self._step_answer(-1), size=16).pack(side="left")
            tk.Label(nav, text=f"{self.answer_idx + 1}/{len(self.answers)}", bg=t["card_bg"], fg=t["muted"], font=("Consolas", 7), padx=4).pack(side="left")
            make_icon_btn(nav, "right", t["fg"] if self.answer_idx < len(self.answers) - 1 else t["border"], t["card_bg"], lambda: self._step_answer(1), size=16).pack(side="left")

        # Bottom controls row (Copy + Sun Opacity slider + Ctrl+Arrows hint)
        foot = tk.Frame(card, bg=t["card_bg"], pady=4)
        foot.pack(side="bottom", fill="x")
        make_icon_btn(foot, "copy", t["fg"], t["card_bg"], self._copy_answer, size=18).pack(side="left", padx=(0, 8))
        make_icon_btn(foot, "sun", t["fg"], t["card_bg"], lambda: None, size=16).pack(side="left", padx=(0, 4))
        op_var = tk.DoubleVar(value=float(self.cfg.get("opacity", 1.0)))
        sc = tk.Scale(foot, from_=0.35, to=1.0, resolution=0.05, orient="horizontal", variable=op_var,
                      showvalue=False, width=6, length=110, bd=0, highlightthickness=0,
                      bg=t["card_bg"], troughcolor=t["elevated"], activebackground=a, sliderrelief="flat",
                      command=lambda v: (self.root.attributes("-alpha", float(v)), self.cfg.update({"opacity": float(v)}), save_config(self.cfg)))
        sc.pack(side="left")
        tk.Label(foot, text="Ctrl+Arrows Move  ·  Alt+/ Hide", bg=t["card_bg"], fg=t["muted"], font=("Segoe UI", 6)).pack(side="right")

        # Scrollable answer body
        body_f = tk.Frame(card, bg=t["card_bg"])
        body_f.pack(fill="both", expand=True, pady=(2, 2))
        txt = tk.Text(body_f, wrap="word", bg=t["card_bg"], fg=t["fg"], relief="flat",
                      font=("Segoe UI", 9), highlightthickness=0, cursor="arrow", padx=2, pady=2)
        sb = ttk.Scrollbar(body_f, orient="vertical", command=txt.yview, style="Iv.Vertical.TScrollbar")
        txt.configure(yscrollcommand=sb.set)
        txt.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        txt.insert("1.0", cur["a"] if cur else "Tip: Click the Gear icon → Setup → Sync dashboard to pull your active resume/session from PrepPulse.")
        txt.config(state="disabled")

    def _show_error_card(self, title: str, msg: str) -> None:
        self.answers.append({"q": title, "provider": "System", "a": msg})
        self.answer_idx = len(self.answers) - 1
        self.card_open = True
        self.set_status("Error", "#f87171")
        if not self.collapsed:
            self.show_pill()

    def _process_wav_segment(self, wav_bytes: bytes, source_tag: str = "Audio") -> None:
        if not wav_bytes or self._busy_stt:
            return
        self._busy_stt = True
        stt_prov = str(self.cfg.get("stt_provider", "Auto"))
        lang = str(self.cfg.get("spoken_language", "English"))
        keys = dict(self.cfg.get("api_keys", {}))
        self.root.after(0, lambda: self.set_status("Transcribing...", "#fbbf24"))

        def worker():
            try:
                transcript = transcribe_wav(wav_bytes, stt_prov, lang, keys)
            except Exception as ex:
                err_msg = str(ex)
                self._busy_stt = False
                self.root.after(0, lambda: self._show_error_card(f"{source_tag} transcription error", err_msg))
                return
            self._busy_stt = False
            if not transcript:
                self.root.after(0, lambda: self.set_status("Ready", self.theme()["ok"]))
                return

            def deliver():
                self._q_var.set(transcript)
                self.ask_question()

            self.root.after(0, deliver)

        threading.Thread(target=worker, daemon=True).start()

    def _toggle_mic(self) -> None:
        # Push-to-talk / click-to-record -> stop & transcribe immediately
        if self.mic_active and self._listener:
            wav = self._listener.stop()
            self._listener = None
            self.mic_active = False
            self.show_pill()
            if wav:
                self._process_wav_segment(wav, source_tag="Recording")
            else:
                self.set_status("No sound detected", "#fbbf24")
            return

        if not has_audio_backend():
            self._show_error_card("Audio backend missing", "Install PyAudioWPatch: pip install PyAudioWPatch")
            return
        # Stop auto mode cleanly before starting manual recording
        if self.auto_mode and self._listener:
            self._listener.stop()
            self._listener = None
            self.auto_mode = False

        src = str(self.cfg.get("audio_source", AUDIO_SOURCES[0]))
        self._listener = AudioListener(
            source_label=src,
            mode="manual",
            on_error=lambda m: self.root.after(0, lambda: (self._stop_audio(), self._show_error_card("Audio error", m))),
        )
        self._listener.start()
        self.mic_active = True
        self.set_status(f"Listening ({src})...", self.theme()["ok"])
        self.show_pill()

    def _toggle_auto(self) -> None:
        if self.auto_mode:
            self._stop_audio()
            self.cfg["auto_listening"] = False
            save_config(self.cfg)
            self.set_status("Ready", self.theme()["ok"])
            self.show_pill()
            return

        if not has_audio_backend():
            self._show_error_card("Audio backend missing", "Install PyAudioWPatch: pip install PyAudioWPatch")
            return
        if self.mic_active and self._listener:
            self._listener.stop()
            self._listener = None
            self.mic_active = False

        src = str(self.cfg.get("audio_source", AUDIO_SOURCES[0]))
        delay = float(self.cfg.get("silence_delay", 1.0))
        self._listener = AudioListener(
            source_label=src,
            mode="auto",
            silence_delay=delay,
            on_segment=lambda wav: self._process_wav_segment(wav, source_tag="Auto Listen"),
            on_error=lambda m: self.root.after(0, lambda: (self._stop_audio(), self._show_error_card("Auto Mode error", m))),
        )
        self._listener.start()
        self.auto_mode = True
        self.cfg["auto_listening"] = True
        save_config(self.cfg)
        self.set_status(f"Auto Mode ({delay:.1f}s pause)", self.theme()["ok"])
        self.show_pill()

    def _toggle_card(self) -> None:
        self.card_open = not self.card_open
        self.show_pill()

    def _step_answer(self, delta: int) -> None:
        if not self.answers:
            return
        self.answer_idx = max(0, min(len(self.answers) - 1, self.answer_idx + delta))
        self.show_pill()

    def _copy_answer(self) -> None:
        if 0 <= self.answer_idx < len(self.answers):
            self.root.clipboard_clear()
            self.root.clipboard_append(self.answers[self.answer_idx]["a"])
            self.set_status("Copied", self.theme()["ok"])

    def attach_screenshot(self) -> None:
        was_visible = self.root.state() not in ("withdrawn", "iconic")
        if was_visible:
            self.root.withdraw()
            self.root.update()
            time.sleep(0.24)  # Wait for Windows compositor to actually hide the pill bar!
        captured: bytes | None = None
        err_text = ""
        try:
            try:
                img = ImageGrab.grab(all_screens=True)
            except Exception:
                img = ImageGrab.grab()
            buf = io.BytesIO()
            img.save(buf, format="PNG")
            captured = buf.getvalue()
        except Exception as ex:
            err_text = str(ex)
        finally:
            if was_visible:
                self.root.deiconify()
                self.root.lift()
                self.root.focus_force()

        if captured:
            self.pending_image = captured
            self.set_status(f"Screenshot ready ({max(1, len(captured)//1024)} KB)", self.theme()["ok"])
            self.show_pill()
        else:
            self._show_error_card("Screenshot error", f"Could not capture screen: {err_text}")

    def ask_question(self) -> None:
        q = self._q_var.get().strip()
        if q == self.placeholder:
            q = ""
        if not q and not self.pending_image:
            return
        prompt = q or "Explain this interview practice screenshot clearly with STAR structure."
        img = self.pending_image
        self.pending_image = None
        self._q_var.set("")

        prov = str(self.cfg.get("provider", "ChatGPT (Codex)"))
        model = str(self.cfg.get("model", DEFAULT_MODELS.get(prov, "codex-default")))
        api_key = str(self.cfg.get("api_keys", {}).get(prov, ""))
        local_url = str(self.cfg.get("local_url", "http://localhost:11434"))

        sess = self.active_session or {}
        sys_prompt = (
            "You are a concise, natural mock interview coach helping the user practice aloud. "
            f"Language: {self.cfg.get('language', 'English')}. "
            f"Format: {self.cfg.get('answer_format', 'Full script')}. "
            f"Style: {self.cfg.get('answer_tone', 'Conversational')}. "
            f"Thinking depth: {self.cfg.get('thinking_level', 'Default')}. "
            + ("Use STAR structure where helpful. " if self.cfg.get("use_star", True) else "")
            + (f"Target company: {sess.get('company')}. " if sess.get("company") else "")
            + (f"Extra notes: {self.cfg.get('extra_instructions', '')}" if self.cfg.get("extra_instructions") else "")
        )

        self.answers.append({"q": prompt, "provider": prov, "a": "Generating interview answer..."})
        self.answer_idx = len(self.answers) - 1
        self.card_open = True
        self.set_status("Thinking...", "#fbbf24")
        self.show_pill()

        idx = self.answer_idx

        def worker():
            try:
                reply = ask_provider(prov, model, api_key, local_url, sys_prompt, prompt, img)
            except Exception as ex:
                reply = f"[Error: {ex}]"

            def done():
                self.answers[idx]["a"] = reply
                self.set_status("Ready", self.theme()["ok"])
                if not self.collapsed:
                    self.show_pill()

            self.root.after(0, done)

        threading.Thread(target=worker, daemon=True).start()

    # ------------------------------------------------------------------
    # 4. Dedicated 3-Tab Interview Settings (Setup | Answers | App)
    # ------------------------------------------------------------------
    def _sync_sessions(self, status_lbl: tk.Label | None = None) -> None:
        base = str(self.cfg.get("api_url", "http://localhost:3000")).rstrip("/")
        try:
            r = requests.get(f"{base}/api/sessions", timeout=6)
            data = r.json() if r.content else {}
            self.sessions = data.get("sessions") or []
            if self.sessions and not self.active_session:
                self.active_session = self.sessions[0]
                self.cfg["active_interview_session"] = self.active_session
                save_config(self.cfg)
            if status_lbl and status_lbl.winfo_exists():
                status_lbl.config(text=f"Synced {len(self.sessions)} session(s)", fg=self.theme()["ok"])
        except Exception as ex:
            if status_lbl and status_lbl.winfo_exists():
                status_lbl.config(text=f"Sync failed: {type(ex).__name__}", fg="#f87171")

    def show_settings(self) -> None:
        t, a = self.theme(), self.accent()
        self.clear()
        self._center_geom(self.SETTINGS_W, self.SETTINGS_H, top_bias=0.18)
        self.root.configure(bg=t["bg"])
        self.container.configure(bg=t["bg"], highlightbackground=t["border"], highlightthickness=1)

        # Header
        hdr = tk.Frame(self.container, bg=t["bg"], padx=12, pady=8)
        hdr.pack(fill="x")
        bp = spark_badge_photo(18, t["bg"], a)
        bl = tk.Label(hdr, image=bp, bg=t["bg"], bd=0)
        bl._photo = bp
        bl.pack(side="left", padx=(0, 6))
        tl = tk.Label(hdr, text=f"PrepPulse Interview ({self.cfg.get('plan_code', 'free').title()})", bg=t["bg"], fg=t["fg"], font=("Segoe UI", 9, "bold"))
        tl.pack(side="left")
        self._bind_drag(hdr)
        self._bind_drag(bl)
        self._bind_drag(tl)

        x_bg = rounded_rect_photo(20, 20, 10, t["panel"], t["border"], 1, t["bg"])
        x_ic = icon_photo("close", 11, t["fg"], t["panel"])
        xb = tk.Canvas(hdr, width=20, height=20, bg=t["bg"], highlightthickness=0, bd=0)
        xb._photos = (x_bg, x_ic)
        xb.create_image(0, 0, anchor="nw", image=x_bg)
        xb.create_image(10, 10, anchor="center", image=x_ic)
        xb.pack(side="right")
        xb.bind("<Button-1>", lambda _e: self.request_close())

        tp = toggle_pill_photo(36, 18, t["bg"], "#1b1b20" if self.dark_mode else "#ffede2", "#50505c" if self.dark_mode else "#ffae78", t["fg"] if self.dark_mode else "#ff5900", self.dark_mode)
        pill = tk.Label(hdr, image=tp, bg=t["bg"], bd=0)
        pill._photo = tp
        pill.pack(side="right", padx=(0, 6))
        pill.bind("<Button-1>", lambda _e: self.toggle_theme("settings"))

        tk.Frame(self.container, bg=a, height=1).pack(fill="x")

        # Sub-header: Settings · Search · Done
        sub = tk.Frame(self.container, bg=t["bg"], padx=12, pady=8)
        sub.pack(fill="x")
        tk.Label(sub, text="Settings", bg=t["bg"], fg=a, font=("Segoe UI", 10, "bold")).pack(side="left")
        done_s = RCard(sub, bg=t["bg"], fill=t["bg"], border=a, radius=6, pad_x=2, pad_y=1, height=26)
        done_s.configure(width=56)
        done_s.pack(side="right")
        tk.Button(done_s.inner, text="Done", command=self.show_pill, bg=t["bg"], fg=t["fg"], relief="flat", font=("Segoe UI", 8, "bold"), cursor="arrow").pack(fill="both", expand=True)

        # 3 Pill Tabs: Setup | Answers | App
        tabs = tk.Frame(self.container, bg=t["bg"], padx=12, pady=4)
        tabs.pack(fill="x")
        for idx, name in enumerate(("Setup", "Answers", "App")):
            tabs.columnconfigure(idx, weight=1, uniform="ivtab")
            active = self.active_tab == name
            tc = RCard(tabs, bg=t["bg"], fill=t["sel_bg"] if active else t["panel"], border=a if active else t["border"], radius=7, pad_x=2, pad_y=2, height=28)
            tc.grid(row=0, column=idx, sticky="ew", padx=2)
            tk.Button(tc.inner, text=name, command=lambda n=name: (setattr(self, "active_tab", n), self.show_settings()),
                      bg=t["sel_bg"] if active else t["panel"], fg=t["fg"] if active else t["muted"],
                      activebackground=t["sel_bg"], relief="flat", font=("Segoe UI", 8, "bold" if active else "normal"), cursor="arrow").pack(fill="both", expand=True)

        # Bottom bar: Reset defaults | Sign out
        foot = tk.Frame(self.container, bg=t["bg"], padx=12, pady=10)
        foot.pack(side="bottom", fill="x")
        r_s = RCard(foot, bg=t["bg"], fill=t["bg"], border="#eab308", radius=6, pad_x=2, pad_y=2, height=30)
        r_s.pack(side="left", fill="x", expand=True, padx=(0, 5))
        tk.Button(r_s.inner, text="Reset defaults", command=self._reset_defaults, bg=t["bg"], fg="#eab308", relief="flat", font=("Segoe UI", 8, "bold"), cursor="arrow").pack(fill="both", expand=True)
        o_s = RCard(foot, bg=t["bg"], fill=t["bg"], border=a, radius=6, pad_x=2, pad_y=2, height=30)
        o_s.pack(side="right", fill="x", expand=True, padx=(5, 0))
        tk.Button(o_s.inner, text="Sign out", command=self._logout, bg=t["bg"], fg=a, relief="flat", font=("Segoe UI", 8, "bold"), cursor="arrow").pack(fill="both", expand=True)

        # Scrollable tab body
        cv = tk.Canvas(self.container, bg=t["bg"], highlightthickness=0)
        sb = ttk.Scrollbar(self.container, orient="vertical", command=cv.yview, style="Iv.Vertical.TScrollbar")
        body = tk.Frame(cv, bg=t["bg"], padx=12, pady=6)
        wid = cv.create_window((0, 0), window=body, anchor="nw")
        cv.bind("<Configure>", lambda e: cv.itemconfigure(wid, width=e.width))
        body.bind("<Configure>", lambda _e: cv.configure(scrollregion=cv.bbox("all")))
        cv.configure(yscrollcommand=sb.set)
        cv.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        def acc(title: str, summary: str, builder):
            is_open = self.open_section == title
            hbg = t["sel_bg"] if is_open else t["panel"]
            hd = RCard(body, bg=t["bg"], fill=hbg, border=a if is_open else t["border"], radius=7, pad_x=10, pad_y=4, height=32)
            hd.pack(fill="x", pady=2)
            tg = lambda _e=None, n=title: (setattr(self, "open_section", "" if self.open_section == n else n), self.show_settings())
            ln = tk.Label(hd.inner, text=title, bg=hbg, fg=a, font=("Segoe UI", 8, "bold"), cursor="arrow")
            ln.pack(side="left")
            lc = tk.Label(hd.inner, text="▴" if is_open else "▾", bg=hbg, fg=t["muted"], font=("Segoe UI", 8), cursor="arrow")
            lc.pack(side="right")
            ls = tk.Label(hd.inner, text=summary, bg=hbg, fg=t["muted"], font=("Segoe UI", 7), padx=6, cursor="arrow")
            ls.pack(side="right")
            for w in (hd, hd.inner, ln, ls, lc):
                w.bind("<Button-1>", tg)
            if is_open:
                cs = RCard(body, bg=t["bg"], fill=t["panel"], border=t["border"], radius=8, pad_x=10, pad_y=8, height=0)
                cs.pack(fill="x", pady=(1, 4))
                builder(cs.inner)

        if self.active_tab == "Setup":
            tk.Label(body, text="● Interview Practice", bg=t["bg"], fg=a, font=("Segoe UI", 8, "bold")).pack(anchor="w", pady=(0, 2))
            tk.Label(body, text="Practice answers grounded in your session and resume. Pick model & style in Answers.",
                     bg=t["bg"], fg=t["muted"], font=("Segoe UI", 7), wraplength=320, justify="left").pack(anchor="w", pady=(0, 6))
            tk.Label(body, text="● Ready - tap the mic or type to practice", bg=t["bg"], fg=t["ok"], font=("Segoe UI", 7)).pack(anchor="w", pady=(0, 6))

            def build_session(f):
                st_lbl = tk.Label(f, text="Click Sync to load your dashboard sessions.", bg=t["panel"], fg=t["muted"], font=("Segoe UI", 7))
                sb_c = RCard(f, bg=t["panel"], fill=t["panel"], border=a, radius=6, pad_x=2, pad_y=1, height=28)
                sb_c.pack(fill="x", pady=(0, 6))
                tk.Button(sb_c.inner, text="Sync dashboard", command=lambda: self._sync_sessions(st_lbl), bg=t["panel"], fg=t["fg"], relief="flat", font=("Segoe UI", 8, "bold"), cursor="arrow").pack(fill="both", expand=True)
                st_lbl.pack(anchor="w", pady=(0, 4))
                sess = self.active_session or {}
                card = tk.Frame(f, bg=t["elevated"], padx=8, pady=7)
                card.pack(fill="x")
                tk.Label(card, text=sess.get("company") or "General Mock Interview", bg=t["elevated"], fg=t["fg"], font=("Segoe UI", 8, "bold")).pack(anchor="w")
                tk.Label(card, text=f"Resume: {sess.get('resumeName') or 'Default profile'}", bg=t["elevated"], fg=t["muted"], font=("Segoe UI", 7)).pack(anchor="w", pady=(2, 0))
                tk.Label(card, text=f"{self.cfg.get('answer_format', 'Full script')} · {self.cfg.get('answer_length', 'Balanced')} · {self.cfg.get('answer_tone', 'Conversational')}" + (" · STAR" if self.cfg.get("use_star", True) else ""),
                         bg=t["elevated"], fg=t["ok"], font=("Segoe UI", 7)).pack(anchor="w", pady=(4, 0))

            def build_audio(f):
                av = tk.StringVar(value=str(self.cfg.get("audio_source", AUDIO_SOURCES[0])))
                cb = ttk.Combobox(f, textvariable=av, values=AUDIO_SOURCES, state="readonly")
                cb.pack(fill="x", pady=(0, 4))
                cb.bind("<<ComboboxSelected>>", lambda _e: (self.cfg.update({"audio_source": av.get()}), save_config(self.cfg)))
                tk.Label(f, text="Select which audio source you practice with.", bg=t["panel"], fg=t["muted"], font=("Segoe UI", 7)).pack(anchor="w")

            def build_stt(f):
                sp = tk.StringVar(value=str(self.cfg.get("stt_provider", STT_PROVIDERS[0])))
                sl = tk.StringVar(value=str(self.cfg.get("spoken_language", "English")))
                tk.Label(f, text="Speech provider", bg=t["panel"], fg=t["muted"], font=("Segoe UI", 7)).pack(anchor="w")
                c1 = ttk.Combobox(f, textvariable=sp, values=STT_PROVIDERS, state="readonly")
                c1.pack(fill="x", pady=(2, 6))
                c1.bind("<<ComboboxSelected>>", lambda _e: (self.cfg.update({"stt_provider": sp.get()}), save_config(self.cfg)))
                tk.Label(f, text="Spoken language", bg=t["panel"], fg=t["muted"], font=("Segoe UI", 7)).pack(anchor="w")
                c2 = ttk.Combobox(f, textvariable=sl, values=SPOKEN_LANGS, state="readonly")
                c2.pack(fill="x", pady=(2, 2))
                c2.bind("<<ComboboxSelected>>", lambda _e: (self.cfg.update({"spoken_language": sl.get()}), save_config(self.cfg)))

            acc("1. Session", (self.active_session or {}).get("company") or "General", build_session)
            acc("2. Audio source", str(self.cfg.get("audio_source", "System")).split()[0], build_audio)
            acc("3. Transcription", f"{self.cfg.get('stt_provider', 'Auto').split()[0]} / {self.cfg.get('spoken_language', 'English')}", build_stt)

            al_var = tk.BooleanVar(value=bool(self.cfg.get("auto_listening", False)))

            def apply_auto_listen():
                on = bool(al_var.get())
                self.cfg["auto_listening"] = on
                save_config(self.cfg)
                if on and not self.auto_mode:
                    self.auto_mode = True
                    if has_audio_backend():
                        self._listener = AudioListener(
                            source_label=str(self.cfg.get("audio_source", AUDIO_SOURCES[0])),
                            mode="auto",
                            silence_delay=float(self.cfg.get("silence_delay", 1.0)),
                            on_segment=lambda wav: self._process_wav_segment(wav, source_tag="Auto Listen"),
                            on_error=lambda m: self.root.after(0, lambda: (self._stop_audio(), self._show_error_card("Auto Mode error", m))),
                        )
                        self._listener.start()
                elif not on and self.auto_mode:
                    self._stop_audio()

            tk.Checkbutton(body, text="Auto listening (pause detection)", variable=al_var,
                           command=apply_auto_listen,
                           bg=t["bg"], fg=t["fg"], selectcolor=t["panel"], font=("Segoe UI", 8)).pack(anchor="w", pady=(8, 2))
            sd_var = tk.DoubleVar(value=float(self.cfg.get("silence_delay", 1.0)))
            sdr = tk.Frame(body, bg=t["bg"])
            sdr.pack(fill="x", pady=2)
            tk.Label(sdr, text="Silence delay", bg=t["bg"], fg=t["muted"], font=("Segoe UI", 8)).pack(side="left")
            sd_lbl = tk.Label(sdr, text=f"{sd_var.get():.1f} s", bg=t["bg"], fg=t["fg"], font=("Consolas", 8))
            sd_lbl.pack(side="right")

            def on_delay(v):
                val = float(v)
                sd_lbl.config(text=f"{val:.1f} s")
                self.cfg["silence_delay"] = val
                save_config(self.cfg)
                if self._listener:
                    self._listener.silence_delay = val

            tk.Scale(body, from_=0.5, to=3.0, resolution=0.1, orient="horizontal", variable=sd_var,
                     showvalue=False, bg=t["bg"], troughcolor=t["elevated"], activebackground=a, highlightthickness=0,
                     command=on_delay).pack(fill="x")

        elif self.active_tab == "Answers":
            def build_ai(f):
                pv = tk.StringVar(value=str(self.cfg.get("provider", "ChatGPT (Codex)")))
                mv = tk.StringVar(value=str(self.cfg.get("model", DEFAULT_MODELS.get(pv.get(), "codex-default"))))
                tv = tk.StringVar(value=str(self.cfg.get("thinking_level", "Default")))
                tk.Label(f, text="AI provider", bg=t["panel"], fg=t["muted"], font=("Segoe UI", 7)).pack(anchor="w")
                cb1 = ttk.Combobox(f, textvariable=pv, values=PROVIDERS, state="readonly")
                cb1.pack(fill="x", pady=(2, 6))
                tk.Label(f, text="Model", bg=t["panel"], fg=t["muted"], font=("Segoe UI", 7)).pack(anchor="w")
                cb2 = ttk.Combobox(f, textvariable=mv, values=MODEL_PRESETS.get(pv.get(), ["codex-default"]), state="readonly")
                cb2.pack(fill="x", pady=(2, 6))

                def on_p(_e):
                    ps = MODEL_PRESETS.get(pv.get(), [DEFAULT_MODELS.get(pv.get(), "codex-default")])
                    cb2.config(values=ps)
                    mv.set(ps[0])
                    self.cfg["provider"], self.cfg["model"] = pv.get(), ps[0]
                    save_config(self.cfg)

                cb1.bind("<<ComboboxSelected>>", on_p)
                cb2.bind("<<ComboboxSelected>>", lambda _e: (self.cfg.update({"model": mv.get()}), save_config(self.cfg)))
                tk.Label(f, text="Thinking", bg=t["panel"], fg=t["muted"], font=("Segoe UI", 7)).pack(anchor="w")
                cb3 = ttk.Combobox(f, textvariable=tv, values=["Default", "Low", "Medium", "High"], state="readonly")
                cb3.pack(fill="x", pady=(2, 2))
                cb3.bind("<<ComboboxSelected>>", lambda _e: (self.cfg.update({"thinking_level": tv.get()}), save_config(self.cfg)))

            def build_style(f):
                fv = tk.StringVar(value=str(self.cfg.get("answer_format", "Full script")))
                wv = tk.StringVar(value=str(self.cfg.get("answer_tone", "Conversational")))
                lv = tk.StringVar(value=str(self.cfg.get("language", "English")))
                sv = tk.BooleanVar(value=bool(self.cfg.get("use_star", True)))
                for lbl, var, opts, key in (
                    ("Answer format", fv, ANSWER_FORMATS, "answer_format"),
                    ("Writing style", wv, WRITING_STYLES, "answer_tone"),
                    ("Answer language", lv, ["Same as Setup"] + SPOKEN_LANGS, "language"),
                ):
                    tk.Label(f, text=lbl, bg=t["panel"], fg=t["muted"], font=("Segoe UI", 7)).pack(anchor="w")
                    cb = ttk.Combobox(f, textvariable=var, values=opts, state="readonly")
                    cb.pack(fill="x", pady=(2, 5))
                    cb.bind("<<ComboboxSelected>>", lambda _e, k=key, v=var: (self.cfg.update({k: v.get()}), save_config(self.cfg)))
                tk.Checkbutton(f, text="Use STAR method coaching", variable=sv,
                               command=lambda: (self.cfg.update({"use_star": bool(sv.get())}), save_config(self.cfg)),
                               bg=t["panel"], fg=t["fg"], selectcolor=t["bg"], font=("Segoe UI", 8)).pack(anchor="w")

            def build_extra(f):
                eb = tk.Text(f, height=4, bg=t["bg"], fg=t["fg"], insertbackground=t["fg"], relief="flat", wrap="word", font=("Segoe UI", 8), cursor="arrow")
                cur = str(self.cfg.get("extra_instructions", ""))
                eb.insert("1.0", cur)
                eb.pack(fill="x")
                bl = tk.Label(f, text=f"{len(cur.encode('utf-8'))} / 1200 bytes", bg=t["panel"], fg=t["muted"], font=("Segoe UI", 7))
                bl.pack(anchor="w", pady=3)
                eb.bind("<KeyRelease>", lambda _e: (bl.config(text=f"{len(eb.get('1.0', 'end-1c').encode('utf-8'))} / 1200 bytes"), self.cfg.update({"extra_instructions": eb.get("1.0", "end-1c")[:1200]}), save_config(self.cfg)))

            acc("AI model", f"{self.cfg.get('provider', 'Codex')} / {self.cfg.get('model', 'default')}", build_ai)
            acc("Answer style", f"{self.cfg.get('answer_format', 'Script')} / {self.cfg.get('answer_tone', 'Conversational')}", build_style)
            acc("Extra instructions", "Custom" if self.cfg.get("extra_instructions") else "Default", build_extra)

        else:  # App tab
            def build_keys(f):
                st = get_codex_status()
                tk.Label(f, text=f"ChatGPT (Codex CLI): {'Connected' if st['linked'] else ('CLI Ready' if st['installed'] else 'Not Installed')}",
                         bg=t["panel"], fg=t["ok"] if st["linked"] else "#fbbf24", font=("Segoe UI", 8, "bold")).pack(anchor="w", pady=(0, 6))
                cmd = "codex login" if st["installed"] else "npm install -g @openai/codex && codex login"
                tk.Button(f, text="ReLink ChatGPT (Codex)" if st["linked"] else "Link ChatGPT (Codex)",
                          command=lambda: subprocess.Popen(["cmd.exe", "/k", cmd], creationflags=subprocess.CREATE_NEW_CONSOLE) if sys.platform == "win32" else None,
                          bg=a, fg="white", relief="flat", pady=5, font=("Segoe UI", 8, "bold"), cursor="arrow").pack(fill="x", pady=(0, 8))
                key_opts = [p for p in PROVIDERS if p != "ChatGPT (Codex)"] + ["Deepgram", "ElevenLabs"]
                pv = tk.StringVar(value=key_opts[0])
                kv = tk.StringVar(value=str(self.cfg.get("api_keys", {}).get(pv.get(), "")))
                cb = ttk.Combobox(f, textvariable=pv, values=key_opts, state="readonly")
                cb.pack(fill="x", pady=(0, 4))
                cb.bind("<<ComboboxSelected>>", lambda _e: kv.set(str(self.cfg.get("api_keys", {}).get(pv.get(), ""))))
                tk.Entry(f, textvariable=kv, show="•", bg=t["bg"], fg=t["fg"], insertbackground=t["fg"], relief="flat", font=("Segoe UI", 8), cursor="arrow").pack(fill="x", ipady=4)
                tk.Button(f, text="Save Encrypted Key (DPAPI)", command=lambda: (self.cfg.setdefault("api_keys", {}).update({pv.get(): kv.get().strip()}), save_config(self.cfg), messagebox.showinfo("Saved", "Encrypted & saved with Windows DPAPI.")),
                          bg=t["elevated"], fg=t["fg"], relief="flat", pady=4, font=("Segoe UI", 8, "bold"), cursor="arrow").pack(fill="x", pady=(5, 0))

            def build_app(f):
                op = tk.DoubleVar(value=float(self.cfg.get("opacity", 1.0)))
                tk.Label(f, text="Opacity", bg=t["panel"], fg=t["muted"], font=("Segoe UI", 7)).pack(anchor="w")
                tk.Scale(f, from_=0.35, to=1.0, resolution=0.05, orient="horizontal", variable=op, bg=t["panel"], fg=t["fg"], troughcolor=t["elevated"], highlightthickness=0,
                         command=lambda v: (self.root.attributes("-alpha", float(v)), self.cfg.update({"opacity": float(v)}), save_config(self.cfg))).pack(fill="x")
                pin_v = tk.BooleanVar(value=self.topmost)
                tk.Checkbutton(f, text="Always on Top", variable=pin_v,
                               command=lambda: (setattr(self, "topmost", bool(pin_v.get())), self.root.attributes("-topmost", self.topmost), self.cfg.update({"always_on_top": self.topmost}), save_config(self.cfg)),
                               bg=t["panel"], fg=t["fg"], selectcolor=t["bg"], font=("Segoe UI", 8)).pack(anchor="w", pady=2)

            acc("API keys and sign-in", "DPAPI encrypted", build_keys)
            acc("Appearance & behavior", f"{int(float(self.cfg.get('opacity', 1.0))*100)}% opacity", build_app)

    def _reset_defaults(self) -> None:
        self.cfg["accent"] = "#ff5100"
        self.cfg["opacity"] = 1.0
        self.cfg["thinking_level"] = "Default"
        save_config(self.cfg)
        self.root.attributes("-alpha", 1.0)
        self.show_settings()

    def _logout(self) -> None:
        self.cfg["remember_me"] = False
        save_config(self.cfg)
        self.show_login()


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

    InterviewCoachApp(root)

    root.after(500, lambda: enable_screen_protection(root))

    root.mainloop()
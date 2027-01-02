from app_components import *


class CoreMixin:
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

            # Main popup dimensions
            self.root.geometry(
                f"{self._s(920)}x{self._s(1200)}"
            )

            self.root.minsize(
                self._s(760),
                self._s(850)
            )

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

        # Remember which screen is currently open
        current_page = getattr(self, "_active_page", "main")

        self.dark_mode = not self.dark_mode
        self.cfg["dark_mode"] = self.dark_mode

        save_config(self.cfg)

        self.container.configure(
            bg=self.theme()["bg"],
            highlightbackground=self.theme()["border"]
        )

        configure_dark_scrollbars(self.root, self.theme())
        apply_dark_titlebar(self.root, self.dark_mode)

        # Refresh the same screen instead of forcing main screen
        if current_page == "login":
            self.show_login()
        else:
            self.show_main()



    def _bind_drag(self, widget):

        def on_press(event):
            self._drag_dx = event.x_root - self.root.winfo_x()
            self._drag_dy = event.y_root - self.root.winfo_y()

        def on_move(event):
            x = event.x_root - self._drag_dx
            y = event.y_root - self._drag_dy

            self.root.geometry(f"+{x}+{y}")

        widget.bind("<ButtonPress-1>", on_press)
        widget.bind("<B1-Motion>", on_move)


    def _attach_resize_grip(self, parent, bg: str | None = None) -> None:

            t = self.theme()

            grip = tk.Canvas(
                parent,
                width=22,
                height=22,
                bg=bg or t["bg"],
                highlightthickness=0,
                cursor="size_nw_se"
            )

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

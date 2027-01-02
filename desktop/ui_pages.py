from app_components import *


class PagesMixin:

    def _bind_empty_screen_drag(self, widget):
        """Enable window dragging on non-interactive empty-screen surfaces."""
        if widget is None:
            return

        try:
            if not widget.winfo_exists():
                return
        except Exception:
            return

        # Only bind background frames and labels.
        if isinstance(widget, (tk.Frame, tk.Label)):
            self._bind_drag(widget)

        # Do not interfere with interactive widgets.
        if isinstance(widget, (
            tk.Button,
            tk.Entry,
            tk.Text,
            tk.Canvas,
            ttk.Scrollbar,
            ttk.Combobox
        )):
            return

        try:
            children = widget.winfo_children()
        except Exception:
            children = []

        for child in children:
            self._bind_empty_screen_drag(child)


    def show_login(self, notice: str | None = None) -> None:
            self._active_page = "login"

            self._cancel_trial_timer()

            self.root.minsize(self._s(300), self._s(400))

            self._set_window_size(460, 580)

            t, a = self.theme(), self.accent()

            self.clear()
            self._bind_drag(self.container)

            self.root.configure(bg=t["bg"], cursor="arrow")

            self.container.configure(bg=t["bg"], highlightbackground=t["border"])

    

            # Slim draggable top bar (replaces OS titlebar cleanly)

            top_bar = tk.Frame(self.container, bg=t["hdr"], padx=12, pady=7, cursor="arrow")

            top_bar.pack(fill="x")

            badge_photo = spark_badge_photo(20, t["hdr"], a)

            badge = tk.Label(top_bar, image=badge_photo, bg=t["hdr"], bd=0, cursor="arrow")

            badge._photo = badge_photo

            badge.pack(side="left", padx=(0, 7))

            top_title = tk.Label(top_bar, text="ACExx", bg=t["hdr"], fg=t["fg"], font=("Segoe UI", 9, "bold"), cursor="arrow")

            top_title.pack(side="left")

            login_x_bg = rounded_rect_photo(22, 22, 6, t["panel"], t["border"], 1, t["hdr"])

            login_x_ic = icon_photo("close", 11, t["muted"], t["panel"])

            login_x = tk.Canvas(top_bar, width=20, height=20, bg=t["hdr"], highlightthickness=0, bd=0, cursor="arrow")

            login_x._photos = (login_x_bg, login_x_ic)

            login_x.create_image(0, 0, anchor="nw", image=login_x_bg)

            login_x.create_image(10, 10, anchor="center", image=login_x_ic)

            login_x.pack(side="right")

            login_x.bind("<Button-1>", lambda _e: self.request_close())



            # Dark / Light theme toggle
            login_toggle_img = toggle_pill_photo(
                36,
                18,
                t["hdr"],
                "#1b1b20" if self.dark_mode else "#ffede2",
                "#50505c" if self.dark_mode else "#ffae78",
                t["fg"] if self.dark_mode else "#ff5900",
                self.dark_mode,
            )

            login_theme_toggle = tk.Label(
                top_bar,
                image=login_toggle_img,
                bg=t["hdr"],
                bd=0,
                cursor="hand2"
            )

            login_theme_toggle._photo = login_toggle_img
            login_theme_toggle.pack(side="right", padx=(0, 8))

            def change_login_theme(_event=None):
                self.toggle_theme()

            login_theme_toggle.bind("<Button-1>", change_login_theme)


            self._bind_drag(top_bar)

            self._bind_drag(badge)

            self._bind_drag(top_title)

    

            tk.Frame(self.container, bg=a, height=1).pack(fill="x")

            # Video-matched borderless login centered on pure obsidian canvas

            card = tk.Frame(self.container, bg=t["bg"], padx=22, pady=10, cursor="arrow")

            card.place(
                relx=0.5,
                rely=0.53,
                anchor="center",
                relwidth=0.90
            )
    

            head_row = tk.Frame(card, bg=t["bg"])

            head_row.pack(fill="x", pady=(0, 12))

            s_badge_photo = spark_badge_photo(22, t["bg"], a)

            s_badge = tk.Label(head_row, image=s_badge_photo, bg=t["bg"], bd=0, cursor="arrow")

            s_badge._photo = s_badge_photo

            s_badge.pack(side="left", padx=(0, 8))

            tk.Label(head_row, text="Sign in to ACExx", font=("Segoe UI", 11, "bold"), bg=t["bg"], fg=t["fg"]).pack(side="left")

            tk.Label(head_row, text="v1.0.0", font=("Consolas", 7), bg=t["bg"], fg=t["muted"]).pack(side="right")

    

            err_lbl = tk.Label(card, text=notice or "", bg=t["sel_bg"] if notice else t["bg"], fg="#fbbf24" if notice else "#f87171",

                               font=("Segoe UI", 7), wraplength=260, justify="left", padx=8, pady=5 if notice else 0)

            if notice:

                err_lbl.pack(fill="x", pady=(0, 8))

    


            # ==============================
            # LOGIN INPUT FIELDS
            # ==============================

            user_var = tk.StringVar()
            pw_var = tk.StringVar()

            # Username holder
            u_wrap = RoundedCard(
                card,
                bg=t["bg"],
                fill=t["dd_bg"],
                border=t["dd_border"],
                radius=9,
                pad_x=12,
                pad_y=7,
                height=48
            )

            u_wrap.pack(fill="x", pady=(8, 14))

            user_entry = tk.Entry(
                u_wrap.inner,
                textvariable=user_var,
                bg=t["dd_bg"],
                fg=t["muted"],
                insertbackground=t["fg"],
                relief="flat",
                font=("Segoe UI", 11),
                bd=0
            )

            user_entry.pack(fill="both", expand=True, ipady=3)

            # Password holder
            pw_shown = {"on": False}

            p_wrap = RoundedCard(
                card,
                bg=t["bg"],
                fill=t["dd_bg"],
                border=t["dd_border"],
                radius=9,
                pad_x=12,
                pad_y=7,
                height=48
            )

            p_wrap.pack(fill="x", pady=(0, 12))

            pw_entry = tk.Entry(
                p_wrap.inner,
                textvariable=pw_var,
                show="",
                bg=t["dd_bg"],
                fg=t["muted"],
                insertbackground=t["fg"],
                relief="flat",
                font=("Segoe UI", 11),
                bd=0
            )

            pw_entry.pack(side="left", fill="both", expand=True, ipady=3)

            # Placeholder behaviour
            def add_placeholder(entry, variable, placeholder, is_password=False):

                variable.set(placeholder)
                entry.config(fg=t["muted"], show="")

                def on_focus_in(_event):
                    if variable.get() == placeholder:
                        variable.set("")
                        entry.config(fg=t["fg"])

                        if is_password:
                            entry.config(show="•")

                def on_focus_out(_event):
                    if not variable.get():
                        variable.set(placeholder)
                        entry.config(fg=t["muted"], show="")

                entry.bind("<FocusIn>", on_focus_in)
                entry.bind("<FocusOut>", on_focus_out)

            add_placeholder(user_entry, user_var, "Username")
            add_placeholder(pw_entry, pw_var, "Password", True)

            # Password visibility
            eye_btn = tk.Canvas(
                p_wrap.inner,
                width=24,
                height=24,
                bg=t["dd_bg"],
                highlightthickness=0,
                bd=0,
                cursor="hand2"
            )

            eye_img_off = icon_photo("eye", 16, t["muted"], t["dd_bg"])
            eye_img_on = icon_photo("eye_off", 16, a, t["dd_bg"])

            eye_btn._photos = (eye_img_off, eye_img_on)

            eye_item = eye_btn.create_image(
                12, 12,
                image=eye_img_off,
                anchor="center"
            )

            eye_btn.pack(side="right", padx=(5, 0))

            def toggle_pw(_event=None):

                if pw_var.get() == "Password":
                    pw_entry.focus_set()
                    return

                pw_shown["on"] = not pw_shown["on"]

                pw_entry.config(
                    show="" if pw_shown["on"] else "•"
                )

                eye_btn.itemconfigure(
                    eye_item,
                    image=eye_img_on if pw_shown["on"] else eye_img_off
                )

            eye_btn.bind("<Button-1>", toggle_pw)


    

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

    

    

            def show_err(msg: str) -> None:

                err_lbl.config(text=msg, bg=t["sel_bg"], fg="#f87171", pady=5)

                if not err_lbl.winfo_manager():

                    err_lbl.pack(fill="x", pady=(0, 8), before=u_wrap)

    

            def do_login() -> None:

                ident = "" if user_var.get() == "Username" else user_var.get().strip()

                pw = "" if pw_var.get() == "Password" else pw_var.get()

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


    

                if self.is_trial_plan():

                    cd_left = int(float(self.cfg.get("trial_cooldown_until", 0)) - time.time())

                    if cd_left > 0:

                        m, s = divmod(cd_left, 60)

                        show_err(f"Free trial cooldown active: next 10-min session in {m:02d}:{s:02d}.")

                        return

    

                save_config(self.cfg)

                self._start_session_timer()

                self.show_main()

    

            sign_shell = RoundedCard(
                card,
                bg=t["bg"],
                fill=t["bg"],
                border=a,
                radius=9,
                pad_x=6,
                pad_y=6,
                height=58
            )

            sign_shell.pack(fill="x")

            tk.Button(sign_shell.inner, text="Sign in", command=do_login, bg=t["bg"], fg=a, activebackground=t["sel_bg"], activeforeground=a,

                      relief="flat", font=("Segoe UI", 9, "bold"), cursor="arrow").pack(fill="both", expand=True)

            self._attach_resize_grip(self.container)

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
            self.has_messages = False
            self._thinking_after_id = None
            self.thinking_row = None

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

                        padx=8, pady=4, font=("Segoe UI", 12, "bold"), cursor="arrow",

                        command=lambda s=starter: self._fill_and_send(s),

                    ).pack(fill="x", pady=2)

    

                # =========================================
                # WHATSAPP / INSTAGRAM STYLE CHAT CONTAINER
                # =========================================

                self.chat_wrap = tk.Frame(
                    self.body_stack,
                    bg=t["bg"]
                )

                self.chat_canvas = tk.Canvas(
                    self.chat_wrap,
                    bg=t["bg"],
                    highlightthickness=0,
                    bd=0
                )

                self.chat_vsb = ttk.Scrollbar(
                    self.chat_wrap,
                    orient="vertical",
                    command=self.chat_canvas.yview,
                    style="Slim.Vertical.TScrollbar"
                )

                self.chat_canvas.configure(
                    yscrollcommand=self.chat_vsb.set
                )

                self.chat_vsb.pack(side="right", fill="y")
                self.chat_canvas.pack(side="left", fill="both", expand=True)

                self.chat_messages_frame = tk.Frame(
                    self.chat_canvas,
                    bg=t["bg"]
                )

                self.chat_window = self.chat_canvas.create_window(
                    (0, 0),
                    window=self.chat_messages_frame,
                    anchor="nw"
                )

                def update_chat_scrollregion(_event=None):
                    self.chat_canvas.configure(
                        scrollregion=self.chat_canvas.bbox("all")
                    )

                def update_chat_width(event):
                    self.chat_canvas.itemconfigure(
                        self.chat_window,
                        width=event.width
                    )

                self.chat_messages_frame.bind(
                    "<Configure>",
                    update_chat_scrollregion
                )

                self.chat_canvas.bind(
                    "<Configure>",
                    update_chat_width
                )

                self.has_messages = False

                if self.messages:
                    self.chat_wrap.pack(fill="both", expand=True)

                    for m in self.messages:
                        self._insert_chat_bubble(
                            m.get("speaker", ""),
                            m.get("text", "")
                        )

                    self.has_messages = True

                    self.chat_canvas.yview_moveto(1.0)

                else:
                    self.empty_wrap.pack(fill="both", expand=True)

    

            # =========================================
            # INITIALIZE CHAT FOR BOTH MODES
            # =========================================

            self._ensure_chat_widgets()

            # Reset thinking state whenever main page is rebuilt
            self._thinking_after_id = None
            self._thinking_row = None
            self._thinking_card = None
            self._thinking_label = None

            # Restore existing chat messages
            for widget in self.chat_messages_frame.winfo_children():
                widget.destroy()

            if self.messages:

                self.empty_wrap.pack_forget()

                self.chat_wrap.pack(
                    fill="both",
                    expand=True
                )

                self.has_messages = True

                for message in self.messages:

                    self._insert_chat_bubble(
                        message.get("speaker", ""),
                        message.get("text", "")
                    )

                self.chat_canvas.update_idletasks()
                self.chat_canvas.yview_moveto(1.0)

            else:

                self.chat_wrap.pack_forget()

                self.empty_wrap.pack(
                    fill="both",
                    expand=True
                )

                self.has_messages = False

            # Restore screenshot attachment if one is pending

            # Restore screenshot attachment if one is pending
            if self.pending_image:

                self._show_attachment_chip(
                    self.pending_image,
                    "Screenshot attached"
                )

            # Enable dragging across the initial empty chat screen.
            # Interactive buttons and input controls remain unaffected.
            self._bind_empty_screen_drag(
                self.empty_wrap
            )

            # Also allow dragging from the main chat background.
            self._bind_empty_screen_drag(
                self.body_stack
            )

            self._attach_resize_grip(self.container)


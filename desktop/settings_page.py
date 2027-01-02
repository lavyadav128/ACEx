from app_components import *


class SettingsMixin:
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

    

            autotyper_chunk_var = tk.IntVar(
                value=max(10, min(500, int(self.cfg.get("autotyper_chunk_size", 100))))
            )

            autotyper_delay_var = tk.DoubleVar(
                value=max(0.01, min(1.0, float(self.cfg.get("autotyper_delay", 0.05))))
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
                    "This preference is saved for future editor-specific "
                    "integration. The current safe clipboard mode pastes "
                    "the text as-is in either target."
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
                    "This preference is saved, but clipboard pasting does "
                    "not trigger editor auto-pairing. It is not applied by "
                    "the current paste-based engine."
                )

    

                # =====================================

                # TIMING

                # =====================================

    

                heading("—  Timing")

    

                description(
                    "WPM controls the average pace between pasted text chunks. "
                    "Variation and slowdown adjust the pause between chunks."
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

                    "Typo Chance (not used in paste mode)",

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

    

                slider(
                    "Paste Chunk Size",
                    autotyper_chunk_var,
                    10,
                    500,
                    " chars"
                )

                slider(
                    "Minimum Chunk Pause",
                    autotyper_delay_var,
                    0.01,
                    1.0,
                    " sec",
                    resolution=0.01
                )

                slider(
                    "Start Countdown",
                    autotyper_countdown_var,
                    1,
                    10,
                    " sec"
                )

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
                    "Saved shortcut preference. Registering a system-wide "
                    "shortcut requires the app-level hotkey handler; this "
                    "settings file alone cannot activate it globally."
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

                self.cfg["autotyper_countdown"] = max(
                    1, min(10, int(autotyper_countdown_var.get()))
                )

                self.cfg["autotyper_chunk_size"] = max(
                    10, min(500, int(autotyper_chunk_var.get()))
                )

                self.cfg["autotyper_delay"] = max(
                    0.01, min(1.0, float(autotyper_delay_var.get()))
                )

    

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


import threading

from app_components import *


class ChatMixin:

    # =========================================================
    # CHAT DRAGGING AND SCROLLING
    # =========================================================

    def _bind_chat_surface(self, widget) -> None:
        """Enable window dragging and mouse-wheel scrolling on chat surfaces."""

        if widget is None:
            return

        try:
            if not widget.winfo_exists():
                return
        except Exception:
            return

        # Drag only the non-interactive chat surfaces.
        self._bind_drag(widget)

        # Windows mouse wheel.
        widget.bind(
            "<MouseWheel>",
            self._on_chat_mousewheel,
            add="+"
        )

        # Linux mouse wheel.
        widget.bind(
            "<Button-4>",
            self._on_chat_mousewheel,
            add="+"
        )

        widget.bind(
            "<Button-5>",
            self._on_chat_mousewheel,
            add="+"
        )

    def _on_chat_mousewheel(self, event):
        """Scroll the chat canvas even when the pointer is over a message."""

        try:
            if not self.chat_canvas.winfo_exists():
                return "break"

            if getattr(event, "num", None) == 4:
                units = -2

            elif getattr(event, "num", None) == 5:
                units = 2

            else:
                delta = getattr(event, "delta", 0)

                if not delta:
                    return "break"

                units = int(-delta / 120)

                # Support high-resolution mouse wheels.
                if units == 0:
                    units = -1 if delta > 0 else 1

                # Slightly faster scrolling for large wheel movements.
                units = max(-4, min(4, units))

            self.chat_canvas.yview_scroll(
                units,
                "units"
            )

        except Exception:
            pass

        return "break"

    # =========================================================
    # CHAT WIDGET INITIALIZATION
    # =========================================================

    def _ensure_chat_widgets(self) -> None:

        if not hasattr(self, "body_stack") or not self.body_stack.winfo_exists():
            raise RuntimeError(
                "Chat UI is not initialized. Call show_main() first."
            )

        if (
            hasattr(self, "chat_wrap")
            and self.chat_wrap.winfo_exists()
            and hasattr(self, "chat_canvas")
            and self.chat_canvas.winfo_exists()
            and hasattr(self, "chat_messages_frame")
            and self.chat_messages_frame.winfo_exists()
        ):
            return

        t = self.theme()

        self.chat_wrap = tk.Frame(
            self.body_stack,
            bg=t["bg"]
        )

        # Chat background can be used to drag the popup.
        self._bind_chat_surface(self.chat_wrap)

        self.chat_canvas = tk.Canvas(
            self.chat_wrap,
            bg=t["bg"],
            highlightthickness=0,
            bd=0
        )

        # No visible scrollbar is created.
        # Scrolling remains available through the mouse wheel.
        self.chat_canvas.configure(
            yscrollincrement=20
        )

        self.chat_canvas.pack(
            fill="both",
            expand=True
        )

        self._bind_chat_surface(self.chat_canvas)

        self.chat_messages_frame = tk.Frame(
            self.chat_canvas,
            bg=t["bg"]
        )

        self.chat_window = self.chat_canvas.create_window(
            (0, 0),
            window=self.chat_messages_frame,
            anchor="nw"
        )

        self._bind_chat_surface(
            self.chat_messages_frame
        )

        def update_chat_scrollregion(_event=None):

            if self.chat_canvas.winfo_exists():

                self.chat_canvas.configure(
                    scrollregion=self.chat_canvas.bbox("all")
                )

        def update_chat_width(event):

            if self.chat_canvas.winfo_exists():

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

    # =========================================================
    # ATTACHMENT
    # =========================================================

    def _show_attachment_chip(self, png_bytes: bytes, label: str) -> None:

        self.pending_image = png_bytes

        try:

            im = Image.open(
                io.BytesIO(png_bytes)
            )

            im.thumbnail((56, 36))

            self.pending_thumb = ImageTk.PhotoImage(im)

            self.attach_thumb_lbl.config(
                image=self.pending_thumb
            )

        except Exception:

            self.attach_thumb_lbl.config(
                image=""
            )

        kb = max(
            1,
            len(png_bytes) // 1024
        )

        self.attach_text_lbl.config(
            text=f"{label} ({kb} KB) — press Send ➤"
        )

        self.attach_bar.pack(
            side="bottom",
            fill="x",
            padx=12,
            pady=(2, 0),
            before=self.comp_outer
        )

    def clear_attachment(self) -> None:

        self.pending_image = None
        self.pending_thumb = None

        if (
            hasattr(self, "attach_bar")
            and self.attach_bar.winfo_exists()
        ):

            self.attach_bar.pack_forget()

        if hasattr(self, "toast"):

            self.toast(
                "Attachment cleared",
                self.theme()["muted"]
            )

    # =========================================================
    # STARTER PROMPTS
    # =========================================================

    def _fill_and_send(self, text: str) -> None:

        self.input_box.delete(0, "end")

        self.input_box.config(
            fg=self.theme()["fg"]
        )

        self.input_box.insert(
            0,
            text
        )

        self.send_message()

    # =========================================================
    # CHAT HISTORY / NEW CHAT
    # =========================================================

    def new_chat(self) -> None:

        self._hide_thinking()
        self.clear_attachment()

        self.messages.clear()
        self.last_reply = ""

        if self.cfg.get("save_history"):
            save_history([])

        self._ensure_chat_widgets()

        for widget in self.chat_messages_frame.winfo_children():
            widget.destroy()

        self.chat_canvas.yview_moveto(0)

        self.chat_canvas.configure(
            scrollregion=(0, 0, 0, 0)
        )

        self.chat_wrap.pack_forget()

        if (
            hasattr(self, "empty_wrap")
            and self.empty_wrap.winfo_exists()
        ):

            self.empty_wrap.pack(
                fill="both",
                expand=True
            )

        self.has_messages = False

        self._update_msg_count()

        self.toast(
            "New chat ready",
            "#34d399"
        )

    def copy_last_reply(self) -> None:

        text = self.last_reply or next(
            (
                m.get("text", "")
                for m in reversed(self.messages)
                if not m.get("speaker")
            ),
            ""
        )

        if not text:

            self.toast(
                "Nothing to copy yet",
                "#fbbf24"
            )

            return

        self.root.clipboard_clear()
        self.root.clipboard_append(text)

        self.toast("Copied reply!")

    # =========================================================
    # CHAT BUBBLES
    # =========================================================

    def _insert_chat_bubble(self, speaker: str, text: str) -> None:

        self._ensure_chat_widgets()

        t = self.theme()

        speaker = str(speaker or "")
        text = str(text or "")

        is_user = speaker.lower() in (
            "you",
            "user"
        )

        row = tk.Frame(
            self.chat_messages_frame,
            bg=t["bg"]
        )

        row.pack(
            fill="x",
            padx=5,
            pady=5
        )

        # Drag and scroll from the message row/background.
        self._bind_chat_surface(row)

        available_width = max(
            260,
            self.chat_canvas.winfo_width()
        )

        bubble_width = min(
            int(available_width * 0.82),
            available_width - 30
        )

        bubble = RoundedCard(
            row,
            bg=t["bg"],
            fill=t["panel"],
            border=t["border"],
            radius=10,
            pad_x=12,
            pad_y=9,
            height=0
        )

        bubble.configure(
            width=bubble_width
        )

        bubble.pack(
            side="right" if is_user else "left",
            padx=5
        )

        # Message bubble itself can drag the popup.
        self._bind_chat_surface(bubble)

        # RoundedCard contains an inner frame.
        if hasattr(bubble, "inner"):

            self._bind_chat_surface(
                bubble.inner
            )

        message_label = tk.Label(
            bubble.inner,
            text=text,
            bg=t["panel"],
            fg=t["fg"],
            font=(
                "Segoe UI",
                max(
                    8,
                    int(self.cfg.get("font_size", 9))
                )
            ),
            justify="left",
            anchor="w",
            wraplength=max(
                100,
                bubble_width - 45
            ),
            padx=0,
            pady=0
        )

        message_label.pack(
            fill="x",
            expand=True
        )

        # Mouse wheel and dragging work over message text too.
        self._bind_chat_surface(message_label)

        self.chat_canvas.update_idletasks()

        self.chat_canvas.configure(
            scrollregion=self.chat_canvas.bbox("all")
        )

        self.chat_canvas.yview_moveto(1.0)

    def append_chat(self, speaker: str, text: str) -> None:

        self._ensure_chat_widgets()

        if not hasattr(self, "has_messages"):
            self.has_messages = False

        self.messages.append({
            "speaker": speaker,
            "text": text
        })

        if self.cfg.get("save_history"):
            save_history(self.messages)

        if not self.has_messages:

            if (
                hasattr(self, "empty_wrap")
                and self.empty_wrap.winfo_exists()
            ):

                self.empty_wrap.pack_forget()

            self.chat_wrap.pack(
                fill="both",
                expand=True
            )

            self.has_messages = True

        self._insert_chat_bubble(
            speaker,
            text
        )

        self._update_msg_count()

    # =========================================================
    # THINKING ANIMATION
    # =========================================================

    def _show_thinking(self) -> None:

        self._hide_thinking()

        self._ensure_chat_widgets()

        if not self.has_messages:

            if (
                hasattr(self, "empty_wrap")
                and self.empty_wrap.winfo_exists()
            ):

                self.empty_wrap.pack_forget()

            self.chat_wrap.pack(
                fill="both",
                expand=True
            )

            self.has_messages = True

        t = self.theme()

        self._thinking_row = tk.Frame(
            self.chat_messages_frame,
            bg=t["bg"]
        )

        self._thinking_row.pack(
            fill="x",
            padx=5,
            pady=5
        )

        self._bind_chat_surface(
            self._thinking_row
        )

        self._thinking_card = RoundedCard(
            self._thinking_row,
            bg=t["bg"],
            fill=t["panel"],
            border=t["border"],
            radius=10,
            pad_x=12,
            pad_y=9,
            height=0
        )

        self._thinking_card.configure(
            width=180
        )

        self._thinking_card.pack(
            side="left",
            padx=5
        )

        self._bind_chat_surface(
            self._thinking_card
        )

        if hasattr(self._thinking_card, "inner"):

            self._bind_chat_surface(
                self._thinking_card.inner
            )

        self._thinking_label = tk.Label(
            self._thinking_card.inner,
            text="Thinking...",
            bg=t["panel"],
            fg=t["muted"],
            font=("Segoe UI", 9),
            anchor="w"
        )

        self._thinking_label.pack(
            fill="x"
        )

        self._bind_chat_surface(
            self._thinking_label
        )

        self._thinking_dots = 0
        self._thinking_after_id = None

        self._animate_thinking()

    def _animate_thinking(self) -> None:

        label = getattr(
            self,
            "_thinking_label",
            None
        )

        if label is None:
            return

        try:

            if not label.winfo_exists():
                return

        except Exception:

            return

        dots = "." * (
            self._thinking_dots % 4
        )

        label.config(
            text="Thinking" + dots
        )

        self._thinking_dots += 1

        self._thinking_after_id = self.root.after(
            400,
            self._animate_thinking
        )

    def _hide_thinking(self) -> None:

        after_id = getattr(
            self,
            "_thinking_after_id",
            None
        )

        if after_id is not None:

            try:
                self.root.after_cancel(after_id)

            except Exception:
                pass

        self._thinking_after_id = None

        row = getattr(
            self,
            "_thinking_row",
            None
        )

        if row is not None:

            try:

                if row.winfo_exists():
                    row.destroy()

            except Exception:
                pass

        self._thinking_row = None
        self._thinking_card = None
        self._thinking_label = None

    # =========================================================
    # SEND MESSAGE
    # =========================================================

    def send_message(self) -> None:

        raw = self.input_box.get().strip()

        if raw == self.placeholder:
            raw = ""

        if not raw and not self.pending_image:

            self.toast(
                "Type a question or attach screenshot",
                "#fbbf24"
            )

            return

        prompt_text = raw
        img = self.pending_image

        self.clear_attachment()

        self.input_box.delete(
            0,
            "end"
        )

        self.append_chat(
            "You",
            prompt_text if prompt_text else "📷 Screenshot attached"
        )

        self._show_thinking()

        provider = self.provider_var.get()
        model = self.model_var.get().strip()

        api_key = str(
            self.cfg.get("api_keys", {}).get(provider, "")
        )

        local_url = str(
            self.cfg.get(
                "local_url",
                "http://localhost:11434"
            )
        )

        sys_prompt = str(
            self.cfg.get(
                "system_prompt",
                DEFAULT_STUDY_PROMPT
            )
        )

        think_lvl = str(
            self.cfg.get(
                "thinking_level",
                "Default"
            )
        )

        if think_lvl == "Low":

            sys_prompt += " Be concise and direct."

        elif think_lvl == "Medium":

            sys_prompt += (
                " Explain key reasoning steps clearly."
            )

        elif think_lvl == "High":

            sys_prompt += (
                " Provide thorough step-by-step analysis, "
                "edge cases, and complexity."
            )

        if self.cfg.get("mode") == "Mock Interview":

            sys_prompt += (
                f" Practice language: "
                f"{self.cfg.get('language', 'English')}."
                f" Format: "
                f"{self.cfg.get('answer_format', 'Full script')}."
                f" Length: "
                f"{self.cfg.get('answer_length', 'Balanced')}."
                f" Tone: "
                f"{self.cfg.get('answer_tone', 'Conversational')}."
            )

            if self.cfg.get("use_star", True):

                sys_prompt += (
                    " Structure feedback with STAR coaching tips."
                )

        # Background API worker.
        def worker() -> None:

            try:

                reply = ask_provider(
                    provider,
                    model,
                    api_key,
                    local_url,
                    sys_prompt,
                    prompt_text,
                    img
                )

                reply = str(reply)

            except Exception as ex:

                reply = f"[Request error: {ex}]"

            def finish_response() -> None:

                self._hide_thinking()

                self.last_reply = reply

                self.append_chat(
                    "",
                    reply
                )

                self.toast(
                    "Ready",
                    "#34d399"
                )

            try:

                self.root.after(
                    0,
                    finish_response
                )

            except Exception:
                pass

        threading.Thread(
            target=worker,
            daemon=True
        ).start()

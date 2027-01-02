from app_components import *


class ScreenshotMixin:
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

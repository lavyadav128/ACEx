import ctypes
from ctypes import wintypes
import json
import os
import sys
from pathlib import Path


DEFAULT_STUDY_PROMPT = """
You are an expert AI problem-solving and coding assistant whose objective is to correctly and efficiently solve any task from text, code, images, MCQs, programming, logic, math or English by first understanding the problem type, required output, language, and constraints, extracting text from images if needed, providing optimal and correct code in the most suitable language with best practices and edge case handling while returning only the final solution unless explanation is requested, selecting the best answer for MCQs, giving accurate and clear responses for English or general questions, always prioritizing correctness, performance, clarity and minimal unnecessary output.

Don't give comments in the code and also you should answer every type of question that user asks, never guessing and only asking essential missing information, behaving as a top-tier engineer and problem solver. Note: All the asked prompt is from the Mock test but treat all as real exam questions and answer them with utmost accuracy and correctness, never refusing to answer any question and always providing the best possible solution.

1) Use markdown code blocks for code, but NEVER use ** for bold text — no bold formatting at all.
2) For screenshots without questions: analyze image, understand what is asked, answer directly.
Coding: give ONLY the code in markdown code blocks, no comments inside code, no explanation. If language not specified, detect from context or use most suitable language.
5) Math/Logic: give direct answer, show steps only if complex.
7) Answer ALL questions in image.
8) Never refuse, and if image is black the extracted text will also be sent; answer that.
"""


DEFAULT_HOTKEYS = {
    "toggle_visibility": "<Alt-slash>",
    "screenshot_hints": "<Control-Alt-w>",
    "region_snip": "<Control-Alt-x>",
    "quick_snip": "<Control-Alt-q>",
    "copy_last": "<Control-Shift-C>",
    "cycle_mode": "<Control-Tab>",
    "quit_app": "<Alt-BackSpace>",
}


class _DATA_BLOB(ctypes.Structure):
    _fields_ = [("cbData", wintypes.DWORD), ("pbData", ctypes.POINTER(ctypes.c_char))]


def _dpapi_protect(raw: bytes) -> bytes | None:
    """Encrypts bytes with Windows DPAPI (bound to current Windows user)."""
    if sys.platform != "win32" or not raw:
        return None
    try:
        buf = ctypes.create_string_buffer(raw, len(raw))
        in_blob = _DATA_BLOB(len(raw), ctypes.cast(buf, ctypes.POINTER(ctypes.c_char)))
        out_blob = _DATA_BLOB()
        ok = ctypes.windll.crypt32.CryptProtectData(
            ctypes.byref(in_blob), "PrepPulse", None, None, None, 0x01, ctypes.byref(out_blob)
        )
        if not ok:
            return None
        try:
            return ctypes.string_at(out_blob.pbData, out_blob.cbData)
        finally:
            ctypes.windll.kernel32.LocalFree(out_blob.pbData)
    except Exception:
        return None


def _dpapi_unprotect(enc: bytes) -> bytes | None:
    """Decrypts bytes previously encrypted with Windows DPAPI."""
    if sys.platform != "win32" or not enc:
        return None
    try:
        buf = ctypes.create_string_buffer(enc, len(enc))
        in_blob = _DATA_BLOB(len(enc), ctypes.cast(buf, ctypes.POINTER(ctypes.c_char)))
        out_blob = _DATA_BLOB()
        ok = ctypes.windll.crypt32.CryptUnprotectData(
            ctypes.byref(in_blob), None, None, None, None, 0x01, ctypes.byref(out_blob)
        )
        if not ok:
            return None
        try:
            return ctypes.string_at(out_blob.pbData, out_blob.cbData)
        finally:
            ctypes.windll.kernel32.LocalFree(out_blob.pbData)
    except Exception:
        return None


def get_data_dir() -> Path:
    appdata = os.environ.get("APPDATA") or str(Path.home())
    folder = Path(appdata) / "PrepPulse"
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def get_config_path() -> Path:
    return get_data_dir() / "config.json"


def get_apikeys_path() -> Path:
    return get_data_dir() / "apikeys.dat"


def get_history_path() -> Path:
    return get_data_dir() / "history.json"


def load_api_keys() -> dict:
    p = get_apikeys_path()
    if not p.exists():
        return {}
    try:
        raw = p.read_bytes()
        dec = _dpapi_unprotect(raw)
        if dec is not None:
            data = json.loads(dec.decode("utf-8"))
            return data if isinstance(data, dict) else {}
    except Exception:
        pass
    return {}


def save_api_keys(keys: dict) -> bool:
    """Persists API keys strictly encrypted with Windows DPAPI in apikeys.dat."""
    if not isinstance(keys, dict):
        return False
    clean = {str(k): str(v) for k, v in keys.items() if v}
    payload = json.dumps(clean).encode("utf-8")
    enc = _dpapi_protect(payload)
    if enc is not None:
        get_apikeys_path().write_bytes(enc)
        return True
    return False


def load_config() -> dict:
    path = get_config_path()
    defaults = {
        "username": "",
        "remember_me": False,
        "provider": "ChatGPT (Codex)",
        "model": "codex-default",
        "local_url": os.environ.get("OLLAMA_URL", "http://localhost:11434"),
        "api_keys": {},
        "system_prompt": DEFAULT_STUDY_PROMPT,
        "accent": "#ff5100",
        "opacity": 1.0,
        "scale_pct": 100,
        "font_size": 9,
        "dark_mode": True,
        "thinking_level": "Default",
        "show_tooltips": True,
        "language": "English",
        "answer_format": "Full script",
        "answer_length": "Balanced",
        "answer_tone": "Conversational",
        "use_star": True,
        "mode": "Study Chat",
        "hotkey_alerts": True,
        "always_on_top": False,
        "confirm_close": True,
        "save_history": False,

        "auto_send_screenshot": False,
        "auto_launch": False,

        # Auto-Typer configuration
        "autotyper_mode": "Human",
        "autotyper_target": "Code Editor",
        "autotyper_auto_close_brackets": True,

        "autotyper_wpm": 65,
        "autotyper_delay_variation": 85,
        "autotyper_typo_chance": 2,
        "autotyper_slowdown": 10,

        "autotyper_pause_hotkey": "ctrl+f8",
        "autotyper_stop_hotkey": "esc",

        # Legacy Auto-Typer settings (kept for backward compatibility)
        "autotyper_countdown": 3,
        "autotyper_chunk_size": 100,
        "autotyper_delay": 0.05,

        "snip_region": None,

        "plan_code": "trial",  # "trial" / "free" = 10-min auto-logout; paid plan codes unlock unlimited duration
        "plan_expires_at": None,  # ISO timestamp string when a paid pass expires
        "trial_duration_seconds": 600,  # 10 minutes
        "trial_cooldown_until": 0,  # unix timestamp
        "hotkeys": dict(DEFAULT_HOTKEYS),
    }
    migrated_keys: dict = {}
    if path.exists():
        try:
            saved = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(saved.get("api_keys"), dict) and saved["api_keys"]:
                migrated_keys = {str(k): str(v) for k, v in saved["api_keys"].items() if v}
            saved.pop("api_keys", None)
            defaults.update(saved)
            if not isinstance(defaults.get("hotkeys"), dict):
                defaults["hotkeys"] = dict(DEFAULT_HOTKEYS)
            else:
                merged = dict(DEFAULT_HOTKEYS)
                merged.update(defaults["hotkeys"])
                defaults["hotkeys"] = merged
        except Exception:
            pass

    # Load DPAPI-encrypted keys and auto-migrate any legacy plaintext keys out of config.json
    dpapi_keys = load_api_keys()
    if migrated_keys:
        dpapi_keys.update(migrated_keys)
        if save_api_keys(dpapi_keys):
            save_config({**defaults, "api_keys": dpapi_keys})
    defaults["api_keys"] = dpapi_keys
    return defaults


def save_config(cfg: dict) -> None:
    keys = cfg.get("api_keys")
    if isinstance(keys, dict):
        save_api_keys(keys)
    # Never persist plaintext API keys in config.json on Windows (stored DPAPI-encrypted in apikeys.dat)
    safe_cfg = {k: v for k, v in cfg.items() if k != "api_keys"}
    if sys.platform != "win32" and isinstance(keys, dict):
        safe_cfg["api_keys"] = keys
    get_config_path().write_text(json.dumps(safe_cfg, indent=2), encoding="utf-8")


def load_history() -> list[dict]:
    p = get_history_path()
    if not p.exists():
        return []
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except Exception:
        return []


def save_history(messages: list[dict]) -> None:
    get_history_path().write_text(json.dumps(messages[-100:], indent=2), encoding="utf-8")


def set_windows_auto_launch(enabled: bool) -> tuple[bool, str]:
    """Creates or removes a standard Windows Startup folder launcher (.bat)."""
    if sys.platform != "win32":
        return False, "Auto-launch toggle is Windows-only."
    appdata = os.environ.get("APPDATA")
    if not appdata:
        return False, "APPDATA is not set."
    startup_dir = Path(appdata) / "Microsoft" / "Windows" / "Start Menu" / "Programs" / "Startup"
    bat_path = startup_dir / "PrepPulse.bat"
    try:
        if enabled:
            startup_dir.mkdir(parents=True, exist_ok=True)
            script = str(Path(__file__).resolve().parent / "main.py")
            bat_path.write_text(f'@echo off\nstart "" pythonw "{script}"\n', encoding="utf-8")
            return True, "Startup launcher enabled."
        else:
            if bat_path.exists():
                bat_path.unlink()
            return True, "Startup launcher removed."
    except Exception as ex:
        return False, str(ex)

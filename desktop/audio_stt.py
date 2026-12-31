"""
Real Windows WASAPI Loopback (System Audio) + Microphone Capture & STT Engine
- Captures speaker/headphone output directly via PyAudioWPatch WASAPI loopback (no virtual cables needed)
- Captures microphone input via standard PyAudioWPatch input devices
- RMS silence/pause detection driven by user's `silence_delay` setting (0.5s - 3.0s)
- Multi-provider Speech-to-Text: Groq Whisper, OpenAI Whisper, Deepgram, Gemini, ElevenLabs, Auto fallback
- Encodes WAV strictly in memory (zero temp audio files left on disk)
"""

from __future__ import annotations

import base64
import io
import threading
import time
import wave
from typing import Callable

import numpy as np
import requests

LANG_CODES = {
    "Auto detect": None,
    "English": "en",
    "Hindi": "hi",
    "Hinglish": "en",
    "Spanish": "es",
    "French": "fr",
    "German": "de",
    "Portuguese": "pt",
    "Arabic": "ar",
    "Mandarin": "zh",
    "Japanese": "ja",
    "Russian": "ru",
}


def has_audio_backend() -> bool:
    try:
        import pyaudiowpatch  # noqa: F401
        return True
    except Exception:
        return False


def resolve_device(source_label: str):
    """Returns (pyaudio_instance, device_info_dict) for system loopback or microphone."""
    import pyaudiowpatch as pa

    p = pa.PyAudio()
    try:
        want_mic = "mic" in source_label.lower() or "headset" in source_label.lower()
        if want_mic:
            info = p.get_default_input_device_info()
            return p, info
        # System output via native Windows WASAPI loopback
        wasapi = p.get_host_api_info_by_type(pa.paWASAPI)
        default_speakers = p.get_device_info_by_index(wasapi["defaultOutputDevice"])
        if default_speakers.get("isLoopbackDevice"):
            return p, default_speakers
        for loopback in p.get_loopback_device_info_generator():
            if default_speakers["name"] in loopback["name"]:
                return p, loopback
        # Fallback: first available loopback device
        for loopback in p.get_loopback_device_info_generator():
            return p, loopback
        raise RuntimeError("No Windows WASAPI loopback device found.")
    except Exception:
        p.terminate()
        raise


def list_detected_devices() -> list[str]:
    if not has_audio_backend():
        return []
    import pyaudiowpatch as pa

    out: list[str] = []
    p = pa.PyAudio()
    try:
        for d in p.get_loopback_device_info_generator():
            out.append(f"Loopback: {d['name']}")
    except Exception:
        pass
    finally:
        p.terminate()
    return out


def pcm_to_wav_bytes(frames: list[bytes], channels: int, sample_rate: int, sampwidth: int = 2) -> bytes:
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(max(1, channels))
        wf.setsampwidth(sampwidth)
        wf.setframerate(int(sample_rate))
        wf.writeframes(b"".join(frames))
    return buf.getvalue()


def _chunk_rms(pcm_bytes: bytes) -> float:
    if not pcm_bytes:
        return 0.0
    arr = np.frombuffer(pcm_bytes, dtype=np.int16)
    if arr.size == 0:
        return 0.0
    return float(np.sqrt(np.mean(arr.astype(np.float32) ** 2))) / 32768.0


def pick_stt_key(api_keys: dict, provider_name: str) -> tuple[str, str]:
    """Resolves (canonical_provider, api_key) supporting 'Auto' fallback."""
    pn = provider_name.lower()
    mapping = [
        ("groq", api_keys.get("Groq", "")),
        ("openai", api_keys.get("OpenAI", "")),
        ("deepgram", api_keys.get("Deepgram", "")),
        ("gemini", api_keys.get("Gemini", "")),
        ("elevenlabs", api_keys.get("ElevenLabs", "")),
    ]
    if "auto" not in pn:
        for key_id, val in mapping:
            if key_id in pn:
                return key_id, str(val or "").strip()
        if "speechmatics" in pn:
            return "speechmatics", str(api_keys.get("Speechmatics", "")).strip()
        if "gladia" in pn:
            return "gladia", str(api_keys.get("Gladia", "")).strip()
        return pn, ""
    for key_id, val in mapping:
        if str(val or "").strip():
            return key_id, str(val).strip()
    return "none", ""


def transcribe_wav(wav_bytes: bytes, stt_provider: str, spoken_language: str, api_keys: dict) -> str:
    """Transcribes in-memory WAV bytes using the selected Speech-to-Text provider."""
    if len(wav_bytes) < 2000:
        return ""
    provider_id, key = pick_stt_key(api_keys, stt_provider)
    lang_code = LANG_CODES.get(spoken_language)

    if provider_id == "none" or not key:
        raise RuntimeError(
            f"No API key saved for Speech provider '{stt_provider}'. "
            "Open Settings → App → API keys and add a Groq (free!), OpenAI, Deepgram, or Gemini key."
        )

    if provider_id == "groq":
        data = {"model": "whisper-large-v3-turbo", "response_format": "json"}
        if lang_code:
            data["language"] = lang_code
        r = requests.post(
            "https://api.groq.com/openai/v1/audio/transcriptions",
            headers={"Authorization": f"Bearer {key}"},
            files={"file": ("audio.wav", wav_bytes, "audio/wav")},
            data=data,
            timeout=25,
        )
        r.raise_for_status()
        return str(r.json().get("text", "")).strip()

    if provider_id == "openai":
        data = {"model": "whisper-1", "response_format": "json"}
        if lang_code:
            data["language"] = lang_code
        r = requests.post(
            "https://api.openai.com/v1/audio/transcriptions",
            headers={"Authorization": f"Bearer {key}"},
            files={"file": ("audio.wav", wav_bytes, "audio/wav")},
            data=data,
            timeout=25,
        )
        r.raise_for_status()
        return str(r.json().get("text", "")).strip()

    if provider_id == "deepgram":
        params = {"model": "nova-2", "smart_format": "true"}
        if lang_code:
            params["language"] = lang_code
        r = requests.post(
            "https://api.deepgram.com/v1/listen",
            headers={"Authorization": f"Token {key}", "Content-Type": "audio/wav"},
            params=params,
            data=wav_bytes,
            timeout=25,
        )
        r.raise_for_status()
        alts = r.json().get("results", {}).get("channels", [{}])[0].get("alternatives", [{}])
        return str(alts[0].get("transcript", "")).strip()

    if provider_id == "gemini":
        b64 = base64.b64encode(wav_bytes).decode("ascii")
        prompt = "Transcribe the spoken question verbatim. Output ONLY the transcript text."
        if spoken_language and spoken_language != "Auto detect":
            prompt += f" Language hint: {spoken_language}."
        r = requests.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={key}",
            json={
                "contents": [
                    {
                        "parts": [
                            {"text": prompt},
                            {"inline_data": {"mime_type": "audio/wav", "data": b64}},
                        ]
                    }
                ]
            },
            timeout=25,
        )
        r.raise_for_status()
        parts = r.json().get("candidates", [{}])[0].get("content", {}).get("parts", [])
        return " ".join(p.get("text", "") for p in parts).strip()

    if provider_id == "elevenlabs":
        data = {"model_id": "scribe_v1"}
        if lang_code:
            data["language_code"] = lang_code
        r = requests.post(
            "https://api.elevenlabs.io/v1/speech-to-text",
            headers={"xi-api-key": key},
            files={"file": ("audio.wav", wav_bytes, "audio/wav")},
            data=data,
            timeout=30,
        )
        r.raise_for_status()
        return str(r.json().get("text", "")).strip()

    raise RuntimeError(
        f"Provider '{stt_provider}' requires a streaming WebSocket SDK; use Auto, Groq, OpenAI, Deepgram, Gemini, or ElevenLabs."
    )


class AudioListener:
    """
    Threaded Windows WASAPI loopback / microphone recorder.
    - mode='manual': records continuously until stop() returns the WAV bytes.
    - mode='auto':   monitors RMS energy and invokes `on_segment(wav_bytes)` after `silence_delay` seconds of pause.
    """

    def __init__(
        self,
        source_label: str,
        mode: str = "manual",
        silence_delay: float = 1.0,
        rms_threshold: float = 0.012,
        on_segment: Callable[[bytes], None] | None = None,
        on_error: Callable[[str], None] | None = None,
    ) -> None:
        self.source_label = source_label
        self.mode = mode
        self.silence_delay = max(0.4, min(4.0, float(silence_delay)))
        self.rms_threshold = float(rms_threshold)
        self.on_segment = on_segment
        self.on_error = on_error

        self._stop_evt = threading.Event()
        self._thread: threading.Thread | None = None
        self._frames: list[bytes] = []
        self._channels = 2
        self._rate = 48000

    @property
    def running(self) -> bool:
        return self._thread is not None and self._thread.is_alive()

    def start(self) -> None:
        if self.running:
            return
        self._stop_evt.clear()
        self._frames = []
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def stop(self) -> bytes | None:
        self._stop_evt.set()
        if self._thread:
            self._thread.join(timeout=2.5)
        self._thread = None
        if self.mode == "manual" and self._frames:
            wav = pcm_to_wav_bytes(self._frames, self._channels, self._rate)
            self._frames = []
            return wav
        return None

    def _run(self) -> None:
        import pyaudiowpatch as pa

        p = None
        stream = None
        try:
            p, dev = resolve_device(self.source_label)
            self._channels = max(1, int(dev.get("maxInputChannels", 2)))
            self._rate = int(dev.get("defaultSampleRate", 48000))
            chunk = 1024

            stream = p.open(
                format=pa.paInt16,
                channels=self._channels,
                rate=self._rate,
                frames_per_buffer=chunk,
                input=True,
                input_device_index=int(dev["index"]),
            )

            buf: list[bytes] = []
            speaking = False
            last_voice_ts = 0.0
            max_seg_seconds = 20.0
            seg_start = 0.0

            while not self._stop_evt.is_set():
                try:
                    avail = stream.get_read_available()
                    if avail < chunk:
                        time.sleep(0.015)
                        continue
                    data = stream.read(chunk, exception_on_overflow=False)
                except Exception:
                    time.sleep(0.02)
                    continue

                if self.mode == "manual":
                    self._frames.append(data)
                    continue

                # Auto mode: RMS energy + silence_delay segmentation
                rms = _chunk_rms(data)
                now = time.time()
                if rms >= self.rms_threshold:
                    if not speaking:
                        speaking = True
                        seg_start = now
                        buf = []
                    last_voice_ts = now
                    buf.append(data)
                elif speaking:
                    buf.append(data)
                    silent_for = now - last_voice_ts
                    if silent_for >= self.silence_delay or (now - seg_start) >= max_seg_seconds:
                        speaking = False
                        if len(buf) > 8 and self.on_segment:
                            wav = pcm_to_wav_bytes(buf, self._channels, self._rate)
                            self.on_segment(wav)
                        buf = []
        except Exception as ex:
            if self.on_error:
                self.on_error(str(ex))
        finally:
            try:
                if stream:
                    stream.stop_stream()
                    stream.close()
            except Exception:
                pass
            try:
                if p:
                    p.terminate()
            except Exception:
                pass

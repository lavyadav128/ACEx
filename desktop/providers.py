import base64
import shutil
import subprocess
from pathlib import Path
import requests

PROVIDER_BASE_URLS = {
    "OpenAI": "https://api.openai.com/v1/chat/completions",
    "Gemini": "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions",
    "Groq": "https://api.groq.com/openai/chat/completions",
    "Perplexity": "https://api.perplexity.ai/chat/completions",
    "Mistral": "https://api.mistral.ai/v1/chat/completions",
    "DeepSeek": "https://api.deepseek.com/v1/chat/completions",
    "OpenRouter": "https://openrouter.ai/api/v1/chat/completions",
    "Kimi": "https://api.moonshot.ai/v1/chat/completions",
    "xAI": "https://api.x.ai/v1/chat/completions",
    "NVIDIA": "https://integrate.api.nvidia.com/v1/chat/completions",
}

DEFAULT_MODELS = {
    "ChatGPT (Codex)": "codex-default",
    "OpenAI": "gpt-4o-mini",
    "Gemini": "gemini-2.0-flash",
    "Claude": "claude-3-5-sonnet-latest",
    "Groq": "llama-3.3-70b-versatile",
    "Perplexity": "sonar",
    "Mistral": "mistral-small-latest",
    "DeepSeek": "deepseek-chat",
    "OpenRouter": "openai/gpt-4o-mini",
    "Kimi": "moonshot-v1-8k",
    "xAI": "grok-2-latest",
    "NVIDIA": "meta/llama-3.1-70b-instruct",
    "Ollama": "llama3.1",
    "Telegram": "Study Relay Bot",
}

MODEL_PRESETS = {
    "ChatGPT (Codex)": ["codex-default", "o4-mini", "gpt-5"],
    "OpenAI": ["gpt-4o-mini", "gpt-4o", "o3-mini"],
    "Gemini": ["gemini-2.0-flash", "gemini-2.5-pro-preview-03-25"],
    "Claude": ["claude-3-5-sonnet-latest", "claude-3-5-haiku-latest"],
    "Groq": ["llama-3.3-70b-versatile", "llama-3.1-8b-instant"],
    "Perplexity": ["sonar", "sonar-pro"],
    "Mistral": ["mistral-small-latest", "mistral-large-latest"],
    "DeepSeek": ["deepseek-chat", "deepseek-reasoner"],
    "OpenRouter": ["openai/gpt-4o-mini", "anthropic/claude-3.5-sonnet"],
    "Kimi": ["moonshot-v1-8k", "moonshot-v1-32k"],
    "xAI": ["grok-2-latest"],
    "NVIDIA": ["meta/llama-3.1-70b-instruct"],
    "Ollama": ["llama3.1", "qwen2.5-coder", "deepseek-r1"],
    "Telegram": ["Study Relay Bot"],
}


def get_codex_status() -> dict:
    """Checks whether the user's official OpenAI Codex CLI is installed and linked."""
    exe = shutil.which("codex")
    auth_file = Path.home() / ".codex" / "auth.json"
    return {
        "installed": bool(exe),
        "exe": exe or "",
        "linked": bool(auth_file.exists()),
        "auth_path": str(auth_file),
    }


def ask_codex_cli(
    model: str,
    system_prompt: str,
    user_text: str,
    image_png_bytes: bytes | None = None,
) -> str:
    """Runs the user's own authenticated official OpenAI Codex CLI session (supports screenshots + web search)."""
    import tempfile

    st = get_codex_status()
    if not st["installed"]:
        return (
            "[OpenAI Codex CLI not found]\n"
            "Install it with: npm install -g @openai/codex\n"
            "Then open Settings -> CHATGPT (CODEX) & API KEYS -> Link ChatGPT (Codex)."
        )
    if not st["linked"]:
        return (
            "[ChatGPT / Codex is not linked yet]\n"
            "Open Settings -> CHATGPT (CODEX) & API KEYS -> Link ChatGPT (Codex) to sign in via OpenAI."
        )

    tmp_dir = Path(tempfile.gettempdir())
    out_file = tmp_dir / "preppulse_codex_last.txt"
    img_file = tmp_dir / "preppulse_codex_shot.png"
    try:
        if out_file.exists():
            out_file.unlink()
        if img_file.exists():
            img_file.unlink()
    except Exception:
        pass

    has_img = False
    if image_png_bytes:
        try:
            img_file.write_bytes(image_png_bytes)
            has_img = True
        except Exception:
            has_img = False

    if has_img:
        prompt = (
            f"Instructions: {system_prompt}\n\n"
            f"An image screenshot is attached. Carefully inspect the screenshot and directly answer the user's question.\n"
            f"Do NOT reply with just 'Understood'.\n\n"
            f"User question: {user_text}"
        )
    else:
        prompt = (
            f"Instructions: {system_prompt}\n\n"
            f"Answer the user's question directly and helpfully. Do NOT reply with just 'Understood'.\n\n"
            f"User question: {user_text}"
        )

    cmd = [
        st["exe"],
        "exec",
        "--skip-git-repo-check",
        "--ephemeral",
        "--sandbox", "read-only",
        "--web-search", "live",
        "--color", "never",
        "-o", str(out_file),
    ]
    if model and model != "codex-default":
        cmd.extend(["-m", model])
    if has_img:
        cmd.extend(["-i", str(img_file)])
    cmd.append("-")  # read prompt cleanly from stdin (avoids Windows CMD escaping bugs!)

    try:
        proc = subprocess.run(
            cmd,
            input=prompt,
            capture_output=True,
            text=True,
            timeout=120,
            encoding="utf-8",
            errors="replace",
            cwd=str(tmp_dir),
        )
        file_reply = out_file.read_text(encoding="utf-8", errors="replace").strip() if out_file.exists() else ""
        out = file_reply or (proc.stdout or "").strip()
        err = (proc.stderr or "").strip()
        if proc.returncode != 0 and not out:
            return f"[Codex CLI error (code {proc.returncode})]: {err[:600] or 'Unknown error'}"
        return out or err or "[Codex CLI returned an empty response.]"
    except subprocess.TimeoutExpired:
        return "[Codex CLI timed out after 120s.]"
    except Exception as ex:
        return f"[Could not invoke Codex CLI: {ex}]"
    finally:
        try:
            if img_file.exists():
                img_file.unlink()
        except Exception:
            pass


def ask_provider(
    provider: str,
    model: str,
    api_key: str,
    local_url: str,
    system_prompt: str,
    user_text: str,
    image_png_bytes: bytes | None = None,
) -> str:
    if provider == "ChatGPT (Codex)":
        return ask_codex_cli(model, system_prompt, user_text, image_png_bytes=image_png_bytes)

    if provider == "Telegram":
        return "[Telegram Study Relay: configure your bot token in Dashboard -> Telegram to forward study notes.]"

    if provider == "Ollama":
        url = f"{local_url.rstrip('/')}/api/chat"
        msg: dict = {"role": "user", "content": user_text}
        if image_png_bytes:
            msg["images"] = [base64.b64encode(image_png_bytes).decode("ascii")]
        r = requests.post(
            url,
            json={
                "model": model,
                "stream": False,
                "messages": [{"role": "system", "content": system_prompt}, msg],
            },
            timeout=60,
        )
        r.raise_for_status()
        return r.json()["message"]["content"]

    if not api_key:
        return f"[No API key set for {provider}. Open Settings -> API KEYS & SIGN-IN or link ChatGPT (Codex).]"

    if provider == "Gemini":
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
        parts: list = [{"text": f"{system_prompt}\n\n{user_text}"}]
        if image_png_bytes:
            parts.append({
                "inline_data": {
                    "mime_type": "image/png",
                    "data": base64.b64encode(image_png_bytes).decode("ascii"),
                }
            })
        r = requests.post(url, json={"contents": [{"parts": parts}]}, timeout=60)
        r.raise_for_status()
        return r.json()["candidates"][0]["content"]["parts"][0]["text"]

    if provider == "Claude":
        content: list = [{"type": "text", "text": user_text}]
        if image_png_bytes:
            content.append({
                "type": "image",
                "source": {
                    "type": "base64",
                    "media_type": "image/png",
                    "data": base64.b64encode(image_png_bytes).decode("ascii"),
                },
            })
        r = requests.post(
            "https://api.anthropic.com/v1/messages",
            headers={
                "x-api-key": api_key,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json",
            },
            json={
                "model": model,
                "max_tokens": 1024,
                "system": system_prompt,
                "messages": [{"role": "user", "content": content}],
            },
            timeout=60,
        )
        r.raise_for_status()
        return r.json()["content"][0]["text"]

    endpoint = PROVIDER_BASE_URLS.get(provider)
    if not endpoint:
        return f"Unsupported provider: {provider}"

    user_content: str | list = user_text
    if image_png_bytes:
        b64 = base64.b64encode(image_png_bytes).decode("ascii")
        user_content = [
            {"type": "text", "text": user_text},
            {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{b64}"}},
        ]

    r = requests.post(
        endpoint,
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        json={
            "model": model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_content},
            ],
        },
        timeout=60,
    )
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"]

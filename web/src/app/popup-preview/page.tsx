"use client";

import { useState } from "react";
import { ArrowUpRight, MessageSquare, Moon, Pin, Plus, Scissors, Scan, Camera, Play, Settings, Sun, X, Send } from "lucide-react";

const PROVIDERS = [
  "ChatGPT (Codex)", "OpenAI", "Gemini", "Claude", "Groq", "Perplexity",
  "Mistral", "DeepSeek", "OpenRouter", "Kimi", "xAI", "NVIDIA", "Ollama", "Telegram",
];

export default function PopupPreviewPage() {
  const [dark, setDark] = useState(true);
  const [provider, setProvider] = useState("ChatGPT (Codex)");
  const [ddOpen, setDdOpen] = useState(false);
  const [mode, setMode] = useState<"study" | "interview">("study");
  const [settingsOpen, setSettingsOpen] = useState(false);

  return (
    <div className="flex min-h-screen flex-col items-center justify-center bg-slate-950 p-6">
      <p className="mb-4 text-xs text-slate-400">
        Interactive browser preview of the PrepPulse Desktop Popup — tell me any pixel/spacing/feature tweak you want!
      </p>

      <div className={`relative flex h-[530px] w-[370px] flex-col overflow-hidden rounded-xl border ${dark ? "border-[#2a2a33] bg-[#08080a] text-zinc-100" : "border-slate-300 bg-white text-slate-900"} shadow-2xl`}>
        {/* Slim Header */}
        <div className="flex items-center justify-between px-3 py-2">
          <div className="flex items-center gap-1.5 text-[11px] font-bold">
            <span>PrepPulse ({mode === "interview" ? "Interview" : "Trial"})</span>
            <span className="font-mono text-[9.5px] font-semibold text-zinc-400">09:42 left</span>
          </div>
          <div className="flex items-center gap-1.5">
            <button onClick={() => setDark((v) => !v)} className="flex h-4 w-8 items-center rounded-full border border-[#2a2a33] bg-[#18181e] px-0.5">
              <span className={`flex h-3 w-3 items-center justify-center rounded-full transition ${dark ? "translate-x-3.5 bg-zinc-200 text-black" : "bg-[#e85d22] text-white"}`}>
                {dark ? <Moon className="h-2 w-2" /> : <Sun className="h-2 w-2" />}
              </span>
            </button>
            <Pin className="h-3 w-3 text-zinc-400" />
            <span className="flex h-4 w-4 items-center justify-center rounded border border-[#2a2a33] bg-[#111115]">
              <X className="h-2.5 w-2.5" />
            </span>
          </div>
        </div>
        <div className="h-px bg-[#6e3418]" />

        {!settingsOpen ? (
          <>
            {/* Provider + Model Dropdown Row */}
            <div className="relative grid grid-cols-2 gap-2 px-2.5 py-2">
              <button
                onClick={() => setDdOpen((v) => !v)}
                className="flex items-center justify-between rounded-[7px] border border-[#6e3418] bg-[#111115] px-2.5 py-1 text-[11px] text-zinc-100"
              >
                <span className="truncate">{provider}</span>
                <span className="text-[9px]">▾</span>
              </button>
              <div className="flex items-center justify-between rounded-[7px] border border-[#6e3418] bg-[#111115] px-2.5 py-1 text-[11px] text-zinc-100">
                <span className="truncate">codex-default</span>
                <span className="text-[9px]">▾</span>
              </div>

              {ddOpen && (
                <div className="absolute left-2.5 top-10 z-20 max-h-56 w-[185px] overflow-y-auto rounded-lg border border-[#6e3418] bg-[#111115] p-1 shadow-2xl">
                  {PROVIDERS.map((p) => {
                    const sel = p === provider;
                    return (
                      <button
                        key={p}
                        onClick={() => { setProvider(p); setDdOpen(false); }}
                        className={`flex w-full items-center justify-between rounded px-2 py-1 text-left text-[11px] ${
                          sel ? "border-l-2 border-[#e85d22] bg-[#2b160d] font-semibold text-[#e85d22]" : "text-zinc-200 hover:bg-[#18181e]"
                        }`}
                      >
                        {p}
                        {sel && <span>✓</span>}
                      </button>
                    );
                  })}
                </div>
              )}
            </div>

            {/* Center Card */}
            <div className="flex flex-1 items-center justify-center px-3.5">
              <div className="w-full rounded-[10px] border border-[#26262e] bg-[#101014] p-3">
                {mode === "study" ? (
                  <div className="space-y-1.5 text-[10px]">
                    {[
                      ["Toggle Visibility", "Alt + /", false],
                      ["Screenshot + Hints", "Ctrl + Alt + W", false],
                      ["Region Snip", "Ctrl + Alt + X", false],
                      ["Quick Snip", "Ctrl + Alt + Q", false],
                      ["Copy Last Reply", "Ctrl + Shift + C", false],
                      ["Cycle Mode", "Ctrl + Tab", false],
                      ["Quit the App", "Alt + Backspace", true],
                    ].map(([lbl, key, acc]) => (
                      <div key={String(lbl)} className="flex items-center justify-between">
                        <span className={acc ? "text-[#e85d22]" : "text-zinc-400"}>{lbl}</span>
                        <span className={`rounded border px-1.5 py-0.5 font-mono text-[9px] ${acc ? "border-[#6e3418] text-[#e85d22]" : "border-[#2a2a33] bg-[#18181e] text-zinc-200"}`}>
                          {key}
                        </span>
                      </div>
                    ))}
                  </div>
                ) : (
                  <div className="space-y-1.5">
                    <p className="text-[9.5px] font-bold uppercase text-[#e85d22]">Mock Interview Coach</p>
                    <p className="text-[10px] text-zinc-400">English · Full script · Conversational · STAR</p>
                    {["Tell me about yourself", "Walk me through a tricky bug", "System design practice"].map((q) => (
                      <div key={q} className="rounded-lg border border-[#2a2a33] bg-[#18181e] px-2.5 py-1.5 text-[11px] text-zinc-200">{q}</div>
                    ))}
                  </div>
                )}
              </div>
            </div>

            {/* Composer */}
            <div className="px-2.5 pb-1.5">
              <div className="flex items-center justify-between rounded-lg border border-[#2a2a33] bg-[#101014] px-2.5 py-2">
                <span className="text-[11px] text-zinc-500">Type your question and press Ctrl+Enter</span>
                <Send className="h-3 w-3 text-zinc-400" />
              </div>
            </div>

            {/* 7 Crisp Vector Icons */}
            <div className="flex items-center justify-around px-2.5 py-1.5 text-[#e85d22]">
              <Plus className="h-3.5 w-3.5 cursor-pointer" />
              <Scissors className="h-3.5 w-3.5 cursor-pointer" />
              <Scan className="h-3.5 w-3.5 cursor-pointer" />
              <Camera className="h-3.5 w-3.5 cursor-pointer" />
              <Play className="h-3.5 w-3.5 cursor-pointer fill-[#e85d22]" />
              <MessageSquare className="h-3.5 w-3.5 cursor-pointer" onClick={() => setMode((m) => (m === "study" ? "interview" : "study"))} />
              <Settings className="h-3.5 w-3.5 cursor-pointer" onClick={() => setSettingsOpen(true)} />
            </div>

            {/* Ultra-Clean Footer */}
            <div className="flex items-center justify-between px-2.5 pb-2 text-[9px] text-zinc-500">
              <span className="text-emerald-400">● Ready</span>
              <span>Alt+/ Hide/Show · Alt+Bksp Quit · Ctrl+Arrows Move</span>
              <span className="font-mono">v1.0.0</span>
            </div>
          </>
        ) : (
          <div className="flex flex-1 flex-col gap-1.5 overflow-y-auto p-2.5">
            <div className="flex items-center justify-between pb-1">
              <span className="text-xs font-bold text-[#e85d22]">Settings</span>
              <button onClick={() => setSettingsOpen(false)} className="rounded border border-[#6e3418] px-2.5 py-0.5 text-[11px]">Done</button>
            </div>
            {[
              "CHATGPT (CODEX) & API KEYS", "HOTKEYS", "APPEARANCE", "APP BEHAVIOR",
              "SYSTEM PROMPT", "LOCAL MODEL (Ollama)", "SNIP AREA", "MOCK INTERVIEW", "AUTO LAUNCH",
            ].map((s) => (
              <div key={s} className="flex items-center justify-between rounded-lg border border-[#2a2a33] bg-[#111115] px-2.5 py-1.5 text-[11px] font-semibold text-[#e85d22]">
                <span>{s}</span>
                <ArrowUpRight className="h-3 w-3 text-zinc-500" />
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

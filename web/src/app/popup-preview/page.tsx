"use client";

import { useState } from "react";
import { ChevronDown, MessageSquare, Moon, Pin, Plus, Scissors, Scan, Play, Settings, Sun, X, Send } from "lucide-react";

const PROVIDERS = [
  "ChatGPT (Codex)", "OpenAI", "Gemini", "Claude", "Groq", "Perplexity",
  "Mistral", "DeepSeek", "OpenRouter", "Kimi", "xAI", "NVIDIA", "Ollama", "Telegram",
];

const SETTINGS = [
  { name: "ACTIVE MODE", summary: "Study Chat or Mock Interview", detail: "Choose a workspace for self-study or a mock practice session." },
  { name: "CHATGPT (CODEX) & API KEYS", summary: "Codex and provider connections", detail: "Connect your own provider for study and practice chats. This section stays closed until you open it." },
  { name: "CHAT", summary: "Tooltips and response detail", detail: "Choose how much explanation to show and whether tooltips are enabled." },
  { name: "HOTKEYS", summary: "Visible app shortcuts", detail: "Review and customize shortcuts for screenshots, region selection, new chat, and window controls." },
  { name: "APPEARANCE", summary: "Theme, scale, opacity", detail: "Set the accent color, interface scale, and window opacity." },
  { name: "APP BEHAVIOR", summary: "Pinning and local history", detail: "Choose whether to keep the window on top, confirm close, and save chat history locally." },
  { name: "SYSTEM PROMPT", summary: "Study and practice defaults", detail: "Edit the assistant guidance used for self-study and mock practice." },
  { name: "LOCAL MODEL (Ollama)", summary: "Local provider connection", detail: "Connect and check a local Ollama or compatible model endpoint." },
  { name: "SNIP AREA", summary: "Saved practice capture region", detail: "Set or clear a region for practice screenshots you choose to capture." },
  { name: "MOCK INTERVIEW", summary: "Language, format, STAR coaching", detail: "Set practice language, response style, answer length, and STAR coaching." },
  { name: "AUTO LAUNCH", summary: "Start with Windows", detail: "Choose whether PrepPulse opens when you sign in to Windows." },
];

export default function PopupPreviewPage() {
  const [dark, setDark] = useState(true);
  const [provider, setProvider] = useState("ChatGPT (Codex)");
  const [ddOpen, setDdOpen] = useState(false);
  const [mode, setMode] = useState<"study" | "interview">("study");
  const [settingsOpen, setSettingsOpen] = useState(false);
  const [openSection, setOpenSection] = useState<string | null>(null);
  const [notice, setNotice] = useState("");
  const [draft, setDraft] = useState("");

  const say = (text: string) => setNotice(text);

  return (
    <div className="flex min-h-screen flex-col items-center justify-center bg-slate-950 p-6">
      <div className={`popup-original-cursor relative flex h-[530px] min-h-[400px] w-[370px] min-w-[320px] flex-col resize overflow-hidden rounded-xl border ${dark ? "border-[#2a2a33] bg-[#08080a] text-zinc-100" : "border-slate-300 bg-white text-slate-900"} shadow-2xl`}>
        {/* Slim Header */}
        <div className="flex items-center justify-between px-3 py-2">
          <div className="flex items-center gap-1.5 text-[11px] font-bold">
            <span>PrepPulse ({mode === "interview" ? "Interview" : "Trial"})</span>
            <span className="font-mono text-[9.5px] font-semibold text-zinc-400">09:42 left</span>
          </div>
          <div className="flex items-center gap-1.5">
            <button aria-label="Toggle theme" title="Toggle theme" onClick={() => setDark((v) => !v)} className="flex h-4 w-8 items-center rounded-full border border-[#2a2a33] bg-[#18181e] px-0.5">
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
                    <p className="mb-2 text-[9.5px] font-bold uppercase text-[#e85d22]">Important Shortcuts</p>
                    {[
                      ["Screenshot + Hints", "Ctrl + Alt + W", false],
                      ["Region Snip", "Ctrl + Alt + X", false],
                      ["Quick Snip", "Ctrl + Alt + Q", false],
                      ["New Chat", "Toolbar: chat", false],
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
                    <p className="text-[9.5px] font-bold uppercase text-[#e85d22]">Mock Interview Practice</p>
                    <p className="text-[10px] text-zinc-400">English · Full script · Conversational · STAR</p>
                    {[
                      "Tell me about yourself",
                      "Walk me through a tricky bug",
                      "System design practice",
                    ].map((q) => (
                      <button key={q} onClick={() => say(`Practice prompt selected: ${q}`)} className="w-full rounded-lg border border-[#2a2a33] bg-[#18181e] px-2.5 py-1.5 text-left text-[11px] text-zinc-200">{q}</button>
                    ))}
                  </div>
                )}
              </div>
            </div>

            {notice && <p role="status" className="px-3 text-center text-[9px] text-emerald-400">{notice}</p>}

            {/* Composer */}
            <div className="px-2.5 pb-1.5">
              <div className="flex items-center justify-between rounded-lg border border-[#2a2a33] bg-[#101014] px-2.5 py-2">
                <input aria-label="Practice question" value={draft} onChange={(event) => setDraft(event.target.value)} onKeyDown={(event) => { if (event.key === "Enter") say("Replies stay inside PrepPulse for review."); }} placeholder="Type your question and press Ctrl+Enter" className="min-w-0 flex-1 bg-transparent text-[11px] text-zinc-100 placeholder:text-zinc-500 outline-none cursor-text" />
                <button aria-label="Generate reply in PrepPulse" title="Generate reply in PrepPulse" className="ml-2 cursor-pointer" onClick={() => say("Replies stay inside PrepPulse for review or manual copying.")}><Send className="h-3 w-3 text-zinc-400" /></button>
              </div>
            </div>

            {/* Toolbar: screenshot, snips, generate, new chat, settings */}
            <div className="flex items-center justify-around px-2.5 py-1.5 text-[#e85d22]">
              <button className="cursor-pointer" aria-label="Screenshot + Hints" title="Screenshot + Hints" onClick={() => say("Select a screen region to attach to your practice question.")}><Plus className="h-3.5 w-3.5" /></button>
              <button className="cursor-pointer" aria-label="Select region" title="Select screenshot region" onClick={() => say("Region selection is available in the desktop app.")}><Scissors className="h-3.5 w-3.5" /></button>
              <button className="cursor-pointer" aria-label="Quick snip" title="Quick snip" onClick={() => say("Quick snip is available in the desktop app.")}><Scan className="h-3.5 w-3.5" /></button>
              <button className="cursor-pointer" aria-label="Generate reply in PrepPulse" title="Generate reply in PrepPulse" onClick={() => say("Generate a practice reply in PrepPulse; copy it manually when ready.")}><Play className="h-3.5 w-3.5 fill-[#e85d22]" /></button>
              <button className="cursor-pointer" aria-label="New chat" title="New chat" onClick={() => { setNotice("New chat ready."); setDdOpen(false); }}><MessageSquare className="h-3.5 w-3.5" /></button>
              <button className="cursor-pointer" aria-label="Settings" title="Settings" onClick={() => { setSettingsOpen(true); setOpenSection(null); setNotice(""); }}><Settings className="h-3.5 w-3.5" /></button>
            </div>

            {/* Ultra-Clean Footer */}
            <div className="flex items-center justify-between px-2.5 pb-2 text-[9px] text-zinc-500">
              <span className="text-emerald-400">● Ready</span>
              <span>Alt+/ Hide/Show · Alt+Bksp Quit · Ctrl+Arrows Move</span>
              <span className="font-mono">v1.0.0</span>
            </div>
          </>
        ) : (
          <div className="flex min-h-0 flex-1 flex-col p-2.5">
            <div className="flex items-center justify-between pb-2">
              <span className="text-xs font-bold text-[#e85d22]">Settings</span>
              <button onClick={() => setSettingsOpen(false)} className="rounded border border-[#6e3418] px-2.5 py-0.5 text-[11px]">Done</button>
            </div>
            <div className="no-scrollbar min-h-0 flex-1 space-y-1.5 overflow-y-auto pr-1">
              {SETTINGS.map((section) => {
                const expanded = openSection === section.name;
                return (
                  <div key={section.name} className="overflow-hidden rounded-lg border border-[#2a2a33] bg-[#111115]">
                    <button
                      aria-expanded={expanded}
                      onClick={() => setOpenSection(expanded ? null : section.name)}
                      className="flex w-full items-center justify-between gap-2 px-2.5 py-2 text-left text-[10px] font-semibold text-[#e85d22]"
                    >
                      <span>
                        <span className="block">{section.name}</span>
                        <span className="mt-0.5 block text-[9px] font-normal text-zinc-500">{section.summary}</span>
                      </span>
                      <ChevronDown className={`h-3 w-3 shrink-0 text-zinc-500 transition-transform ${expanded ? "rotate-180" : ""}`} />
                    </button>
                    {expanded && (
                      <div className="border-t border-[#2a2a33] px-2.5 py-2 text-[10px] text-zinc-300">
                        <p>{section.detail}</p>
                        {section.name === "ACTIVE MODE" && (
                          <div className="mt-2 flex gap-2">
                            <button onClick={() => setMode("study")} className={`rounded border px-2 py-1 ${mode === "study" ? "border-[#e85d22] bg-[#2b160d] text-[#e85d22]" : "border-[#2a2a33] text-zinc-300"}`}>Study Chat</button>
                            <button onClick={() => setMode("interview")} className={`rounded border px-2 py-1 ${mode === "interview" ? "border-[#e85d22] bg-[#2b160d] text-[#e85d22]" : "border-[#2a2a33] text-zinc-300"}`}>Mock Interview</button>
                          </div>
                        )}
                        {section.name === "CHATGPT (CODEX) & API KEYS" && (
                          <div className="mt-2 rounded border border-[#2a2a33] bg-[#08080a] px-2 py-1.5 text-[9px] text-zinc-400">Provider linking controls are in the desktop app settings.</div>
                        )}
                      </div>
                    )}
                  </div>
                );
              })}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

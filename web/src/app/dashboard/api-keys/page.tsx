"use client";

import { useState } from "react";
import { ExternalLink, HelpCircle, Trash2 } from "lucide-react";
import { DashboardShell } from "@/components/DashboardShell";
import { AI_PROVIDERS, STT_PROVIDERS } from "@/lib/catalog";

export default function ApiKeysPage() {
  const [tab, setTab] = useState<"ai" | "stt">("ai");
  const [saved, setSaved] = useState<Record<string, string>>({});
  const [draft, setDraft] = useState<Record<string, string>>({});
  const [guideOpen, setGuideOpen] = useState(false);

  const list = tab === "ai" ? AI_PROVIDERS : STT_PROVIDERS;

  const saveKey = async (providerId: string) => {
    const val = (draft[providerId] || "").trim();
    if (!val) return;
    const masked = val.length > 8 ? `${val.slice(0, 4)}••••••••${val.slice(-4)}` : "••••••••";
    setSaved((prev) => ({ ...prev, [providerId]: masked }));
    setDraft((prev) => ({ ...prev, [providerId]: "" }));
    // Optional API persistence when Supabase + ENCRYPTION_KEY_BASE64 are configured:
    await fetch("/api/keys", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ kind: tab, providerId, apiKey: val }),
    }).catch(() => {});
  };

  return (
    <DashboardShell>
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold">API &amp; Speech Keys</h1>
          <p className="text-sm text-slate-500 dark:text-slate-400">Stored encrypted with AES-256-GCM in MongoDB once MONGODB_URI and ENCRYPTION_KEY_BASE64 are set.</p>
        </div>
        <button className="btn-secondary" onClick={() => setGuideOpen(true)}>
          <HelpCircle className="h-4 w-4" /> How do I get a key?
        </button>
      </div>

      <div className="flex gap-2">
        <button onClick={() => setTab("ai")} className={tab === "ai" ? "btn-primary" : "btn-secondary"}>
          AI keys ({AI_PROVIDERS.length})
        </button>
        <button onClick={() => setTab("stt")} className={tab === "stt" ? "btn-primary" : "btn-secondary"}>
          Speech keys ({STT_PROVIDERS.length})
        </button>
      </div>

      <div className="grid gap-4 md:grid-cols-2">
        {list.map((p) => (
          <div key={p.id} className="card space-y-3 p-4">
            <div className="flex items-start justify-between gap-2">
              <div>
                <div className="flex items-center gap-2">
                  <h2 className="font-semibold">{p.name}</h2>
                  {p.badge && <span className="rounded-full bg-brand-500/15 px-2 py-0.5 text-[10px] font-semibold text-brand-400">{p.badge}</span>}
                </div>
                <p className="mt-0.5 text-xs text-slate-400">{p.note}</p>
              </div>
              <a href={p.docsUrl} target="_blank" rel="noreferrer" className="text-xs text-brand-400 hover:underline">
                Get key <ExternalLink className="inline h-3 w-3" />
              </a>
            </div>

            {saved[p.id] ? (
              <div className="flex items-center justify-between rounded-xl border border-emerald-500/30 bg-emerald-500/10 px-3 py-2 text-xs">
                <span className="font-mono text-emerald-300">{saved[p.id]}</span>
                <button onClick={() => setSaved((prev) => { const n = { ...prev }; delete n[p.id]; return n; })} className="text-slate-300 hover:text-red-400">
                  <Trash2 className="h-3.5 w-3.5" />
                </button>
              </div>
            ) : (
              <div className="flex gap-2">
                <input
                  type="password"
                  className="input py-2 text-xs"
                  placeholder={p.placeholder}
                  value={draft[p.id] || ""}
                  onChange={(e) => setDraft((prev) => ({ ...prev, [p.id]: e.target.value }))}
                />
                <button className="btn-primary py-2 text-xs" onClick={() => saveKey(p.id)}>Save</button>
              </div>
            )}
          </div>
        ))}
      </div>

      {guideOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 p-4">
          <div className="card max-w-lg space-y-3 p-6 text-sm text-slate-300">
            <h2 className="text-lg font-bold text-white">Getting Free Practice Keys</h2>
            <p><strong>AI (Free pick):</strong> Create a free account on Groq (`console.groq.com/keys`) or Google AI Studio (`aistudio.google.com/apikey`).</p>
            <p><strong>Speech-to-Text:</strong> Speechmatics offers starter credits, Groq Whisper is free with daily limits, and Gladia supports Hinglish well.</p>
            <p><strong>Security tip:</strong> Rotate or revoke keys anytime in your provider dashboard, and never commit `.env.local` to Git.</p>
            <button className="btn-primary mt-2 w-full" onClick={() => setGuideOpen(false)}>Close</button>
          </div>
        </div>
      )}
    </DashboardShell>
  );
}

"use client";

import { useEffect, useState } from "react";
import { CheckCircle2, Send } from "lucide-react";
import { DashboardShell } from "@/components/DashboardShell";

export default function TelegramPage() {
  const [token, setToken] = useState("");
  const [savedHint, setSavedHint] = useState<string | null>(null);
  const [configured, setConfigured] = useState(false);

  useEffect(() => {
    fetch("/api/telegram")
      .then((r) => r.json())
      .then((d) => {
        if (d?.isConfigured) {
          setConfigured(true);
          setSavedHint(d.botHint || "configured");
        }
      })
      .catch(() => {});
  }, []);

  const save = async () => {
    const trimmed = token.trim();
    if (!trimmed) return;
    const res = await fetch("/api/telegram", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ botToken: trimmed }),
    });
    const data = await res.json();
    if (res.ok) {
      setConfigured(true);
      setSavedHint(data.botHint || "configured");
      setToken("");
    }
  };

  const disconnect = async () => {
    await fetch("/api/telegram", { method: "DELETE" });
    setConfigured(false);
    setSavedHint(null);
  };

  return (
    <DashboardShell>
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <h1 className="text-2xl font-bold">Telegram Integration</h1>
          <p className="text-sm text-slate-500 dark:text-slate-400">
            Optional two-way bot relay for study notes and practice reminders (stored encrypted in MongoDB).
          </p>
        </div>
        <span
          className={`inline-flex items-center gap-1.5 rounded-full px-3 py-1 text-xs font-semibold ${
            configured
              ? "bg-emerald-500/15 text-emerald-600 dark:text-emerald-400"
              : "bg-slate-200 text-slate-600 dark:bg-white/10 dark:text-slate-300"
          }`}
        >
          {configured ? (
            <>
              <CheckCircle2 className="h-3.5 w-3.5" /> Configured ({savedHint})
            </>
          ) : (
            "Not configured"
          )}
        </span>
      </div>

      <div className="card space-y-4 p-6">
        <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300">
          Bot Token from @BotFather
        </label>
        <div className="flex gap-2">
          <input
            type="password"
            className="input"
            placeholder="1234567890:AA-your-bot-token"
            value={token}
            onChange={(e) => setToken(e.target.value)}
          />
          <button className="btn-primary shrink-0" onClick={save}>
            <Send className="h-4 w-4" /> Save Bot Token
          </button>
        </div>
        {configured && (
          <button className="text-xs font-medium text-red-500 hover:underline" onClick={disconnect}>
            Disconnect bot token
          </button>
        )}
      </div>

      <div className="card p-6 text-sm text-slate-600 dark:text-slate-300">
        <h2 className="font-semibold text-slate-900 dark:text-white">How It Works</h2>
        <ol className="mt-3 list-decimal space-y-2 pl-5">
          <li>Create a bot via <code>@BotFather</code> on Telegram.</li>
          <li>Paste the token above (encrypted server-side via <code>ENCRYPTION_KEY_BASE64</code>).</li>
          <li>Connect your webhook to <code>/api/telegram/webhook</code> with <code>TELEGRAM_WEBHOOK_SECRET</code>.</li>
        </ol>
      </div>
    </DashboardShell>
  );
}

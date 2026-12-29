"use client";

import { useState } from "react";
import { Laptop, Trash2 } from "lucide-react";
import { DashboardShell } from "@/components/DashboardShell";

export default function SettingsPage() {
  const [devices, setDevices] = useState([
    { id: "dev-1", label: "Primary Windows 11 PC", os: "Windows 11", version: "v1.0.0", lastSeen: "Just now" },
  ]);
  const [status, setStatus] = useState<string | null>(null);

  const deleteAccount = async () => {
    const res = await fetch("/api/account", { method: "DELETE" });
    const data = await res.json();
    setStatus(data.message || "Account deletion endpoint invoked.");
  };

  return (
    <DashboardShell>
      <div>
        <h1 className="text-2xl font-bold">Settings &amp; Connected Devices</h1>
        <p className="text-sm text-slate-400">Self-service profile, device management, and account deletion.</p>
      </div>

      <section className="card space-y-3 p-6">
        <h2 className="font-semibold">Connected Devices</h2>
        {devices.length === 0 ? (
          <p className="text-sm text-slate-400">No active devices linked.</p>
        ) : (
          devices.map((d) => (
            <div key={d.id} className="flex items-center justify-between rounded-xl border border-white/10 bg-surface-950 px-4 py-3 text-sm">
              <div className="flex items-center gap-3">
                <Laptop className="h-5 w-5 text-brand-400" />
                <div>
                  <p className="font-medium">{d.label}</p>
                  <p className="text-xs text-slate-400">{d.os} · {d.version} · Last seen {d.lastSeen}</p>
                </div>
              </div>
              <button className="btn-secondary py-1.5 text-xs" onClick={() => setDevices((prev) => prev.filter((x) => x.id !== d.id))}>
                Revoke
              </button>
            </div>
          ))
        )}
      </section>

      <section className="card border-red-500/30 p-6">
        <h2 className="font-semibold text-red-400">Delete Account &amp; Data</h2>
        <p className="mt-1 text-sm text-slate-400">
          Permanently removes your profile, uploaded resumes, practice sessions, and encrypted API keys.
        </p>
        <button className="mt-4 inline-flex items-center gap-2 rounded-xl bg-red-600 px-4 py-2 text-sm font-semibold text-white hover:bg-red-700" onClick={deleteAccount}>
          <Trash2 className="h-4 w-4" /> Delete My Account
        </button>
        {status && <p className="mt-3 text-xs text-brand-400">{status}</p>}
      </section>
    </DashboardShell>
  );
}

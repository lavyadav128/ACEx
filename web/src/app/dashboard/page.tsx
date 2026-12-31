"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { ChevronDown, ChevronUp, CheckCircle2, Download, KeyRound, Mic, Send } from "lucide-react";
import { DashboardShell } from "@/components/DashboardShell";
import { BRAND } from "@/lib/brand";

type DashData = {
  authenticated: boolean;
  user?: { username: string; email: string; planCode: string; planExpiresAt: string | null };
  counts?: { aiKeys: number; sttKeys: number; resumes: number };
  activeSession?: { company: string; language: string; format: string; tone: string } | null;
  telegram?: { isConfigured: boolean; botHint: string };
};

export default function DashboardPage() {
  const [tab, setTab] = useState<"companion" | "interview">("companion");
  const [openCmd, setOpenCmd] = useState(false);
  const [openFix, setOpenFix] = useState(false);
  const [installed, setInstalled] = useState(false);
  const [dash, setDash] = useState<DashData | null>(null);

  useEffect(() => {
    fetch("/api/dashboard")
      .then((r) => r.json())
      .then((d) => setDash(d))
      .catch(() => {});
  }, []);

  const username = dash?.user?.username || "there";
  const planCode = dash?.user?.planCode || "free";
  const isPaid = planCode !== "free" && planCode !== "trial";
  const label = tab === "companion" ? "Study Companion" : "Interview Coach";
  const setupZip = tab === "companion" ? "PrepPulse-Setup.zip" : "PrepPulseInterview-Setup.zip";
  const setupExe = tab === "companion" ? "PrepPulse-Setup.exe" : "PrepPulseInterview-Setup.exe";
  const entryScript = tab === "companion" ? "main.py" : "interview_app.py";

  return (
    <DashboardShell>
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="text-3xl font-extrabold tracking-tight sm:text-4xl">
            Hi {username}, let&apos;s get you set up
          </h1>
          <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
            {dash?.user?.email ? `${dash.user.email} · ` : ""}
            {installed ? "You're ready to practice!" : "1 step left. Do the open one first."}
          </p>
        </div>

        <div className="inline-flex rounded-xl border border-slate-200 bg-white p-1 shadow-sm dark:border-white/10 dark:bg-[#0f131c]">
          <button
            onClick={() => setTab("companion")}
            className={`rounded-lg px-4 py-1.5 text-sm font-semibold transition ${
              tab === "companion" ? "bg-slate-100 text-slate-900 dark:bg-white/10 dark:text-white" : "text-slate-500"
            }`}
          >
            {BRAND.name}
          </button>
          <button
            onClick={() => setTab("interview")}
            className={`rounded-lg px-4 py-1.5 text-sm font-semibold transition ${
              tab === "interview" ? "bg-slate-100 text-slate-900 dark:bg-white/10 dark:text-white" : "text-slate-500"
            }`}
          >
            {BRAND.name}Interview
          </button>
        </div>
      </div>

      {/* Live User Account & Interview Summary Cards */}
      <div className="grid gap-4 sm:grid-cols-3">
        <div className="card p-4">
          <div className="flex items-center gap-2 text-xs font-semibold text-slate-500 dark:text-slate-400">
            <KeyRound className="h-4 w-4 text-brand-500" /> SAVED KEYS
          </div>
          <p className="mt-2 text-xl font-extrabold">
            {dash?.counts?.aiKeys ?? 0} AI · {dash?.counts?.sttKeys ?? 0} Speech
          </p>
          <Link href="/dashboard/api-keys" className="mt-1 inline-block text-xs font-semibold text-brand-500 hover:underline">
            Manage keys →
          </Link>
        </div>
        <div className="card p-4">
          <div className="flex items-center gap-2 text-xs font-semibold text-slate-500 dark:text-slate-400">
            <Mic className="h-4 w-4 text-brand-500" /> INTERVIEW SESSION
          </div>
          <p className="mt-2 truncate text-xl font-extrabold">
            {dash?.activeSession?.company || "Not set yet"}
          </p>
          <p className="mt-0.5 text-xs text-slate-500 dark:text-slate-400">
            {dash?.activeSession
              ? `${dash.activeSession.language.toUpperCase()} · ${dash.activeSession.format.replace("_", " ")} · ${dash.counts?.resumes ?? 0} resume(s)`
              : `${dash?.counts?.resumes ?? 0} resume(s) uploaded`}
          </p>
        </div>
        <div className="card p-4">
          <div className="flex items-center gap-2 text-xs font-semibold text-slate-500 dark:text-slate-400">
            <Send className="h-4 w-4 text-brand-500" /> TELEGRAM RELAY
          </div>
          <p className="mt-2 text-xl font-extrabold">
            {dash?.telegram?.isConfigured ? "Connected" : "Not configured"}
          </p>
          <Link href="/dashboard/telegram" className="mt-1 inline-block text-xs font-semibold text-brand-500 hover:underline">
            {dash?.telegram?.isConfigured ? dash.telegram.botHint : "Connect bot →"}
          </Link>
        </div>
      </div>

      <div className="card overflow-hidden">
        <div className="flex items-center justify-between border-b border-slate-200 px-6 py-5 dark:border-white/10">
          <div className="flex items-center gap-3.5">
            <span className="flex h-8 w-8 items-center justify-center rounded-full bg-brand-500 text-sm font-bold text-white">
              {installed ? <CheckCircle2 className="h-5 w-5" /> : "1"}
            </span>
            <h2 className="text-lg font-bold">Install {label} on your PC</h2>
          </div>
          <ChevronUp className="h-5 w-5 text-slate-400" />
        </div>

        <div className="space-y-5 px-6 py-6 sm:px-14">
          <ol className="list-decimal space-y-2.5 pl-4 text-sm text-slate-700 dark:text-slate-300">
            <li>Keep <strong>Windows Defender, Tamper Protection, and Smart App Control ON</strong>.</li>
            <li>Download <code className="rounded bg-slate-100 px-1.5 py-0.5 text-xs dark:bg-white/10">{setupZip}</code> and extract it.</li>
            <li>Run <code className="rounded bg-slate-100 px-1.5 py-0.5 text-xs dark:bg-white/10">{setupExe}</code> — it verifies, installs, and opens <strong>{label}</strong> directly.</li>
            <li>Log in with your registered email/username and password — your plan &amp; trial timer sync directly from MongoDB.</li>
          </ol>

          <div className="flex flex-wrap gap-3">
            <a href={`/downloads/${setupZip}`} download={setupZip} className="btn-primary px-6">
              <Download className="h-4 w-4" /> Download {label}
            </a>
            <Link href="/popup-preview" className="btn-secondary px-6">
              Preview Popup UI
            </Link>
            <button onClick={() => setInstalled(true)} className="btn-secondary px-6">
              I&apos;ve installed it
            </button>
          </div>

          <div className="divide-y divide-slate-200 border-t border-slate-200 pt-2 dark:divide-white/10 dark:border-white/10">
            <div>
              <button onClick={() => setOpenCmd((v) => !v)} className="flex w-full items-center justify-between py-3.5 text-left text-sm font-semibold">
                Build &amp; run locally from PowerShell
                {openCmd ? <ChevronUp className="h-4 w-4" /> : <ChevronDown className="h-4 w-4" />}
              </button>
              {openCmd && (
                <pre className="mb-3 overflow-x-auto rounded-xl bg-slate-950 p-3.5 text-xs text-slate-200">
{`cd C:\\Users\\yadav\\OneDrive\\Desktop\\preppulse\\desktop
python ${entryScript}`}
                </pre>
              )}
            </div>
            <div>
              <button onClick={() => setOpenFix((v) => !v)} className="flex w-full items-center justify-between py-3.5 text-left text-sm font-semibold">
                The app won&apos;t open
                {openFix ? <ChevronUp className="h-4 w-4" /> : <ChevronDown className="h-4 w-4" />}
              </button>
              {openFix && (
                <p className="pb-3 text-sm text-slate-600 dark:text-slate-400">
                  Make sure <code className="text-xs">npm run dev</code> is running for login verification, and run <code className="text-xs">pip install -r requirements.txt</code> inside <code className="text-xs">desktop/</code>.
                </p>
              )}
            </div>
          </div>
        </div>
      </div>

      <div className="card flex flex-wrap items-center justify-between gap-4 px-6 py-5">
        <div>
          <p className="text-sm font-bold">
            Your plan: <span className="uppercase text-brand-500">{planCode}</span>
            {isPaid && dash?.user?.planExpiresAt ? ` (expires ${new Date(dash.user.planExpiresAt).toLocaleDateString()})` : " (10-min trial sessions with auto-logout)"}
          </p>
          <p className="text-xs text-slate-500 dark:text-slate-400">
            Interview Coach is free forever. Upgrade for unlimited desktop session duration.
          </p>
        </div>
        <Link href="/dashboard/plans" className="btn-secondary">See plans</Link>
      </div>
    </DashboardShell>
  );
}

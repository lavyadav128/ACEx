import Link from "next/link";
import { CheckCircle2, Download, Laptop, MessageSquare, ShieldCheck } from "lucide-react";
import { SiteHeader } from "@/components/SiteHeader";
import { SiteFooter } from "@/components/SiteFooter";
import { BRAND } from "@/lib/brand";

export default function AssistantPage() {
  return (
    <>
      <SiteHeader />
      <main className="mx-auto max-w-5xl px-4 py-14 sm:px-6">
        <div className="text-center">
          <span className="rounded-full border border-brand-500/30 bg-brand-500/10 px-3 py-1 text-xs font-semibold text-brand-400">
            Windows Desktop Study Companion · {BRAND.companionVersion}
          </span>
          <h1 className="mt-4 text-4xl font-extrabold">Your visible side-by-side AI study companion</h1>
          <p className="mx-auto mt-3 max-w-2xl text-slate-300">
            Review practice screenshots, organize interview cue cards, connect local Ollama models, and customize your workspace theme — with full transparency and zero security tampering.
          </p>
          <div className="mt-7 flex justify-center gap-3">
            <Link href="/dashboard" className="btn-primary">
              <Download className="h-4 w-4" /> Get Setup Wizard
            </Link>
            <Link href="/pricing" className="btn-secondary">View Plans</Link>
          </div>
        </div>

        <div className="mt-14 grid gap-6 md:grid-cols-3">
          <div className="card p-6">
            <Laptop className="h-6 w-6 text-brand-400" />
            <h3 className="mt-3 font-semibold">Clean WinForms Setup Popup</h3>
            <p className="mt-2 text-sm text-slate-400">
              Edition picker (Study Companion / Interview Coach), 5-step progress rail, live log, SHA-256 verification, desktop shortcut, and clean uninstaller.
            </p>
          </div>
          <div className="card p-6">
            <MessageSquare className="h-6 w-6 text-brand-400" />
            <h3 className="mt-3 font-semibold">Rich Practice Workspace</h3>
            <p className="mt-2 text-sm text-slate-400">
              Switch between Chat Q&A, Mock Interview coaching, screenshot-based hints, local Ollama models, and optional Telegram study reminders.
            </p>
          </div>
          <div className="card p-6">
            <ShieldCheck className="h-6 w-6 text-brand-400" />
            <h3 className="mt-3 font-semibold">Respects Windows Security</h3>
            <p className="mt-2 text-sm text-slate-400">
              Never disables Defender, never adds %TEMP% exclusions, and stays visibly shown in standard window captures.
            </p>
          </div>
        </div>

        <div className="card mt-12 p-6">
          <h2 className="font-semibold">Included Preferences</h2>
          <ul className="mt-4 grid gap-2 text-sm text-slate-300 sm:grid-cols-2">
            {[
              "Appearance: accent color, interface scale, window opacity",
              "Editable study system prompt with Reset to Default",
              "14 cloud AI providers + Ollama/LM Studio/vLLM local URL",
              "Mock interview mode with 12 languages & STAR toggle",
              "Manual screenshot / region study capture (visible)",
              "Clear token usage counter for hosted passes",
            ].map((item) => (
              <li key={item} className="flex items-start gap-2">
                <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-emerald-400" />
                {item}
              </li>
            ))}
          </ul>
        </div>
      </main>
      <SiteFooter />
    </>
  );
}

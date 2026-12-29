"use client";

import Link from "next/link";
import { useState } from "react";
import { ArrowRight, Code2, Globe, Mic, ShieldCheck, Sparkles } from "lucide-react";
import { SiteHeader } from "@/components/SiteHeader";
import { SiteFooter } from "@/components/SiteFooter";
import { AI_PROVIDERS, LANGUAGES, STT_PROVIDERS } from "@/lib/catalog";

const SAMPLE_QUESTIONS = [
  {
    q: "Tell me about a performance bottleneck you fixed.",
    full: "At my previous project, API p95 latency spiked above 900ms during peak traffic. I profiled PostgreSQL queries, added a composite index plus Redis read-through caching for hot records, and cut p95 latency to 140ms while dropping DB CPU usage by 60%.",
    cues: "Situation: p95 > 900ms peak · Task: cut latency without scaling DB · Action: EXPLAIN ANALYZE + composite index + Redis cache · Result: 140ms p95, -60% CPU.",
    hinglish: "Peak traffic pe hamari API ka p95 latency 900ms cross kar raha tha. Maine PostgreSQL query profiling ki, composite index add kiya aur Redis caching lagayi — usse latency 140ms aa gayi aur DB CPU 60% kam ho gaya.",
  },
  {
    q: "Why should we hire you for this backend role?",
    full: "I enjoy turning messy reliability problems into boring, observable systems. I've built Node.js APIs backed by PostgreSQL and Redis queues, and I care about clear contracts, tests, and fast feedback loops.",
    cues: "Strength: reliability + observability · Proof: Node.js + Postgres + Redis · Fit: clean contracts & fast iteration.",
    hinglish: "Mujhe complex reliability problems ko simple aur observable systems mein convert karna pasand hai. Maine Node.js, PostgreSQL aur Redis ke saath production APIs banayi hain aur testing pe focus rakhta hoon.",
  },
];

export default function HomePage() {
  const [qIdx, setQIdx] = useState(0);
  const [mode, setMode] = useState<"full" | "cues" | "hinglish">("full");

  return (
    <>
      <SiteHeader />
      <main className="mx-auto max-w-6xl px-4 py-14 sm:px-6">
        <section className="grid items-center gap-10 lg:grid-cols-2">
          <div>
            <span className="inline-flex items-center gap-1.5 rounded-full border border-brand-500/30 bg-brand-500/10 px-3 py-1 text-xs font-semibold text-brand-400">
              <Sparkles className="h-3.5 w-3.5" /> Free AI Interview Practice · Study Only
            </span>
            <h1 className="mt-5 text-4xl font-extrabold tracking-tight sm:text-5xl">
              Practice real interviews built from <span className="text-brand-400">your own resume</span>.
            </h1>
            <p className="mt-4 text-lg text-slate-300">
              Answer out loud first, then compare against structured STAR examples, cue points, or Hinglish practice replies — powered by your own API keys or local Ollama models.
            </p>
            <div className="mt-7 flex flex-wrap gap-3">
              <Link href="/register" className="btn-primary">
                Start practicing free <ArrowRight className="h-4 w-4" />
              </Link>
              <Link href="/assistant" className="btn-secondary">Explore Desktop App</Link>
            </div>
            <p className="mt-4 text-xs text-slate-400">
              Transparent & legitimate: no screen-capture hiding, no proctoring bypasses, and no Defender disabling.
            </p>
          </div>

          <div className="card p-6">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div>
                <p className="text-xs font-semibold uppercase tracking-wider text-brand-400">Interactive Preview</p>
                <p className="text-sm font-semibold">Sample Resume: Backend Developer</p>
              </div>
              <div className="flex gap-1 rounded-xl bg-surface-950 p-1 text-xs">
                {(["full", "cues", "hinglish"] as const).map((m) => (
                  <button
                    key={m}
                    onClick={() => setMode(m)}
                    className={`rounded-lg px-2.5 py-1 capitalize ${mode === m ? "bg-brand-500 text-white" : "text-slate-400 hover:text-white"}`}
                  >
                    {m === "cues" ? "Cue points" : m}
                  </button>
                ))}
              </div>
            </div>

            <div className="mt-4 flex flex-col gap-2">
              {SAMPLE_QUESTIONS.map((item, idx) => (
                <button
                  key={item.q}
                  onClick={() => setQIdx(idx)}
                  className={`rounded-xl border px-3.5 py-2.5 text-left text-sm transition ${
                    qIdx === idx
                      ? "border-brand-500 bg-brand-500/10 text-white"
                      : "border-white/10 bg-surface-950 text-slate-300 hover:border-white/25"
                  }`}
                >
                  {item.q}
                </button>
              ))}
            </div>

            <div className="mt-4 rounded-xl border border-white/10 bg-surface-950 p-4 text-sm leading-relaxed text-slate-200">
              {SAMPLE_QUESTIONS[qIdx][mode]}
            </div>
          </div>
        </section>

        <section className="mt-20 grid gap-5 md:grid-cols-4">
          <div className="card p-5">
            <Mic className="h-6 w-6 text-brand-400" />
            <h3 className="mt-3 font-semibold">Spoken Mock Rounds</h3>
            <p className="mt-1.5 text-sm text-slate-400">Practice with {STT_PROVIDERS.length} speech-to-text providers including Speechmatics, Groq Whisper, and Gladia.</p>
          </div>
          <div className="card p-5">
            <Code2 className="h-6 w-6 text-brand-400" />
            <h3 className="mt-3 font-semibold">Coding Study Hints</h3>
            <p className="mt-1.5 text-sm text-slate-400">Share a practice problem screenshot for step-by-step hints and complexity trade-offs.</p>
          </div>
          <div className="card p-5">
            <Globe className="h-6 w-6 text-brand-400" />
            <h3 className="mt-3 font-semibold">{LANGUAGES.length} Languages</h3>
            <p className="mt-1.5 text-sm text-slate-400">English, Hinglish, Hindi, Spanish, French, German, Japanese, Arabic, and more.</p>
          </div>
          <div className="card p-5">
            <ShieldCheck className="h-6 w-6 text-brand-400" />
            <h3 className="mt-3 font-semibold">Secure by Default</h3>
            <p className="mt-1.5 text-sm text-slate-400">AES-256-GCM key encryption, SHA-256 verified installer, self-service device & account deletion.</p>
          </div>
        </section>

        <section className="mt-20 card p-8">
          <h2 className="text-xl font-bold">Bring your own AI ({AI_PROVIDERS.length} providers) or run locally</h2>
          <div className="mt-4 flex flex-wrap gap-2">
            {AI_PROVIDERS.map((p) => (
              <span key={p.id} className="rounded-lg border border-white/10 bg-surface-950 px-3 py-1.5 text-xs font-medium text-slate-200">
                {p.name}
              </span>
            ))}
            <span className="rounded-lg border border-brand-500/30 bg-brand-500/10 px-3 py-1.5 text-xs font-medium text-brand-400">
              Ollama / LM Studio / Jan / vLLM
            </span>
          </div>
        </section>
      </main>
      <SiteFooter />
    </>
  );
}

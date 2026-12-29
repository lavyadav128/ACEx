"use client";

import { useState } from "react";
import { DashboardShell } from "@/components/DashboardShell";
import { CHANGELOG_ITEMS } from "@/lib/mock-data";

export default function ChangelogPage() {
  const [filter, setFilter] = useState<"all" | "announcement" | "companion" | "interview">("all");
  const [query, setQuery] = useState("");

  const items = CHANGELOG_ITEMS.filter((i) => {
    const matchTab = filter === "all" || i.product === filter;
    const matchQ = !query.trim() || `${i.title} ${i.summary} ${i.highlights.join(" ")}`.toLowerCase().includes(query.toLowerCase());
    return matchTab && matchQ;
  });

  return (
    <DashboardShell>
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold">Changelog</h1>
          <p className="text-sm text-slate-400">Latest product updates across web, desktop companion, and interview coach.</p>
        </div>
        <input className="input max-w-xs" placeholder="Search updates..." value={query} onChange={(e) => setQuery(e.target.value)} />
      </div>

      <div className="flex flex-wrap gap-2">
        {(["all", "announcement", "companion", "interview"] as const).map((f) => (
          <button key={f} onClick={() => setFilter(f)} className={filter === f ? "btn-primary py-1.5 text-xs capitalize" : "btn-secondary py-1.5 text-xs capitalize"}>
            {f === "all" ? "Everything" : f === "companion" ? "Desktop App" : f === "interview" ? "Interview Coach" : "Announcements"}
          </button>
        ))}
      </div>

      <div className="space-y-4">
        {items.map((item) => (
          <article key={item.id} className="card p-5">
            <div className="flex flex-wrap items-center justify-between gap-2 text-xs text-slate-400">
              <span className="rounded-full bg-brand-500/15 px-2.5 py-0.5 font-semibold text-brand-400 capitalize">
                {item.product} {item.version ? `· ${item.version}` : ""}
              </span>
              <span>{item.publishedAt}</span>
            </div>
            <h2 className="mt-2 text-lg font-bold">{item.title}</h2>
            <p className="mt-1 text-sm text-slate-300">{item.summary}</p>
            <ul className="mt-3 list-disc space-y-1 pl-5 text-sm text-slate-400">
              {item.highlights.map((h) => <li key={h}>{h}</li>)}
            </ul>
          </article>
        ))}
      </div>
    </DashboardShell>
  );
}

import Link from "next/link";
import { SiteHeader } from "@/components/SiteHeader";
import { SiteFooter } from "@/components/SiteFooter";

export default function CodingPracticePage() {
  const steps = [
    { title: "1. Attempt the problem first", body: "Open a practice problem on LeetCode, HackerRank, or your own notes and sketch an approach." },
    { title: "2. Capture a study snapshot", body: "Use the desktop companion's manual screenshot tool when you get stuck." },
    { title: "3. Request progressive hints", body: "Ask for intuition, edge cases, and Big-O complexity before looking at a full reference solution." },
    { title: "4. Explain it back", body: "Walk through your final code aloud as if explaining it to an interviewer." },
  ];

  return (
    <>
      <SiteHeader />
      <main className="mx-auto max-w-4xl px-4 py-14 sm:px-6">
        <h1 className="text-3xl font-extrabold">Coding Practice Hints</h1>
        <p className="mt-3 text-slate-300">Learn algorithms, data structures, SQL, and system design through step-by-step explanations.</p>
        <div className="mt-8 grid gap-4 sm:grid-cols-2">
          {steps.map((s) => (
            <div key={s.title} className="card p-5">
              <h2 className="font-semibold text-brand-400">{s.title}</h2>
              <p className="mt-2 text-sm text-slate-300">{s.body}</p>
            </div>
          ))}
        </div>
        <div className="mt-8">
          <Link href="/dashboard" className="btn-primary">Set Up Study Companion</Link>
        </div>
      </main>
      <SiteFooter />
    </>
  );
}

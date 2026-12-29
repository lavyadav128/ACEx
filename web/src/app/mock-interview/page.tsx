import Link from "next/link";
import { SiteHeader } from "@/components/SiteHeader";
import { SiteFooter } from "@/components/SiteFooter";

export default function MockInterviewPage() {
  const steps = [
    { title: "1. Set the target role", body: "Add the company, job description, resume, and optional reference notes." },
    { title: "2. Pick your style", body: "Select language, answer format (full script, key points, or bullets), length, tone, and STAR coaching." },
    { title: "3. Answer out loud first", body: "Record your own response before reviewing the structured example." },
    { title: "4. Compare & refine", body: "Spot missing metrics, tighten your story, and repeat until confident." },
  ];

  return (
    <>
      <SiteHeader />
      <main className="mx-auto max-w-4xl px-4 py-14 sm:px-6">
        <h1 className="text-3xl font-extrabold">Mock Interview Practice</h1>
        <p className="mt-3 text-slate-300">Structured behavioral, HR, and resume deep-dive preparation built strictly for legitimate practice.</p>
        <div className="mt-8 grid gap-4 sm:grid-cols-2">
          {steps.map((s) => (
            <div key={s.title} className="card p-5">
              <h2 className="font-semibold text-brand-400">{s.title}</h2>
              <p className="mt-2 text-sm text-slate-300">{s.body}</p>
            </div>
          ))}
        </div>
        <div className="mt-8">
          <Link href="/dashboard/interview" className="btn-primary">Open Interview Prep Hub</Link>
        </div>
      </main>
      <SiteFooter />
    </>
  );
}

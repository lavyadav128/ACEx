"use client";

import { useState } from "react";
import { FileText, Plus, Trash2, Upload } from "lucide-react";
import { DashboardShell } from "@/components/DashboardShell";
import { LANGUAGES } from "@/lib/catalog";
import { DemoDoc, DemoSession, INITIAL_DOCS, INITIAL_SESSIONS } from "@/lib/mock-data";

export default function InterviewPrepPage() {
  const [sessions, setSessions] = useState<DemoSession[]>(INITIAL_SESSIONS);
  const [docs, setDocs] = useState<DemoDoc[]>(INITIAL_DOCS);
  const [modalOpen, setModalOpen] = useState(false);
  const [step, setStep] = useState<1 | 2>(1);
  const [form, setForm] = useState<Omit<DemoSession, "id" | "createdAt">>({
    company: "",
    jobDescription: "",
    resumeName: docs.find((d) => d.docType === "resume")?.name || "",
    language: "en",
    format: "full",
    length: "balanced",
    tone: "conversational",
    useStar: true,
    naturalFillers: false,
    extraInstructions: "",
    active: true,
  });

  const handleUpload = (docType: "resume" | "reference", fileList: FileList | null) => {
    const file = fileList?.[0];
    if (!file) return;
    if (file.size > 10 * 1024 * 1024) {
      alert("File exceeds the 10 MB limit.");
      return;
    }
    setDocs((prev) => [
      {
        id: `doc-${Date.now()}`,
        docType,
        name: file.name,
        sizeKb: Math.round((file.size / 1024) * 10) / 10,
        words: 0,
        uploadedAt: new Date().toISOString().slice(0, 10),
      },
      ...prev,
    ]);
  };

  const saveSession = () => {
    if (!form.company.trim()) return;
    setSessions((prev) => {
      const updated = form.active ? prev.map((s) => ({ ...s, active: false })) : prev;
      return [{ ...form, id: `sess-${Date.now()}`, createdAt: new Date().toISOString().slice(0, 10) }, ...updated];
    });
    setModalOpen(false);
    setStep(1);
    setForm((f) => ({ ...f, company: "", jobDescription: "", extraInstructions: "" }));
  };

  return (
    <DashboardShell>
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold">Interview Prep</h1>
          <p className="text-sm text-slate-400">Manage practice sessions, resumes, and reference documents.</p>
        </div>
        <button className="btn-primary" onClick={() => setModalOpen(true)}>
          <Plus className="h-4 w-4" /> New session
        </button>
      </div>

      <section className="card p-5">
        <h2 className="font-semibold">Practice Sessions ({sessions.length})</h2>
        <div className="mt-4 space-y-3">
          {sessions.map((s) => (
            <div key={s.id} className="flex flex-wrap items-start justify-between gap-3 rounded-xl border border-white/10 bg-surface-950 p-4">
              <div>
                <div className="flex items-center gap-2">
                  <p className="font-semibold">{s.company}</p>
                  {s.active && <span className="rounded-full bg-emerald-500/15 px-2 py-0.5 text-[11px] font-semibold text-emerald-400">Active</span>}
                </div>
                <p className="mt-1 text-xs text-slate-400">
                  Resume: {s.resumeName || "None"} · Language: {LANGUAGES.find((l) => l.code === s.language)?.label || s.language} · Created {s.createdAt}
                </p>
                <p className="mt-1.5 text-xs text-brand-400 capitalize">
                  {s.format.replace("_", " ")} · {s.length} · {s.tone} {s.useStar ? "· STAR" : ""} {s.naturalFillers ? "· Natural fillers" : ""}
                </p>
              </div>
              <button
                onClick={() => setSessions((prev) => prev.filter((x) => x.id !== s.id))}
                className="rounded-lg border border-white/10 p-2 text-slate-400 hover:text-red-400"
                title="Delete session"
              >
                <Trash2 className="h-4 w-4" />
              </button>
            </div>
          ))}
        </div>
      </section>

      <div className="grid gap-5 md:grid-cols-2">
        {(["resume", "reference"] as const).map((dtype) => (
          <section key={dtype} className="card p-5">
            <div className="flex items-center justify-between gap-2">
              <div>
                <h2 className="font-semibold">{dtype === "resume" ? "Resumes Library" : "Reference Documents"}</h2>
                <p className="text-xs text-slate-400">PDF, DOCX, TXT, or MD · max 10 MB</p>
              </div>
              <label className="btn-secondary cursor-pointer py-1.5 text-xs">
                <Upload className="h-3.5 w-3.5" /> Upload
                <input type="file" accept=".pdf,.docx,.txt,.md" className="hidden" onChange={(e) => handleUpload(dtype, e.target.files)} />
              </label>
            </div>
            <div className="mt-4 space-y-2">
              {docs.filter((d) => d.docType === dtype).map((d) => (
                <div key={d.id} className="flex items-center justify-between rounded-xl border border-white/10 bg-surface-950 px-3 py-2.5 text-xs">
                  <div className="flex items-center gap-2 truncate">
                    <FileText className="h-4 w-4 shrink-0 text-brand-400" />
                    <span className="truncate font-medium">{d.name}</span>
                    <span className="text-slate-500">{d.sizeKb} KB</span>
                  </div>
                  <button onClick={() => setDocs((prev) => prev.filter((x) => x.id !== d.id))} className="text-slate-400 hover:text-red-400">
                    <Trash2 className="h-3.5 w-3.5" />
                  </button>
                </div>
              ))}
            </div>
          </section>
        ))}
      </div>

      {modalOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 p-4">
          <div className="card w-full max-w-lg p-6">
            <h2 className="text-lg font-bold">New Practice Session · Step {step} of 2</h2>
            {step === 1 ? (
              <div className="mt-4 space-y-3">
                <input className="input" placeholder="Company (e.g. Stripe)" value={form.company} onChange={(e) => setForm({ ...form, company: e.target.value })} />
                <textarea className="input min-h-[100px]" placeholder="Paste job description (optional)" value={form.jobDescription} onChange={(e) => setForm({ ...form, jobDescription: e.target.value })} />
                <select className="input" value={form.resumeName} onChange={(e) => setForm({ ...form, resumeName: e.target.value })}>
                  <option value="">No resume selected</option>
                  {docs.filter((d) => d.docType === "resume").map((d) => (
                    <option key={d.id} value={d.name}>{d.name}</option>
                  ))}
                </select>
                <div className="flex justify-end gap-2 pt-2">
                  <button className="btn-secondary" onClick={() => setModalOpen(false)}>Cancel</button>
                  <button className="btn-primary" onClick={() => setStep(2)}>Next: Answer Style</button>
                </div>
              </div>
            ) : (
              <div className="mt-4 space-y-3 text-sm">
                <select className="input" value={form.language} onChange={(e) => setForm({ ...form, language: e.target.value })}>
                  {LANGUAGES.map((l) => <option key={l.code} value={l.code}>{l.label}</option>)}
                </select>
                <div className="grid grid-cols-3 gap-2">
                  <select className="input" value={form.format} onChange={(e) => setForm({ ...form, format: e.target.value as DemoSession["format"] })}>
                    <option value="full">Full script</option>
                    <option value="key_points">Key points</option>
                    <option value="bullets">Bullets only</option>
                  </select>
                  <select className="input" value={form.length} onChange={(e) => setForm({ ...form, length: e.target.value as DemoSession["length"] })}>
                    <option value="short">Short</option>
                    <option value="balanced">Balanced</option>
                    <option value="detailed">Detailed</option>
                  </select>
                  <select className="input" value={form.tone} onChange={(e) => setForm({ ...form, tone: e.target.value as DemoSession["tone"] })}>
                    <option value="conversational">Conversational</option>
                    <option value="formal">Formal</option>
                  </select>
                </div>
                <label className="flex items-center gap-2"><input type="checkbox" checked={form.useStar} onChange={(e) => setForm({ ...form, useStar: e.target.checked })} /> Use the STAR method</label>
                <label className="flex items-center gap-2"><input type="checkbox" checked={form.naturalFillers} onChange={(e) => setForm({ ...form, naturalFillers: e.target.checked })} /> Natural filler words</label>
                <label className="flex items-center gap-2"><input type="checkbox" checked={form.active} onChange={(e) => setForm({ ...form, active: e.target.checked })} /> Make this the active session</label>
                <textarea className="input min-h-[70px]" placeholder="Extra instructions (optional)" value={form.extraInstructions} onChange={(e) => setForm({ ...form, extraInstructions: e.target.value })} />
                <div className="flex justify-between pt-2">
                  <button className="btn-secondary" onClick={() => setStep(1)}>Back</button>
                  <button className="btn-primary" onClick={saveSession}>Save Session</button>
                </div>
              </div>
            )}
          </div>
        </div>
      )}
    </DashboardShell>
  );
}

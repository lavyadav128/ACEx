"use client";

import { useState } from "react";
import { SiteHeader } from "@/components/SiteHeader";
import { SiteFooter } from "@/components/SiteFooter";
import { BRAND } from "@/lib/brand";

export default function ContactPage() {
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [subject, setSubject] = useState("");
  const [message, setMessage] = useState("");
  const [status, setStatus] = useState<string | null>(null);

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    setStatus("Sending...");
    const res = await fetch("/api/contact", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name, email, subject, message }),
    });
    const data = await res.json();
    setStatus(data.message || (res.ok ? "Message received!" : "Failed to send."));
    if (res.ok) {
      setName("");
      setEmail("");
      setSubject("");
      setMessage("");
    }
  };

  return (
    <>
      <SiteHeader />
      <main className="mx-auto max-w-2xl px-4 py-14 sm:px-6">
        <h1 className="text-3xl font-extrabold">Contact Us</h1>
        <p className="mt-2 text-sm text-slate-400">
          Support: <span className="text-slate-200">{BRAND.supportEmail}</span> · Grievance Officer: <span className="text-slate-200">{BRAND.grievanceEmail}</span>
        </p>

        <form onSubmit={submit} className="card mt-6 space-y-4 p-6">
          <div>
            <label className="mb-1 block text-xs font-medium text-slate-300">Name</label>
            <input className="input" value={name} onChange={(e) => setName(e.target.value)} required />
          </div>
          <div>
            <label className="mb-1 block text-xs font-medium text-slate-300">Email</label>
            <input className="input" type="email" value={email} onChange={(e) => setEmail(e.target.value)} required />
          </div>
          <div>
            <label className="mb-1 block text-xs font-medium text-slate-300">Subject</label>
            <input className="input" value={subject} onChange={(e) => setSubject(e.target.value)} required />
          </div>
          <div>
            <label className="mb-1 block text-xs font-medium text-slate-300">Message ({message.length}/1000)</label>
            <textarea className="input min-h-[120px]" maxLength={1000} value={message} onChange={(e) => setMessage(e.target.value)} required />
          </div>
          <button type="submit" className="btn-primary w-full">Send Message</button>
          {status && <p className="text-sm text-brand-400">{status}</p>}
        </form>
      </main>
      <SiteFooter />
    </>
  );
}

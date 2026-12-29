"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { BRAND } from "@/lib/brand";

export default function ForgotPasswordPage() {
  const [email, setEmail] = useState("");
  const [msg, setMsg] = useState<string | null>(null);

  useEffect(() => {
    const isDark = localStorage.getItem("preppulse-theme") === "dark";
    document.documentElement.classList.toggle("dark", isDark);
  }, []);

  const submit = (e: React.FormEvent) => {
    e.preventDefault();
    setMsg(`Password reset emails require RESEND_API_KEY in web/.env.local. For local dev, contact ${BRAND.supportEmail}.`);
  };

  return (
    <div className="flex min-h-screen items-center justify-center px-4">
      <div className="card w-full max-w-md p-8">
        <h1 className="text-2xl font-bold">Reset Password</h1>
        <form onSubmit={submit} className="mt-5 space-y-4">
          <input className="input" type="email" placeholder="you@example.com" value={email} onChange={(e) => setEmail(e.target.value)} required />
          <button className="btn-primary w-full" type="submit">Send reset link</button>
          {msg && <p className="text-xs text-brand-600 dark:text-brand-400">{msg}</p>}
        </form>
        <p className="mt-5 text-center text-sm text-slate-500">
          <Link href="/login" className="font-semibold text-brand-500 hover:underline">Back to login</Link>
        </p>
      </div>
    </div>
  );
}

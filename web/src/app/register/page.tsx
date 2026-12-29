"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { Sparkles } from "lucide-react";
import { BRAND } from "@/lib/brand";

export default function RegisterPage() {
  const router = useRouter();
  const [username, setUsername] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [confirm, setConfirm] = useState("");
  const [accepted, setAccepted] = useState(false);
  const [msg, setMsg] = useState<string | null>(null);

  useEffect(() => {
    const isDark = localStorage.getItem("preppulse-theme") === "dark";
    document.documentElement.classList.toggle("dark", isDark);
  }, []);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (password !== confirm) {
      setMsg("Passwords do not match.");
      return;
    }
    if (!accepted) {
      setMsg("Please confirm you are 18+ and accept the practice-only terms.");
      return;
    }
    const res = await fetch("/api/auth/register", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username, email, password }),
    });
    const data = await res.json();
    if (!res.ok) {
      setMsg(data.error || "Could not create account.");
      return;
    }
    setMsg(data.message || "Account created! Redirecting...");
    if (data.mode !== "preview") router.push("/dashboard");
  };

  return (
    <div className="flex min-h-screen items-center justify-center px-4 py-10">
      <div className="card relative w-full max-w-[440px] overflow-hidden p-8">
        <div className="absolute inset-x-0 top-0 h-1 bg-gradient-to-r from-brand-400 via-brand-500 to-amber-500" />
        <div className="mb-5 flex items-center justify-center gap-2 text-xl font-extrabold">
          <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-brand-500 text-white">
            <Sparkles className="h-4 w-4" />
          </span>
          {BRAND.name}
        </div>
        <h1 className="text-center text-2xl font-extrabold">Create Your Account</h1>

        <form onSubmit={handleSubmit} className="mt-6 space-y-3.5">
          <input className="input" placeholder="Username (min 3 chars)" value={username} onChange={(e) => setUsername(e.target.value)} required minLength={3} />
          <input className="input" type="email" placeholder="Email address" value={email} onChange={(e) => setEmail(e.target.value)} required />
          <input className="input" type="password" placeholder="Password (min 8 chars)" value={password} onChange={(e) => setPassword(e.target.value)} required minLength={8} />
          <input className="input" type="password" placeholder="Confirm password" value={confirm} onChange={(e) => setConfirm(e.target.value)} required minLength={8} />
          <label className="flex items-start gap-2 pt-1 text-xs text-slate-600 dark:text-slate-300">
            <input type="checkbox" checked={accepted} onChange={(e) => setAccepted(e.target.checked)} className="mt-0.5" />
            <span>
              I am 18+ and agree to the <Link href="/terms" className="text-brand-500 underline">Terms</Link>, <Link href="/privacy" className="text-brand-500 underline">Privacy Policy</Link>, and practice-only usage.
            </span>
          </label>
          <button type="submit" className="btn-primary w-full py-3">Create Account</button>
          {msg && <p className="text-center text-xs font-medium text-brand-600 dark:text-brand-400">{msg}</p>}
        </form>

        <p className="mt-5 text-center text-sm text-slate-500 dark:text-slate-400">
          Already have an account? <Link href="/login" className="font-semibold text-brand-500 hover:underline">Sign in</Link>
        </p>
      </div>
    </div>
  );
}

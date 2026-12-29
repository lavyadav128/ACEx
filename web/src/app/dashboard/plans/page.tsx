"use client";

import { useState } from "react";
import { Check } from "lucide-react";
import { DashboardShell } from "@/components/DashboardShell";
import { PLANS } from "@/lib/catalog";

export default function PlansPage() {
  const [tab, setTab] = useState<"daily" | "weekly" | "monthly">("weekly");
  const [coupon, setCoupon] = useState("");
  const [msg, setMsg] = useState<string | null>(null);

  const visible = PLANS.filter((p) => p.category === tab);

  const applyCoupon = async () => {
    const res = await fetch(`/api/plans?coupon=${encodeURIComponent(coupon.trim())}`);
    const data = await res.json();
    setMsg(data.couponMessage || "Coupon checked.");
  };

  return (
    <DashboardShell>
      <div>
        <h1 className="text-2xl font-bold">Plans &amp; Passes</h1>
        <p className="text-sm text-slate-400">One-time passes with no auto-renewal and explicit numeric token quotas.</p>
      </div>

      <div className="flex flex-wrap gap-2">
        {(["daily", "weekly", "monthly"] as const).map((t) => (
          <button key={t} onClick={() => setTab(t)} className={tab === t ? "btn-primary capitalize" : "btn-secondary capitalize"}>
            {t === "daily" ? "Daily (1–3d)" : t === "weekly" ? "7 Days" : "30 Days"}
          </button>
        ))}
      </div>

      <div className="grid gap-5 md:grid-cols-2 lg:grid-cols-3">
        {visible.map((plan) => (
          <div key={plan.code} className={`card flex flex-col p-6 ${plan.popular ? "border-brand-500 ring-1 ring-brand-500/40" : ""}`}>
            <h2 className="text-lg font-bold">{plan.name}</h2>
            <p className="mt-2 text-3xl font-extrabold">₹{plan.priceInr.toLocaleString("en-IN")}</p>
            <p className="mt-1 text-xs font-medium text-brand-400">{plan.quotaText}</p>
            <ul className="mt-4 flex-1 space-y-2 text-sm text-slate-300">
              {plan.features.map((f) => (
                <li key={f} className="flex items-start gap-2">
                  <Check className="mt-0.5 h-4 w-4 shrink-0 text-emerald-400" /> {f}
                </li>
              ))}
            </ul>
            <button
              className={`mt-6 ${plan.popular ? "btn-primary" : "btn-secondary"}`}
              onClick={() => setMsg(`Checkout stub for ${plan.name} (wire RAZORPAY_KEY_ID / STRIPE_SECRET_KEY in .env.local).`)}
            >
              Select Pass
            </button>
          </div>
        ))}
      </div>

      <div className="card flex flex-wrap items-center gap-3 p-4">
        <input className="input max-w-xs" placeholder="Have a coupon code?" value={coupon} onChange={(e) => setCoupon(e.target.value)} />
        <button className="btn-secondary" onClick={applyCoupon}>Apply Coupon</button>
        {msg && <span className="text-xs text-brand-400">{msg}</span>}
      </div>
    </DashboardShell>
  );
}

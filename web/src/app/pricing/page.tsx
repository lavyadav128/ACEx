import Link from "next/link";
import { Check } from "lucide-react";
import { SiteHeader } from "@/components/SiteHeader";
import { SiteFooter } from "@/components/SiteFooter";
import { PLANS } from "@/lib/catalog";

export default function PricingPage() {
  return (
    <>
      <SiteHeader />
      <main className="mx-auto max-w-6xl px-4 py-14 sm:px-6">
        <div className="text-center">
          <h1 className="text-4xl font-extrabold">Simple, transparent one-time passes</h1>
          <p className="mt-3 text-slate-300">No auto-renewal. Every hosted plan publishes its exact numeric token cap upfront.</p>
        </div>

        <div className="mt-10 grid gap-5 md:grid-cols-3">
          {PLANS.filter((p) => p.code === "free" || p.code === "pro-30" || p.code === "plus-30").map((plan) => (
            <div key={plan.code} className={`card flex flex-col p-6 ${plan.popular ? "border-brand-500 ring-1 ring-brand-500/40" : ""}`}>
              <div className="flex items-center justify-between">
                <h2 className="text-lg font-bold">{plan.name}</h2>
                {plan.popular && <span className="rounded-full bg-brand-500/15 px-2.5 py-0.5 text-xs font-semibold text-brand-400">Popular</span>}
              </div>
              <p className="mt-3 text-3xl font-extrabold">
                ₹{plan.priceInr.toLocaleString("en-IN")}
                <span className="text-sm font-normal text-slate-400">{plan.durationDays ? ` / ${plan.durationDays}d` : ""}</span>
              </p>
              <p className="mt-1 text-xs font-medium text-brand-400">{plan.quotaText}</p>
              <ul className="mt-5 flex-1 space-y-2.5 text-sm text-slate-300">
                {plan.features.map((f) => (
                  <li key={f} className="flex items-start gap-2">
                    <Check className="mt-0.5 h-4 w-4 shrink-0 text-emerald-400" />
                    {f}
                  </li>
                ))}
              </ul>
              <Link href="/dashboard/plans" className={`mt-6 ${plan.popular ? "btn-primary" : "btn-secondary"}`}>
                Choose {plan.name}
              </Link>
            </div>
          ))}
        </div>
      </main>
      <SiteFooter />
    </>
  );
}

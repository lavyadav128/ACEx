import { SiteHeader } from "@/components/SiteHeader";
import { SiteFooter } from "@/components/SiteFooter";
import { BRAND } from "@/lib/brand";

export default function RefundPolicyPage() {
  return (
    <>
      <SiteHeader />
      <main className="mx-auto max-w-3xl space-y-4 px-4 py-14 text-sm leading-relaxed text-slate-300 sm:px-6">
        <h1 className="text-3xl font-extrabold text-white">Refund Policy</h1>
        <p>Paid passes on <strong>{BRAND.name}</strong> are one-time purchases with no automatic renewal.</p>
        <p>Replace this template with your exact local refund terms before going live. Duplicate charges or failed activations are handled via {BRAND.supportEmail}.</p>
      </main>
      <SiteFooter />
    </>
  );
}

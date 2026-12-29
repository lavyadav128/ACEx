import { SiteHeader } from "@/components/SiteHeader";
import { SiteFooter } from "@/components/SiteFooter";
import { BRAND } from "@/lib/brand";

export default function TermsPage() {
  return (
    <>
      <SiteHeader />
      <main className="mx-auto max-w-3xl space-y-4 px-4 py-14 text-sm leading-relaxed text-slate-300 sm:px-6">
        <h1 className="text-3xl font-extrabold text-white">Terms of Service</h1>
        <p>You must be 18 years or older to create an account on <strong>{BRAND.name}</strong>.</p>
        <p><strong>Preparation &amp; Study Only:</strong> {BRAND.name} is strictly intended for mock interviews, resume coaching, self-study, and coding practice. Using this software during live proctored exams, graded assessments, or unauthorized interviews is strictly prohibited.</p>
        <p>We do not provide proctoring-bypass, screen-capture hiding, automated keystroke evasion, or Windows Security disabling tools.</p>
        <p>Contact: {BRAND.supportEmail} · Grievance Officer: {BRAND.grievanceEmail}.</p>
      </main>
      <SiteFooter />
    </>
  );
}

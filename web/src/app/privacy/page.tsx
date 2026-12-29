import { SiteHeader } from "@/components/SiteHeader";
import { SiteFooter } from "@/components/SiteFooter";
import { BRAND } from "@/lib/brand";

export default function PrivacyPage() {
  return (
    <>
      <SiteHeader />
      <main className="mx-auto max-w-3xl space-y-4 px-4 py-14 text-sm leading-relaxed text-slate-300 sm:px-6">
        <h1 className="text-3xl font-extrabold text-white">Privacy Policy</h1>
        <p><strong>{BRAND.name}</strong> stores only the account details, resumes, reference notes, and encrypted API/STT keys you explicitly submit.</p>
        <p>BYO API keys and Telegram tokens are encrypted server-side using AES-256-GCM. Raw microphone audio is streamed to your chosen STT provider and not persisted on {BRAND.name} servers.</p>
        <p>You can inspect connected devices, revoke access, delete uploaded documents/keys, or permanently delete your account from <strong>Dashboard → Settings &amp; Devices</strong> at any time.</p>
        <p>Questions: {BRAND.supportEmail} · Grievance Officer: {BRAND.grievanceEmail}.</p>
      </main>
      <SiteFooter />
    </>
  );
}

import Link from "next/link";
import { BRAND } from "@/lib/brand";

export function SiteFooter() {
  return (
    <footer className="mt-20 border-t border-slate-200 bg-white/70 dark:border-white/10 dark:bg-[#0c1018]/60">
      <div className="mx-auto flex max-w-6xl flex-col gap-6 px-4 py-10 text-sm text-slate-500 dark:text-slate-400 sm:px-6 md:flex-row md:items-center md:justify-between">
        <div>
          <p className="font-semibold text-slate-800 dark:text-slate-200">{BRAND.name}</p>
          <p className="mt-1">Preparation, mock interviews, and coding study only. Your files and keys are yours — delete them anytime.</p>
        </div>
        <div className="flex flex-wrap gap-x-5 gap-y-2">
          <Link href="/assistant" className="hover:text-brand-500">Desktop App</Link>
          <Link href="/mock-interview" className="hover:text-brand-500">Mock Practice</Link>
          <Link href="/coding-practice" className="hover:text-brand-500">Coding Hints</Link>
          <Link href="/pricing" className="hover:text-brand-500">Pricing</Link>
          <Link href="/contact" className="hover:text-brand-500">Contact</Link>
          <Link href="/privacy" className="hover:text-brand-500">Privacy</Link>
          <Link href="/terms" className="hover:text-brand-500">Terms</Link>
          <Link href="/refund-policy" className="hover:text-brand-500">Refund Policy</Link>
        </div>
      </div>
    </footer>
  );
}

"use client";

import Link from "next/link";
import { useState, useEffect } from "react";
import { Menu, Moon, Sparkles, Sun, X } from "lucide-react";
import { BRAND } from "@/lib/brand";

export function SiteHeader() {
  const [open, setOpen] = useState(false);
  const [dark, setDark] = useState(false);

  useEffect(() => {
    const isDark = localStorage.getItem("preppulse-theme") === "dark";
    setDark(isDark);
    document.documentElement.classList.toggle("dark", isDark);
  }, []);

  const toggleTheme = () => {
    const next = !dark;
    setDark(next);
    document.documentElement.classList.toggle("dark", next);
    localStorage.setItem("preppulse-theme", next ? "dark" : "light");
  };

  return (
    <header className="sticky top-0 z-40 border-b border-slate-200/80 bg-white/85 backdrop-blur dark:border-white/10 dark:bg-[#090b10]/85">
      <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-3.5 sm:px-6">
        <Link href="/" className="flex items-center gap-2 font-extrabold tracking-tight">
          <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-brand-500 text-white">
            <Sparkles className="h-4 w-4" />
          </span>
          <span>{BRAND.name}</span>
        </Link>

        <nav className="hidden items-center gap-6 text-sm font-medium text-slate-600 dark:text-slate-300 md:flex">
          <Link href="/" className="hover:text-brand-500">Interview Coach</Link>
          <Link href="/assistant" className="hover:text-brand-500">Desktop App</Link>
          <Link href="/mock-interview" className="hover:text-brand-500">Mock Practice</Link>
          <Link href="/coding-practice" className="hover:text-brand-500">Coding Hints</Link>
          <Link href="/pricing" className="hover:text-brand-500">Pricing</Link>
          <Link href="/contact" className="hover:text-brand-500">Contact</Link>
        </nav>

        <div className="flex items-center gap-2">
          <button
            onClick={toggleTheme}
            aria-label="Toggle color theme"
            className="rounded-lg p-2 text-slate-600 hover:bg-slate-100 dark:text-slate-300 dark:hover:bg-white/10"
          >
            {dark ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
          </button>
          <Link href="/login" className="hidden btn-secondary py-2 md:inline-flex">Log in</Link>
          <Link href="/dashboard" className="hidden btn-primary py-2 md:inline-flex">Dashboard</Link>
          <button
            onClick={() => setOpen((v) => !v)}
            className="rounded-lg p-2 md:hidden"
            aria-label="Toggle navigation"
          >
            {open ? <X className="h-4 w-4" /> : <Menu className="h-4 w-4" />}
          </button>
        </div>
      </div>

      {open && (
        <div className="border-t border-slate-200 bg-white px-4 py-4 dark:border-white/10 dark:bg-[#0f131c] md:hidden">
          <div className="flex flex-col gap-3 text-sm font-medium">
            <Link href="/" onClick={() => setOpen(false)}>Interview Coach</Link>
            <Link href="/assistant" onClick={() => setOpen(false)}>Desktop App</Link>
            <Link href="/mock-interview" onClick={() => setOpen(false)}>Mock Practice</Link>
            <Link href="/coding-practice" onClick={() => setOpen(false)}>Coding Hints</Link>
            <Link href="/pricing" onClick={() => setOpen(false)}>Pricing</Link>
            <Link href="/contact" onClick={() => setOpen(false)}>Contact</Link>
            <div className="mt-2 flex gap-2">
              <Link href="/login" className="btn-secondary flex-1" onClick={() => setOpen(false)}>Log in</Link>
              <Link href="/dashboard" className="btn-primary flex-1" onClick={() => setOpen(false)}>Dashboard</Link>
            </div>
          </div>
        </div>
      )}
    </header>
  );
}

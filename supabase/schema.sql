-- =============================================================================
-- PrepPulse — Supabase / PostgreSQL Schema with Row Level Security (RLS)
-- Strictly for legitimate AI interview coaching, resume prep & coding study.
-- Run this in the Supabase SQL Editor on a fresh project.
-- =============================================================================

create extension if not exists "pgcrypto";

-- 1. Profiles (extends auth.users)
create table if not exists public.profiles (
  id uuid primary key references auth.users(id) on delete cascade,
  username text unique not null check (char_length(username) between 3 and 32),
  email text not null,
  plan_code text not null default 'free',
  plan_expires_at timestamptz,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

alter table public.profiles enable row level security;
create policy "profiles_select_own" on public.profiles for select using (auth.uid() = id);
create policy "profiles_update_own" on public.profiles for update using (auth.uid() = id);
create policy "profiles_delete_own" on public.profiles for delete using (auth.uid() = id);

-- 2. User API Keys (AI providers — AES-256-GCM encrypted server-side)
create table if not exists public.user_api_keys (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  provider_id text not null,
  encrypted_key text not null,
  key_hint text not null, -- masked preview only, e.g. "sk-...9x2a"
  is_active boolean not null default true,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  unique(user_id, provider_id)
);

alter table public.user_api_keys enable row level security;
create policy "user_api_keys_own_all" on public.user_api_keys
  for all using (auth.uid() = user_id) with check (auth.uid() = user_id);

-- 3. User STT Keys (Speech-to-Text providers — AES-256-GCM encrypted server-side)
create table if not exists public.user_stt_keys (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  provider_id text not null,
  encrypted_key text not null,
  key_hint text not null,
  is_active boolean not null default true,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  unique(user_id, provider_id)
);

alter table public.user_stt_keys enable row level security;
create policy "user_stt_keys_own_all" on public.user_stt_keys
  for all using (auth.uid() = user_id) with check (auth.uid() = user_id);

-- 4. Resumes & Reference Documents (max 10 MB enforced at API/storage layer)
create table if not exists public.user_documents (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  doc_type text not null check (doc_type in ('resume', 'reference')),
  file_name text not null,
  mime_type text not null,
  size_bytes integer not null check (size_bytes > 0 and size_bytes <= 10485760),
  word_count integer not null default 0,
  storage_path text not null,
  created_at timestamptz not null default now()
);

alter table public.user_documents enable row level security;
create policy "user_documents_own_all" on public.user_documents
  for all using (auth.uid() = user_id) with check (auth.uid() = user_id);

-- 5. Practice Interview Sessions
create table if not exists public.interview_sessions (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  company text not null,
  job_description text default '',
  resume_id uuid references public.user_documents(id) on delete set null,
  reference_doc_ids uuid[] not null default '{}',
  language text not null default 'en',
  answer_format text not null default 'full' check (answer_format in ('full', 'key_points', 'bullets')),
  answer_length text not null default 'balanced' check (answer_length in ('short', 'balanced', 'detailed')),
  tone text not null default 'conversational' check (tone in ('conversational', 'formal')),
  use_star boolean not null default true,
  natural_fillers boolean not null default false,
  extra_instructions text default '',
  is_active boolean not null default false,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

alter table public.interview_sessions enable row level security;
create policy "interview_sessions_own_all" on public.interview_sessions
  for all using (auth.uid() = user_id) with check (auth.uid() = user_id);

-- 6. Telegram Bot Settings (encrypted bot token + accurate status)
create table if not exists public.telegram_settings (
  user_id uuid primary key references auth.users(id) on delete cascade,
  encrypted_bot_token text,
  bot_hint text,
  chat_id text,
  is_configured boolean not null default false,
  updated_at timestamptz not null default now()
);

alter table public.telegram_settings enable row level security;
create policy "telegram_settings_own_all" on public.telegram_settings
  for all using (auth.uid() = user_id) with check (auth.uid() = user_id);

-- 7. Connected Devices (self-service view & revoke!)
create table if not exists public.user_devices (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  device_label text not null,
  os_name text not null,
  app_version text not null,
  last_seen_at timestamptz not null default now(),
  created_at timestamptz not null default now()
);

alter table public.user_devices enable row level security;
create policy "user_devices_own_all" on public.user_devices
  for all using (auth.uid() = user_id) with check (auth.uid() = user_id);

-- 8. Plans, Passes & Coupons (public read on plans)
create table if not exists public.plans (
  code text primary key,
  name text not null,
  category text not null check (category in ('free', 'daily', 'weekly', 'monthly')),
  duration_days integer not null default 0,
  price_inr integer not null default 0,
  ai_mode text not null check (ai_mode in ('byok', 'sponsored', 'quota')),
  token_quota_note text,
  features jsonb not null default '[]'::jsonb,
  is_popular boolean not null default false,
  active boolean not null default true
);

alter table public.plans enable row level security;
create policy "plans_public_read" on public.plans for select using (active = true);

create table if not exists public.coupons (
  code text primary key,
  percent_off integer not null check (percent_off between 1 and 90),
  valid_until timestamptz,
  active boolean not null default true
);

alter table public.coupons enable row level security;
-- No direct public select; validate via server route.

create table if not exists public.user_passes (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  plan_code text not null references public.plans(code),
  payment_provider text not null,
  payment_ref text not null,
  amount_inr integer not null,
  starts_at timestamptz not null default now(),
  expires_at timestamptz not null,
  status text not null default 'active' check (status in ('active', 'expired', 'refunded'))
);

alter table public.user_passes enable row level security;
create policy "user_passes_select_own" on public.user_passes for select using (auth.uid() = user_id);

-- 9. Changelog Entries (public read)
create table if not exists public.changelog_entries (
  id uuid primary key default gen_random_uuid(),
  product text not null check (product in ('announcement', 'companion', 'interview')),
  version text,
  title text not null,
  summary text not null,
  highlights jsonb not null default '[]'::jsonb,
  published_at timestamptz not null default now()
);

alter table public.changelog_entries enable row level security;
create policy "changelog_public_read" on public.changelog_entries for select using (true);

-- 10. Contact Messages (insert allowed via server route)
create table if not exists public.contact_messages (
  id uuid primary key default gen_random_uuid(),
  name text not null,
  email text not null,
  subject text not null,
  message text not null check (char_length(message) <= 1000),
  created_at timestamptz not null default now()
);

alter table public.contact_messages enable row level security;

-- 11. Audit Logs (account actions & consent)
create table if not exists public.audit_logs (
  id uuid primary key default gen_random_uuid(),
  user_id uuid references auth.users(id) on delete set null,
  action text not null,
  metadata jsonb not null default '{}'::jsonb,
  created_at timestamptz not null default now()
);

alter table public.audit_logs enable row level security;
create policy "audit_logs_select_own" on public.audit_logs for select using (auth.uid() = user_id);

-- =============================================================================
-- Seed Data: Plans & Sample Changelog
-- =============================================================================
insert into public.plans (code, name, category, duration_days, price_inr, ai_mode, token_quota_note, features, is_popular)
values
  ('free', 'Free Practice', 'free', 0, 0, 'byok', 'BYO API key or local Ollama',
   '["PrepPulse Interview Coach free forever", "Practice Q&A with your own API keys", "12 languages + STAR coaching", "Local Ollama / LM Studio support"]'::jsonb, false),
  ('daily-1', 'Starter Pass (24h)', 'daily', 1, 299, 'quota', 'Includes 150k study tokens / 24h',
   '["No API key setup needed", "Unlimited practice session length", "Screenshot study hints", "Full desktop study companion"]'::jsonb, false),
  ('pro-7', 'Pro (7 Days)', 'weekly', 7, 999, 'byok', 'BYO keys across 14 providers',
   '["Unlimited session length", "All 14 AI providers & 5 STT engines", "Telegram study relay", "Priority email support"]'::jsonb, false),
  ('pro-30', 'Pro (30 Days)', 'monthly', 30, 1999, 'byok', 'BYO keys across 14 providers',
   '["Everything in Pro 7-Day", "Save 33% vs weekly", "Self-service device manager", "Early feature previews"]'::jsonb, false),
  ('elite-7', 'Plus (7 Days)', 'weekly', 7, 1499, 'sponsored', 'Includes 1.5M fair-use tokens',
   '["Built-in hosted AI tokens", "No API key needed", "Direct support channel", "Everything in Pro"]'::jsonb, true),
  ('elite-30', 'Plus (30 Days)', 'monthly', 30, 2999, 'sponsored', 'Includes 6M fair-use tokens',
   '["Everything in Plus 7-Day", "Clear monthly token counter", "Direct support channel", "All future Interview Coach updates"]'::jsonb, true)
on conflict (code) do nothing;

insert into public.changelog_entries (product, version, title, summary, highlights, published_at)
values
  ('interview', 'v1.0.0', 'PrepPulse Interview Coach Launch', 'Resume-grounded mock interviews with 12 languages, STAR format coaching, and 5 STT providers.',
   '["Upload PDF/DOCX/TXT/MD resumes up to 10 MB", "Speechmatics, Groq, ElevenLabs, Gladia & Deepgram STT support", "Natural cue points or full-script comparison mode"]'::jsonb, now() - interval '2 days'),
  ('companion', 'v1.0.0', 'Desktop Study Companion & Signed-Ready Setup Wizard', 'Clean Windows setup popup with SHA-256 verification and zero Defender tampering.',
   '["Visible floating practice window with scale, opacity, and theme controls", "Screenshot-to-explanation study hints & local Ollama/LM Studio support", "Self-service device management and one-click account deletion"]'::jsonb, now() - interval '1 day'),
  ('announcement', null, 'Transparent Token Quotas & Privacy Defaults', 'All hosted AI passes publish exact numeric token caps and support full self-service data export/deletion.',
   '["No hidden fair-use surprises", "AES-256-GCM server-side encryption for BYO keys", "Explicit practice-and-study-only terms"]'::jsonb, now());

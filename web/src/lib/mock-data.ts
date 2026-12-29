export type DemoSession = {
  id: string;
  company: string;
  jobDescription: string;
  resumeName: string;
  language: string;
  format: "full" | "key_points" | "bullets";
  length: "short" | "balanced" | "detailed";
  tone: "conversational" | "formal";
  useStar: boolean;
  naturalFillers: boolean;
  extraInstructions: string;
  active: boolean;
  createdAt: string;
};

export type DemoDoc = {
  id: string;
  docType: "resume" | "reference";
  name: string;
  sizeKb: number;
  words: number;
  uploadedAt: string;
};

export type DemoChangelogItem = {
  id: string;
  product: "announcement" | "companion" | "interview";
  version?: string;
  title: string;
  summary: string;
  highlights: string[];
  publishedAt: string;
};

export const INITIAL_DOCS: DemoDoc[] = [
  { id: "doc-1", docType: "resume", name: "sample_backend_resume.pdf", sizeKb: 142.4, words: 465, uploadedAt: "2026-12-20" },
  { id: "doc-2", docType: "reference", name: "system_design_notes.md", sizeKb: 18.2, words: 1240, uploadedAt: "2026-12-21" },
];

export const INITIAL_SESSIONS: DemoSession[] = [
  {
    id: "sess-1",
    company: "Acme Payments",
    jobDescription: "Backend engineer working with Node.js, PostgreSQL, Redis, and distributed queues.",
    resumeName: "sample_backend_resume.pdf",
    language: "en",
    format: "full",
    length: "balanced",
    tone: "conversational",
    useStar: true,
    naturalFillers: false,
    extraInstructions: "Keep system design trade-offs concise.",
    active: true,
    createdAt: "2026-12-21",
  },
];

export const CHANGELOG_ITEMS: DemoChangelogItem[] = [
  {
    id: "cl-1",
    product: "interview",
    version: "v1.0.0",
    title: "Interview Coach Launch",
    summary: "Resume-grounded mock interviews with 12 languages, STAR coaching, and 5 speech-to-text providers.",
    highlights: [
      "Upload PDF, DOCX, TXT, or MD resumes up to 10 MB",
      "Choose Full script, Script with key points, or Bullet points",
      "Adaptive language support across Speechmatics, Groq, ElevenLabs, Gladia, and Deepgram",
    ],
    publishedAt: "2026-12-22",
  },
  {
    id: "cl-2",
    product: "companion",
    version: "v1.0.0",
    title: "Desktop Study Companion & Verified Setup Wizard",
    summary: "Clean Windows installer popup with SHA-256 verification and visible floating practice window.",
    highlights: [
      "No Windows Defender disabling or unsafe exclusions",
      "Supports 14 cloud AI providers plus local Ollama / LM Studio",
      "Scale, opacity, accent color, and study prompt customization",
    ],
    publishedAt: "2026-12-21",
  },
  {
    id: "cl-3",
    product: "announcement",
    title: "Transparent Token Quotas & Self-Service Controls",
    summary: "Every hosted pass publishes exact numeric token limits, plus built-in device management and account deletion.",
    highlights: [
      "AES-256-GCM server-side encryption for saved API keys",
      "Accurate Telegram integration status badge",
      "Explicit preparation-and-study-only usage policy",
    ],
    publishedAt: "2026-12-20",
  },
];

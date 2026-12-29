export type ProviderSpec = {
  id: string;
  name: string;
  badge?: string;
  note: string;
  docsUrl: string;
  placeholder: string;
  interviewOnly?: boolean;
};

export const AI_PROVIDERS: ProviderSpec[] = [
  { id: "openai", name: "OpenAI", note: "GPT models, vision & reasoning", docsUrl: "https://platform.openai.com/api-keys", placeholder: "sk-..." },
  { id: "gemini", name: "Gemini", badge: "Free tier", note: "Google AI Studio key with generous free tier", docsUrl: "https://aistudio.google.com/apikey", placeholder: "AIza..." },
  { id: "claude", name: "Claude", note: "Anthropic models for structured explanations", docsUrl: "https://console.anthropic.com/", placeholder: "sk-ant-..." },
  { id: "groq", name: "Groq", badge: "Free pick", note: "Ultra-fast inference, great for mock interviews", docsUrl: "https://console.groq.com/keys", placeholder: "gsk_..." },
  { id: "openrouter", name: "OpenRouter", note: "Single key for dozens of cloud models", docsUrl: "https://openrouter.ai/keys", placeholder: "sk-or-..." },
  { id: "deepseek", name: "DeepSeek", note: "Strong coding and math reasoning", docsUrl: "https://platform.deepseek.com/", placeholder: "sk-..." },
  { id: "mistral", name: "Mistral", note: "Fast European LLM API", docsUrl: "https://console.mistral.ai/", placeholder: "..." },
  { id: "xai", name: "xAI", note: "Grok API with vision support", docsUrl: "https://console.x.ai/", placeholder: "xai-..." },
  { id: "perplexity", name: "Perplexity", note: "Web-grounded study explanations", docsUrl: "https://www.perplexity.ai/settings/api", placeholder: "pplx-..." },
  { id: "kimi", name: "Kimi", note: "Long-context study & resume analysis", docsUrl: "https://platform.moonshot.ai/", placeholder: "sk-..." },
  { id: "cloudflare", name: "Cloudflare", badge: "Free tier", note: "Workers AI free daily allocation", docsUrl: "https://dash.cloudflare.com/", placeholder: "cf-..." },
  { id: "nvidia", name: "NVIDIA", badge: "Free tier", note: "NVIDIA NIM hosted open models", docsUrl: "https://build.nvidia.com/", placeholder: "nvapi-..." },
  { id: "celeris", name: "Celeris", badge: "Interview", note: "Fast streaming for Interview Coach", docsUrl: "https://console.celeris.ai/", placeholder: "ck_...", interviewOnly: true },
  { id: "inception", name: "Inception", badge: "Interview", note: "Text-only fast diffusion LLM for practice", docsUrl: "https://platform.inceptionlabs.ai/", placeholder: "...", interviewOnly: true },
];

export const STT_PROVIDERS: ProviderSpec[] = [
  { id: "speechmatics", name: "Speechmatics", badge: "Recommended", note: "Accurate English & multilingual · free starter credits", docsUrl: "https://portal.speechmatics.com/", placeholder: "..." },
  { id: "groq-stt", name: "Groq Whisper", badge: "Free forever", note: "Fast Whisper transcription · ideal for practice", docsUrl: "https://console.groq.com/keys", placeholder: "gsk_..." },
  { id: "elevenlabs", name: "ElevenLabs", note: "Low-latency transcription · 10k free credits", docsUrl: "https://elevenlabs.io/", placeholder: "..." },
  { id: "gladia", name: "Gladia", note: "10 free hrs/month · great for Hinglish", docsUrl: "https://www.gladia.io/", placeholder: "..." },
  { id: "deepgram", name: "Deepgram", note: "$200 starter credits · streaming STT", docsUrl: "https://console.deepgram.com/", placeholder: "..." },
];

export const LANGUAGES = [
  { code: "en", label: "English" },
  { code: "en-hi", label: "Detect English or Hindi" },
  { code: "hi", label: "Hindi" },
  { code: "hinglish", label: "Hinglish (Romanized Hindi + English)" },
  { code: "es", label: "Spanish" },
  { code: "fr", label: "French" },
  { code: "de", label: "German" },
  { code: "pt", label: "Portuguese" },
  { code: "ar", label: "Arabic" },
  { code: "zh", label: "Chinese (Mandarin)" },
  { code: "ja", label: "Japanese" },
  { code: "ru", label: "Russian" },
] as const;

export const DEFAULT_STUDY_PROMPT = [
  "You are an encouraging AI interview coach and coding study tutor.",
  "Help the user understand concepts deeply, structure behavioral answers using the STAR method,",
  "and debug practice problems with clear hints and time/space complexity explanations.",
  "When reviewing practice code or screenshots, explain the reasoning step by step so the user learns.",
  "This assistant is strictly for legitimate preparation, mock interviews, and self-study.",
].join(" ");

export type PlanTier = {
  code: string;
  name: string;
  category: "free" | "daily" | "weekly" | "monthly";
  durationDays: number;
  priceInr: number;
  aiMode: "byok" | "quota" | "sponsored";
  quotaText: string;
  popular?: boolean;
  features: string[];
};

export const PLANS: PlanTier[] = [
  {
    code: "free",
    name: "Free Practice",
    category: "free",
    durationDays: 0,
    priceInr: 0,
    aiMode: "byok",
    quotaText: "BYO API key or local Ollama",
    features: [
      "Interview Coach free forever",
      "12 languages + STAR answer coaching",
      "Coding study Q&A with your own keys",
      "Local Ollama / LM Studio support",
    ],
  },
  {
    code: "daily-1",
    name: "Starter Pass (24h)",
    category: "daily",
    durationDays: 1,
    priceInr: 299,
    aiMode: "quota",
    quotaText: "150,000 study tokens / 24h",
    features: ["No API key setup needed", "Full desktop study companion", "Screenshot study hints", "Transparent token counter"],
  },
  {
    code: "daily-2",
    name: "Starter Pass (48h)",
    category: "daily",
    durationDays: 2,
    priceInr: 449,
    aiMode: "quota",
    quotaText: "300,000 study tokens / 48h",
    features: ["No API key setup needed", "Full desktop study companion", "Screenshot study hints", "Transparent token counter"],
  },
  {
    code: "daily-3",
    name: "Starter Pass (72h)",
    category: "daily",
    durationDays: 3,
    priceInr: 599,
    aiMode: "quota",
    quotaText: "450,000 study tokens / 72h",
    features: ["No API key setup needed", "Full desktop study companion", "Screenshot study hints", "Transparent token counter"],
  },
  {
    code: "pro-7",
    name: "Pro",
    category: "weekly",
    durationDays: 7,
    priceInr: 999,
    aiMode: "byok",
    quotaText: "BYO keys across all 14 providers",
    features: ["Unlimited practice sessions", "14 AI + 5 STT providers", "Optional Telegram study relay", "Self-service device manager"],
  },
  {
    code: "plus-7",
    name: "Plus",
    category: "weekly",
    durationDays: 7,
    priceInr: 1499,
    aiMode: "sponsored",
    quotaText: "1.5M hosted study tokens",
    popular: true,
    features: ["Hosted AI — no API key required", "Explicit token counter in app", "Direct support channel", "Everything in Pro"],
  },
  {
    code: "pro-30",
    name: "Pro",
    category: "monthly",
    durationDays: 30,
    priceInr: 1999,
    aiMode: "byok",
    quotaText: "BYO keys across all 14 providers",
    features: ["Unlimited practice sessions", "Save ~33% vs weekly", "14 AI + 5 STT providers", "Self-service device manager"],
  },
  {
    code: "plus-30",
    name: "Plus",
    category: "monthly",
    durationDays: 30,
    priceInr: 2999,
    aiMode: "sponsored",
    quotaText: "6M hosted study tokens",
    popular: true,
    features: ["Hosted AI — no API key required", "Explicit token counter in app", "Direct support channel", "Everything in Pro"],
  },
];

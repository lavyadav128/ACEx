// Run from `web/` via: npm run seed
// Reads MONGODB_URI & MONGODB_DB_NAME from web/.env.local or process.env
import dns from "dns";
import fs from "fs";
import path from "path";
import mongoose from "mongoose";

// Fix Windows Node.js loopback DNS issue for mongodb+srv:// URIs
if (dns.getServers().every((s) => s === "127.0.0.1" || s === "::1")) {
  dns.setServers(["8.8.8.8", "1.1.1.1"]);
}

function loadEnvLocal() {
  const envPath = path.resolve(process.cwd(), ".env.local");
  if (!fs.existsSync(envPath)) return;
  for (const line of fs.readFileSync(envPath, "utf8").split(/\r?\n/)) {
    const m = line.match(/^\s*([A-Z0-9_]+)\s*=(.*)$/);
    if (m && !process.env[m[1]]) {
      process.env[m[1]] = m[2].trim();
    }
  }
}

loadEnvLocal();

const uri = process.env.MONGODB_URI;
const dbName = process.env.MONGODB_DB_NAME || "preppulse";
if (!uri) {
  console.error("Missing MONGODB_URI. Set it in web/.env.local first.");
  process.exit(1);
}

await mongoose.connect(uri, { dbName });
const db = mongoose.connection.db;

await db.collection("plans").deleteMany({});
await db.collection("plans").insertMany([
  {
    code: "free", name: "Free Practice", category: "free", durationDays: 0, priceInr: 0,
    aiMode: "byok", quotaText: "BYO API key or local Ollama", popular: false, active: true,
    features: ["Interview Coach free forever", "12 languages + STAR coaching", "Coding hints with your own keys", "Local Ollama / LM Studio support"],
  },
  {
    code: "daily-1", name: "Starter Pass (24h)", category: "daily", durationDays: 1, priceInr: 299,
    aiMode: "quota", quotaText: "150,000 study tokens / 24h", popular: false, active: true,
    features: ["No API key setup needed", "Full desktop study companion", "Screenshot study hints", "Transparent token counter"],
  },
  {
    code: "daily-2", name: "Starter Pass (48h)", category: "daily", durationDays: 2, priceInr: 449,
    aiMode: "quota", quotaText: "300,000 study tokens / 48h", popular: false, active: true,
    features: ["No API key setup needed", "Full desktop study companion", "Screenshot study hints", "Transparent token counter"],
  },
  {
    code: "daily-3", name: "Starter Pass (72h)", category: "daily", durationDays: 3, priceInr: 599,
    aiMode: "quota", quotaText: "450,000 study tokens / 72h", popular: false, active: true,
    features: ["No API key setup needed", "Full desktop study companion", "Screenshot study hints", "Transparent token counter"],
  },
  {
    code: "pro-7", name: "Pro", category: "weekly", durationDays: 7, priceInr: 999,
    aiMode: "byok", quotaText: "BYO keys across all 14 providers", popular: false, active: true,
    features: ["Unlimited practice sessions", "14 AI + 5 STT providers", "Optional Telegram study relay", "Self-service device manager"],
  },
  {
    code: "plus-7", name: "Plus", category: "weekly", durationDays: 7, priceInr: 1499,
    aiMode: "sponsored", quotaText: "1.5M hosted study tokens", popular: true, active: true,
    features: ["Hosted AI — no API key required", "Explicit token counter in app", "Direct support channel", "Everything in Pro"],
  },
  {
    code: "pro-30", name: "Pro", category: "monthly", durationDays: 30, priceInr: 1999,
    aiMode: "byok", quotaText: "BYO keys across all 14 providers", popular: false, active: true,
    features: ["Unlimited practice sessions", "Save ~33% vs weekly", "14 AI + 5 STT providers", "Self-service device manager"],
  },
  {
    code: "plus-30", name: "Plus", category: "monthly", durationDays: 30, priceInr: 2999,
    aiMode: "sponsored", quotaText: "6M hosted study tokens", popular: true, active: true,
    features: ["Hosted AI — no API key required", "Explicit token counter in app", "Direct support channel", "Everything in Pro"],
  },
]);

await db.collection("coupons").updateOne(
  { code: "WELCOME10" },
  { $set: { code: "WELCOME10", percentOff: 10, active: true, validUntil: null } },
  { upsert: true }
);

const existingLogs = await db.collection("changelogentries").countDocuments();
if (existingLogs === 0) {
  await db.collection("changelogentries").insertMany([
    {
      product: "interview", version: "v1.0.0", title: "Interview Coach Launch",
      summary: "Resume-grounded mock interviews with 12 languages, STAR format coaching, and 5 speech-to-text providers.",
      highlights: ["Upload PDF/DOCX/TXT/MD resumes up to 10 MB", "Speechmatics, Groq Whisper, ElevenLabs, Gladia & Deepgram STT", "Full script, cue points, and bullet formats"],
      publishedAt: new Date(Date.now() - 2 * 86400_000),
    },
    {
      product: "companion", version: "v1.0.0", title: "Desktop Study Companion & Verified Setup Wizard",
      summary: "Clean dark/orange Windows setup popup with SHA-256 verification and visible floating practice window.",
      highlights: ["No Windows Defender disabling or unsafe exclusions", "14 cloud AI providers + local Ollama / LM Studio", "Accordion Settings UI with scale, opacity, and accent color"],
      publishedAt: new Date(Date.now() - 86400_000),
    },
    {
      product: "announcement", title: "MongoDB Backend & Transparent Quotas",
      summary: "Migrated platform storage to MongoDB with Mongoose schemas, real scrypt/HMAC sessions, and explicit token caps.",
      highlights: ["Self-service device revocation and account deletion", "AES-256-GCM encrypted BYO API keys", "Accurate Telegram integration status indicator"],
      publishedAt: new Date(),
    },
  ]);
}

console.log(`Seeded MongoDB database "${dbName}" successfully.`);
await mongoose.disconnect();

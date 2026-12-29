export const BRAND = {
  name: process.env.NEXT_PUBLIC_APP_NAME || "PrepPulse",
  url: process.env.NEXT_PUBLIC_APP_URL || "http://localhost:3000",
  supportEmail: process.env.NEXT_PUBLIC_SUPPORT_EMAIL || "support@example.com",
  grievanceEmail: process.env.NEXT_PUBLIC_GRIEVANCE_EMAIL || "grievance@example.com",
  telegramUrl: process.env.NEXT_PUBLIC_TELEGRAM_SUPPORT_URL || "https://t.me/your_support_handle",
  manifestUrl: process.env.NEXT_PUBLIC_DOWNLOAD_MANIFEST_URL || "https://downloads.example.com/release.json",
  companionVersion: "v1.0.0",
  interviewVersion: "v1.0.0",
} as const;

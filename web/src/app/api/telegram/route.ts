import { NextRequest, NextResponse } from "next/server";
import { connectMongo } from "@/lib/mongodb";
import { getSessionUser } from "@/lib/auth";
import { TelegramSetting } from "@/lib/models";
import { encryptSecret, maskSecret } from "@/lib/crypto";

export async function GET() {
  const conn = await connectMongo();
  if (!conn) return NextResponse.json({ ok: true, mode: "preview", isConfigured: false, botHint: "" });
  const session = await getSessionUser();
  if (!session) return NextResponse.json({ error: "Please log in." }, { status: 401 });
  const doc = await TelegramSetting.findOne({ userId: session.userId }).select("isConfigured botHint chatId").lean();
  return NextResponse.json({ ok: true, isConfigured: Boolean(doc?.isConfigured), botHint: doc?.botHint || "", chatId: doc?.chatId || "" });
}

export async function POST(req: NextRequest) {
  const body = await req.json().catch(() => null);
  const botToken = String(body?.botToken || "").trim();
  if (!botToken) return NextResponse.json({ error: "Bot token is required." }, { status: 400 });

  const hint = maskSecret(botToken);
  const conn = await connectMongo();
  if (!conn || !process.env.ENCRYPTION_KEY_BASE64 || process.env.ENCRYPTION_KEY_BASE64.startsWith("replace-with-")) {
    return NextResponse.json({ ok: true, mode: "preview", isConfigured: true, botHint: hint });
  }
  const session = await getSessionUser();
  if (!session) return NextResponse.json({ error: "Please log in." }, { status: 401 });

  await TelegramSetting.findOneAndUpdate(
    { userId: session.userId },
    { encryptedBotToken: encryptSecret(botToken), botHint: hint, isConfigured: true },
    { upsert: true, new: true }
  );
  return NextResponse.json({ ok: true, isConfigured: true, botHint: hint });
}

export async function DELETE() {
  const conn = await connectMongo();
  if (!conn) return NextResponse.json({ ok: true, mode: "preview" });
  const session = await getSessionUser();
  if (!session) return NextResponse.json({ error: "Please log in." }, { status: 401 });
  await TelegramSetting.deleteOne({ userId: session.userId });
  return NextResponse.json({ ok: true, isConfigured: false });
}

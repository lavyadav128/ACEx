import { NextRequest, NextResponse } from "next/server";
import { encryptSecret, maskSecret } from "@/lib/crypto";
import { connectMongo } from "@/lib/mongodb";
import { getSessionUser } from "@/lib/auth";
import { UserKey } from "@/lib/models";

export async function GET() {
  const conn = await connectMongo();
  if (!conn) return NextResponse.json({ ok: true, mode: "preview", keys: [] });

  const session = await getSessionUser();
  if (!session) return NextResponse.json({ error: "Please log in." }, { status: 401 });

  const rows = await UserKey.find({ userId: session.userId }).select("kind providerId keyHint isActive updatedAt").lean();
  return NextResponse.json({ ok: true, keys: rows });
}

export async function POST(req: NextRequest) {
  const body = await req.json().catch(() => null);
  if (!body?.providerId || !body?.apiKey || !["ai", "stt"].includes(body.kind)) {
    return NextResponse.json({ error: "Invalid request payload." }, { status: 400 });
  }

  const hint = maskSecret(String(body.apiKey));
  const conn = await connectMongo();
  if (!conn || !process.env.ENCRYPTION_KEY_BASE64 || process.env.ENCRYPTION_KEY_BASE64.startsWith("replace-with-")) {
    return NextResponse.json({
      ok: true,
      mode: "preview",
      providerId: body.providerId,
      hint,
      message: "Set MONGODB_URI, AUTH_SESSION_SECRET & ENCRYPTION_KEY_BASE64 in web/.env.local to persist encrypted keys.",
    });
  }

  const session = await getSessionUser();
  if (!session) return NextResponse.json({ error: "Please log in." }, { status: 401 });

  const encryptedKey = encryptSecret(String(body.apiKey));
  await UserKey.findOneAndUpdate(
    { userId: session.userId, kind: body.kind, providerId: String(body.providerId) },
    { encryptedKey, keyHint: hint, isActive: true },
    { upsert: true, new: true }
  );

  return NextResponse.json({ ok: true, mode: "mongodb", providerId: body.providerId, hint });
}

export async function DELETE(req: NextRequest) {
  const providerId = req.nextUrl.searchParams.get("providerId");
  const kind = req.nextUrl.searchParams.get("kind");
  if (!providerId || !kind) return NextResponse.json({ error: "Missing providerId or kind." }, { status: 400 });

  const conn = await connectMongo();
  if (!conn) return NextResponse.json({ ok: true, mode: "preview" });

  const session = await getSessionUser();
  if (!session) return NextResponse.json({ error: "Please log in." }, { status: 401 });

  await UserKey.deleteOne({ userId: session.userId, kind, providerId });
  return NextResponse.json({ ok: true });
}

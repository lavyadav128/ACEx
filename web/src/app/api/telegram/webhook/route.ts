import { NextRequest, NextResponse } from "next/server";

export async function POST(req: NextRequest) {
  const secret = process.env.TELEGRAM_WEBHOOK_SECRET;
  if (secret && req.headers.get("x-telegram-bot-api-secret-token") !== secret) {
    return NextResponse.json({ error: "Unauthorized webhook request." }, { status: 401 });
  }
  const update = await req.json().catch(() => null);
  return NextResponse.json({
    ok: true,
    receivedUpdateId: update?.update_id ?? null,
  });
}

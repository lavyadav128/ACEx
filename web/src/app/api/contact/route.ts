import { NextRequest, NextResponse } from "next/server";
import { connectMongo } from "@/lib/mongodb";
import { ContactMessage } from "@/lib/models";

export async function POST(req: NextRequest) {
  const body = await req.json().catch(() => null);
  if (!body?.name || !body?.email || !body?.subject || !body?.message) {
    return NextResponse.json({ message: "All fields are required." }, { status: 400 });
  }
  if (String(body.message).length > 1000) {
    return NextResponse.json({ message: "Message must be 1000 characters or less." }, { status: 400 });
  }

  const conn = await connectMongo();
  if (!conn) {
    return NextResponse.json({
      ok: true,
      message: "Preview mode: message validated. Set MONGODB_URI in web/.env.local to store messages.",
    });
  }

  await ContactMessage.create({
    name: String(body.name).slice(0, 120),
    email: String(body.email).slice(0, 200),
    subject: String(body.subject).slice(0, 200),
    message: String(body.message).slice(0, 1000),
  });
  return NextResponse.json({ ok: true, message: "Thanks! Your message has been saved." });
}

import { NextRequest, NextResponse } from "next/server";
import { connectMongo } from "@/lib/mongodb";
import { getSessionUser } from "@/lib/auth";
import { InterviewSession } from "@/lib/models";

export async function GET() {
  const conn = await connectMongo();
  if (!conn) return NextResponse.json({ ok: true, mode: "preview", sessions: [] });

  const session = await getSessionUser();
  if (!session) return NextResponse.json({ error: "Please log in." }, { status: 401 });

  const rows = await InterviewSession.find({ userId: session.userId }).sort({ createdAt: -1 }).lean();
  return NextResponse.json({ ok: true, sessions: rows });
}

export async function POST(req: NextRequest) {
  const body = await req.json().catch(() => null);
  if (!body?.company) return NextResponse.json({ error: "Company is required." }, { status: 400 });

  const conn = await connectMongo();
  if (!conn) return NextResponse.json({ ok: true, mode: "preview" });

  const session = await getSessionUser();
  if (!session) return NextResponse.json({ error: "Please log in." }, { status: 401 });

  if (body.active) {
    await InterviewSession.updateMany({ userId: session.userId }, { active: false });
  }
  const created = await InterviewSession.create({
    userId: session.userId,
    company: String(body.company),
    jobDescription: String(body.jobDescription || ""),
    resumeName: String(body.resumeName || ""),
    language: String(body.language || "en"),
    format: body.format || "full",
    length: body.length || "balanced",
    tone: body.tone || "conversational",
    useStar: Boolean(body.useStar),
    naturalFillers: Boolean(body.naturalFillers),
    extraInstructions: String(body.extraInstructions || ""),
    active: Boolean(body.active),
  });
  return NextResponse.json({ ok: true, session: created });
}

export async function DELETE(req: NextRequest) {
  const id = req.nextUrl.searchParams.get("id");
  if (!id) return NextResponse.json({ error: "Missing id." }, { status: 400 });
  const conn = await connectMongo();
  if (!conn) return NextResponse.json({ ok: true, mode: "preview" });
  const session = await getSessionUser();
  if (!session) return NextResponse.json({ error: "Please log in." }, { status: 401 });
  await InterviewSession.deleteOne({ _id: id, userId: session.userId });
  return NextResponse.json({ ok: true });
}

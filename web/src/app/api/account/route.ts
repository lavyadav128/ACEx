import { NextResponse } from "next/server";
import { connectMongo } from "@/lib/mongodb";
import { getSessionUser, SESSION_COOKIE } from "@/lib/auth";
import { InterviewSession, TelegramSetting, User, UserDevice, UserDocument, UserKey } from "@/lib/models";

export async function DELETE() {
  const conn = await connectMongo();
  if (!conn) {
    return NextResponse.json({
      ok: true,
      message: "Preview mode: set MONGODB_URI & AUTH_SESSION_SECRET to permanently delete accounts from MongoDB.",
    });
  }

  const session = await getSessionUser();
  if (!session) return NextResponse.json({ error: "Please log in." }, { status: 401 });

  await Promise.all([
    UserKey.deleteMany({ userId: session.userId }),
    UserDocument.deleteMany({ userId: session.userId }),
    InterviewSession.deleteMany({ userId: session.userId }),
    TelegramSetting.deleteMany({ userId: session.userId }),
    UserDevice.deleteMany({ userId: session.userId }),
    User.deleteOne({ _id: session.userId }),
  ]);

  const res = NextResponse.json({ ok: true, message: "Your account and all MongoDB records have been permanently deleted." });
  res.cookies.set(SESSION_COOKIE, "", { httpOnly: true, path: "/", maxAge: 0 });
  return res;
}

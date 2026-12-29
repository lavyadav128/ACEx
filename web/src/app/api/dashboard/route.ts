import { NextResponse } from "next/server";
import { getSessionUser } from "@/lib/auth";
import { connectMongo, isMongoConfigured } from "@/lib/mongodb";
import { InterviewSession, TelegramSetting, User, UserDocument, UserKey } from "@/lib/models";

export async function GET() {
  if (!isMongoConfigured()) {
    return NextResponse.json({ authenticated: false, mode: "preview" }, { status: 401 });
  }
  const session = await getSessionUser();
  if (!session) {
    return NextResponse.json({ authenticated: false, error: "Not signed in." }, { status: 401 });
  }

  await connectMongo();
  const [user, aiKeys, sttKeys, resumes, activeSession, tg] = await Promise.all([
    User.findById(session.userId).select("username email planCode planExpiresAt createdAt").lean(),
    UserKey.countDocuments({ userId: session.userId, kind: "ai" }),
    UserKey.countDocuments({ userId: session.userId, kind: "stt" }),
    UserDocument.countDocuments({ userId: session.userId, docType: "resume" }),
    InterviewSession.findOne({ userId: session.userId, active: true }).lean(),
    TelegramSetting.findOne({ userId: session.userId }).select("isConfigured botHint").lean(),
  ]);

  if (!user) return NextResponse.json({ authenticated: false }, { status: 401 });

  return NextResponse.json({
    authenticated: true,
    user: {
      username: user.username,
      email: user.email,
      planCode: user.planCode || "free",
      planExpiresAt: user.planExpiresAt || null,
    },
    counts: { aiKeys, sttKeys, resumes },
    activeSession: activeSession
      ? {
          company: activeSession.company,
          language: activeSession.language,
          format: activeSession.format,
          tone: activeSession.tone,
        }
      : null,
    telegram: {
      isConfigured: Boolean(tg?.isConfigured),
      botHint: tg?.botHint || "",
    },
  });
}

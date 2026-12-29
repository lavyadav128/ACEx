import { NextRequest, NextResponse } from "next/server";
import { connectMongo } from "@/lib/mongodb";
import { User } from "@/lib/models";
import { SESSION_COOKIE, signSessionToken, verifyPassword } from "@/lib/auth";

function escapeRegex(str: string): string {
  return str.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
}

export async function POST(req: NextRequest) {
  const body = await req.json().catch(() => null);
  const rawIdent = String(body?.identifier || body?.email || "").trim();
  const identifier = rawIdent.toLowerCase();
  const password = String(body?.password || "");

  if (!identifier || !password) {
    return NextResponse.json({ error: "Email/username and password are required." }, { status: 400 });
  }

  const conn = await connectMongo();
  if (!conn) {
    return NextResponse.json(
      { error: "Database is not configured. Set MONGODB_URI in web/.env.local." },
      { status: 503 }
    );
  }

  const user = await User.findOne({
    $or: [
      { email: identifier },
      { username: { $regex: `^${escapeRegex(rawIdent)}$`, $options: "i" } },
    ],
  });
  if (!user || !verifyPassword(password, user.passwordHash)) {
    return NextResponse.json({ error: "Invalid email/username or password." }, { status: 401 });
  }

  const token = signSessionToken(user._id.toString(), user.username);
  const res = NextResponse.json({
    ok: true,
    user: {
      id: user._id.toString(),
      username: user.username,
      email: user.email,
      planCode: user.planCode || "free",
      planExpiresAt: user.planExpiresAt || null,
    },
  });
  res.cookies.set(SESSION_COOKIE, token, {
    httpOnly: true,
    sameSite: "lax",
    secure: process.env.NODE_ENV === "production",
    path: "/",
    maxAge: 7 * 24 * 60 * 60,
  });
  return res;
}

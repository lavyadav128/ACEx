import { NextRequest, NextResponse } from "next/server";
import { connectMongo } from "@/lib/mongodb";
import { User } from "@/lib/models";
import { hashPassword, SESSION_COOKIE, signSessionToken } from "@/lib/auth";

function escapeRegex(str: string): string {
  return str.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
}

export async function POST(req: NextRequest) {
  const body = await req.json().catch(() => null);
  const username = String(body?.username || "").trim();
  const email = String(body?.email || "").trim().toLowerCase();
  const password = String(body?.password || "");

  if (username.length < 3 || !email.includes("@") || password.length < 8) {
    return NextResponse.json({ error: "Enter a username (3+ chars), valid email, and password (8+ chars)." }, { status: 400 });
  }

  const conn = await connectMongo();
  if (!conn) {
    return NextResponse.json(
      { error: "Database is not configured. Set MONGODB_URI in web/.env.local." },
      { status: 503 }
    );
  }

  const existing = await User.findOne({
    $or: [
      { email },
      { username: { $regex: `^${escapeRegex(username)}$`, $options: "i" } },
    ],
  }).lean();
  if (existing) {
    return NextResponse.json({ error: "Email or username is already registered." }, { status: 409 });
  }

  const user = await User.create({ username, email, passwordHash: hashPassword(password) });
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
  try {
    const token = signSessionToken(user._id.toString(), user.username);
    res.cookies.set(SESSION_COOKIE, token, {
      httpOnly: true,
      sameSite: "lax",
      secure: process.env.NODE_ENV === "production",
      path: "/",
      maxAge: 7 * 24 * 60 * 60,
    });
  } catch {
    // Allow creation even if AUTH_SESSION_SECRET isn't generated yet
  }
  return res;
}

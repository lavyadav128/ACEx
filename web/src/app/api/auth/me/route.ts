import { NextResponse } from "next/server";
import { getSessionUser } from "@/lib/auth";
import { connectMongo, isMongoConfigured } from "@/lib/mongodb";
import { User } from "@/lib/models";

export async function GET() {
  if (!isMongoConfigured()) {
    return NextResponse.json({ authenticated: false, mode: "preview", user: { username: "Demo User", planCode: "free" } });
  }
  const session = await getSessionUser();
  if (!session) {
    return NextResponse.json({ authenticated: false, mode: "mongodb", user: null }, { status: 401 });
  }
  await connectMongo();
  const user = await User.findById(session.userId).select("username email planCode planExpiresAt").lean();
  if (!user) return NextResponse.json({ authenticated: false, user: null }, { status: 401 });
  return NextResponse.json({ authenticated: true, mode: "mongodb", user });
}

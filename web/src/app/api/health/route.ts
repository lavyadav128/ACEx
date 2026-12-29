import { NextResponse } from "next/server";
import { connectMongo, isMongoConfigured } from "@/lib/mongodb";

export async function GET() {
  let dbConnected = false;
  if (isMongoConfigured()) {
    try {
      const conn = await connectMongo();
      dbConnected = Boolean(conn?.connection?.readyState === 1);
    } catch {
      dbConnected = false;
    }
  }
  return NextResponse.json({
    ok: true,
    database: "mongodb",
    mongoConfigured: isMongoConfigured(),
    mongoConnected: dbConnected,
    encryptionConfigured: Boolean(process.env.ENCRYPTION_KEY_BASE64 && !process.env.ENCRYPTION_KEY_BASE64.startsWith("replace-with-")),
    authSecretConfigured: Boolean(process.env.AUTH_SESSION_SECRET && !process.env.AUTH_SESSION_SECRET.startsWith("replace-with-")),
    timestamp: new Date().toISOString(),
  });
}

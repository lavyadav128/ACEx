import crypto from "crypto";
import { cookies } from "next/headers";

export const SESSION_COOKIE = "pp_session";

function getSessionSecret(): string {
  const s = process.env.AUTH_SESSION_SECRET;
  if (!s || s.startsWith("replace-with-")) {
    throw new Error("AUTH_SESSION_SECRET is not configured in web/.env.local.");
  }
  return s;
}

export function hashPassword(password: string): string {
  const salt = crypto.randomBytes(16).toString("hex");
  const hash = crypto.scryptSync(password, salt, 64).toString("hex");
  return `${salt}:${hash}`;
}

export function verifyPassword(password: string, stored: string): boolean {
  const [salt, keyHex] = stored.split(":");
  if (!salt || !keyHex) return false;
  const derived = crypto.scryptSync(password, salt, 64);
  const expected = Buffer.from(keyHex, "hex");
  if (derived.length !== expected.length) return false;
  return crypto.timingSafeEqual(derived, expected);
}

export function signSessionToken(userId: string, username: string): string {
  const payload = Buffer.from(
    JSON.stringify({ sub: userId, u: username, exp: Date.now() + 7 * 24 * 60 * 60 * 1000 })
  ).toString("base64url");
  const sig = crypto
    .createHmac("sha256", getSessionSecret())
    .update(payload)
    .digest("base64url");
  return `${payload}.${sig}`;
}

export function verifySessionToken(token: string): { userId: string; username: string } | null {
  try {
    const [payload, sig] = token.split(".");
    if (!payload || !sig) return null;
    const expected = crypto
      .createHmac("sha256", getSessionSecret())
      .update(payload)
      .digest("base64url");
    const a = Buffer.from(sig);
    const b = Buffer.from(expected);
    if (a.length !== b.length || !crypto.timingSafeEqual(a, b)) return null;
    const parsed = JSON.parse(Buffer.from(payload, "base64url").toString("utf8"));
    if (!parsed?.sub || !parsed?.exp || Date.now() > parsed.exp) return null;
    return { userId: String(parsed.sub), username: String(parsed.u || "") };
  } catch {
    return null;
  }
}

export async function getSessionUser(): Promise<{ userId: string; username: string } | null> {
  if (!process.env.AUTH_SESSION_SECRET || process.env.AUTH_SESSION_SECRET.startsWith("replace-with-")) {
    return null;
  }
  const store = await cookies();
  const token = store.get(SESSION_COOKIE)?.value;
  if (!token) return null;
  return verifySessionToken(token);
}

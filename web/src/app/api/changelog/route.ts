import { NextResponse } from "next/server";
import { connectMongo } from "@/lib/mongodb";
import { ChangelogEntry } from "@/lib/models";
import { CHANGELOG_ITEMS } from "@/lib/mock-data";

export async function GET() {
  const conn = await connectMongo();
  if (!conn) return NextResponse.json({ items: CHANGELOG_ITEMS, mode: "preview" });
  const rows = await ChangelogEntry.find({}).sort({ publishedAt: -1 }).lean();
  return NextResponse.json({ items: rows.length ? rows : CHANGELOG_ITEMS, mode: "mongodb" });
}

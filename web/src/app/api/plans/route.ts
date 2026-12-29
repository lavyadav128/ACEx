import { NextRequest, NextResponse } from "next/server";
import { PLANS } from "@/lib/catalog";
import { connectMongo } from "@/lib/mongodb";
import { Coupon, Plan } from "@/lib/models";

export async function GET(req: NextRequest) {
  const couponCode = req.nextUrl.searchParams.get("coupon")?.trim().toUpperCase();
  const conn = await connectMongo();

  if (!conn) {
    return NextResponse.json({
      plans: PLANS,
      mode: "preview",
      couponMessage: couponCode ? `Preview mode: configure MONGODB_URI to validate coupon "${couponCode}".` : undefined,
    });
  }

  const dbPlans = await Plan.find({ active: true }).lean();
  let couponMessage: string | undefined;
  let percentOff = 0;

  if (couponCode) {
    const found = await Coupon.findOne({ code: couponCode, active: true }).lean();
    if (!found || (found.validUntil && new Date(found.validUntil) < new Date())) {
      couponMessage = `Coupon "${couponCode}" is invalid or expired.`;
    } else {
      percentOff = found.percentOff;
      couponMessage = `Coupon "${couponCode}" applied: ${percentOff}% off!`;
    }
  }

  return NextResponse.json({
    plans: dbPlans.length ? dbPlans : PLANS,
    percentOff,
    couponMessage,
  });
}

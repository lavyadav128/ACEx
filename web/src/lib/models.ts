import mongoose, { Schema, Model } from "mongoose";

function getModel<T>(name: string, schema: Schema<T>): Model<T> {
  return (mongoose.models[name] as Model<T>) || mongoose.model<T>(name, schema);
}

// 1. Users
export interface IUser {
  username: string;
  email: string;
  passwordHash: string;
  planCode: string;
  planExpiresAt?: Date | null;
  createdAt: Date;
  updatedAt: Date;
}
const UserSchema = new Schema<IUser>(
  {
    username: { type: String, required: true, unique: true, trim: true, minlength: 3, maxlength: 32 },
    email: { type: String, required: true, unique: true, lowercase: true, trim: true },
    passwordHash: { type: String, required: true },
    planCode: { type: String, default: "free" },
    planExpiresAt: { type: Date, default: null },
  },
  { timestamps: true }
);
export const User = getModel<IUser>("User", UserSchema);

// 2. API Keys (AI + STT encrypted with AES-256-GCM)
export interface IUserKey {
  userId: mongoose.Types.ObjectId;
  kind: "ai" | "stt";
  providerId: string;
  encryptedKey: string;
  keyHint: string;
  isActive: boolean;
}
const UserKeySchema = new Schema<IUserKey>(
  {
    userId: { type: Schema.Types.ObjectId, ref: "User", required: true, index: true },
    kind: { type: String, enum: ["ai", "stt"], required: true },
    providerId: { type: String, required: true },
    encryptedKey: { type: String, required: true },
    keyHint: { type: String, required: true },
    isActive: { type: Boolean, default: true },
  },
  { timestamps: true }
);
UserKeySchema.index({ userId: 1, kind: 1, providerId: 1 }, { unique: true });
export const UserKey = getModel<IUserKey>("UserKey", UserKeySchema);

// 3. Resumes & Reference Documents metadata
export interface IUserDocument {
  userId: mongoose.Types.ObjectId;
  docType: "resume" | "reference";
  name: string;
  mimeType: string;
  sizeBytes: number;
  wordCount: number;
  contentText?: string;
}
const UserDocumentSchema = new Schema<IUserDocument>(
  {
    userId: { type: Schema.Types.ObjectId, ref: "User", required: true, index: true },
    docType: { type: String, enum: ["resume", "reference"], required: true },
    name: { type: String, required: true },
    mimeType: { type: String, default: "application/octet-stream" },
    sizeBytes: { type: Number, required: true, max: 10 * 1024 * 1024 },
    wordCount: { type: Number, default: 0 },
    contentText: { type: String, default: "" },
  },
  { timestamps: true }
);
export const UserDocument = getModel<IUserDocument>("UserDocument", UserDocumentSchema);

// 4. Interview Practice Sessions
export interface IInterviewSession {
  userId: mongoose.Types.ObjectId;
  company: string;
  jobDescription: string;
  resumeName: string;
  language: string;
  format: "full" | "key_points" | "bullets";
  length: "short" | "balanced" | "detailed";
  tone: "conversational" | "formal";
  useStar: boolean;
  naturalFillers: boolean;
  extraInstructions: string;
  active: boolean;
}
const InterviewSessionSchema = new Schema<IInterviewSession>(
  {
    userId: { type: Schema.Types.ObjectId, ref: "User", required: true, index: true },
    company: { type: String, required: true, trim: true },
    jobDescription: { type: String, default: "" },
    resumeName: { type: String, default: "" },
    language: { type: String, default: "en" },
    format: { type: String, enum: ["full", "key_points", "bullets"], default: "full" },
    length: { type: String, enum: ["short", "balanced", "detailed"], default: "balanced" },
    tone: { type: String, enum: ["conversational", "formal"], default: "conversational" },
    useStar: { type: Boolean, default: true },
    naturalFillers: { type: Boolean, default: false },
    extraInstructions: { type: String, default: "" },
    active: { type: Boolean, default: false },
  },
  { timestamps: true }
);
export const InterviewSession = getModel<IInterviewSession>("InterviewSession", InterviewSessionSchema);

// 5. Telegram Settings (encrypted bot token + accurate status)
export interface ITelegramSetting {
  userId: mongoose.Types.ObjectId;
  encryptedBotToken?: string;
  botHint?: string;
  chatId?: string;
  isConfigured: boolean;
}
const TelegramSettingSchema = new Schema<ITelegramSetting>(
  {
    userId: { type: Schema.Types.ObjectId, ref: "User", required: true, unique: true },
    encryptedBotToken: { type: String, default: "" },
    botHint: { type: String, default: "" },
    chatId: { type: String, default: "" },
    isConfigured: { type: Boolean, default: false },
  },
  { timestamps: true }
);
export const TelegramSetting = getModel<ITelegramSetting>("TelegramSetting", TelegramSettingSchema);

// 6. Connected Devices (self-service view & revoke)
export interface IUserDevice {
  userId: mongoose.Types.ObjectId;
  label: string;
  os: string;
  version: string;
  lastSeenAt: Date;
}
const UserDeviceSchema = new Schema<IUserDevice>(
  {
    userId: { type: Schema.Types.ObjectId, ref: "User", required: true, index: true },
    label: { type: String, required: true },
    os: { type: String, required: true },
    version: { type: String, required: true },
    lastSeenAt: { type: Date, default: Date.now },
  },
  { timestamps: true }
);
export const UserDevice = getModel<IUserDevice>("UserDevice", UserDeviceSchema);

// 7. Plans, Coupons & User Passes
export interface IPlan {
  code: string;
  name: string;
  category: "free" | "daily" | "weekly" | "monthly";
  durationDays: number;
  priceInr: number;
  aiMode: "byok" | "quota" | "sponsored";
  quotaText: string;
  popular: boolean;
  features: string[];
  active: boolean;
}
const PlanSchema = new Schema<IPlan>({
  code: { type: String, required: true, unique: true },
  name: { type: String, required: true },
  category: { type: String, enum: ["free", "daily", "weekly", "monthly"], required: true },
  durationDays: { type: Number, default: 0 },
  priceInr: { type: Number, default: 0 },
  aiMode: { type: String, enum: ["byok", "quota", "sponsored"], default: "byok" },
  quotaText: { type: String, default: "" },
  popular: { type: Boolean, default: false },
  features: { type: [String], default: [] },
  active: { type: Boolean, default: true },
});
export const Plan = getModel<IPlan>("Plan", PlanSchema);

export interface ICoupon {
  code: string;
  percentOff: number;
  validUntil?: Date | null;
  active: boolean;
}
const CouponSchema = new Schema<ICoupon>({
  code: { type: String, required: true, unique: true, uppercase: true, trim: true },
  percentOff: { type: Number, required: true, min: 1, max: 90 },
  validUntil: { type: Date, default: null },
  active: { type: Boolean, default: true },
});
export const Coupon = getModel<ICoupon>("Coupon", CouponSchema);

// 8. Changelog Entries
export interface IChangelogEntry {
  product: "announcement" | "companion" | "interview";
  version?: string;
  title: string;
  summary: string;
  highlights: string[];
  publishedAt: Date;
}
const ChangelogEntrySchema = new Schema<IChangelogEntry>({
  product: { type: String, enum: ["announcement", "companion", "interview"], required: true },
  version: { type: String },
  title: { type: String, required: true },
  summary: { type: String, required: true },
  highlights: { type: [String], default: [] },
  publishedAt: { type: Date, default: Date.now },
});
export const ChangelogEntry = getModel<IChangelogEntry>("ChangelogEntry", ChangelogEntrySchema);

// 9. Contact Messages
export interface IContactMessage {
  name: string;
  email: string;
  subject: string;
  message: string;
}
const ContactMessageSchema = new Schema<IContactMessage>(
  {
    name: { type: String, required: true, maxlength: 120 },
    email: { type: String, required: true, maxlength: 200 },
    subject: { type: String, required: true, maxlength: 200 },
    message: { type: String, required: true, maxlength: 1000 },
  },
  { timestamps: true }
);
export const ContactMessage = getModel<IContactMessage>("ContactMessage", ContactMessageSchema);

// 10. Audit Logs
export interface IAuditLog {
  userId?: mongoose.Types.ObjectId | null;
  action: string;
  metadata: Record<string, unknown>;
}
const AuditLogSchema = new Schema<IAuditLog>(
  {
    userId: { type: Schema.Types.ObjectId, ref: "User", default: null },
    action: { type: String, required: true },
    metadata: { type: Schema.Types.Mixed, default: {} },
  },
  { timestamps: true }
);
export const AuditLog = getModel<IAuditLog>("AuditLog", AuditLogSchema);

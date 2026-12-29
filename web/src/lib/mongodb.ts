import dns from "dns";
import mongoose from "mongoose";

declare global {
  // eslint-disable-next-line no-var
  var _mongooseCache:
    | { conn: typeof mongoose | null; promise: Promise<typeof mongoose> | null }
    | undefined;
}

const cached = (global._mongooseCache ??= { conn: null, promise: null });

export function isMongoConfigured(): boolean {
  return Boolean(process.env.MONGODB_URI && process.env.MONGODB_URI.trim().length > 0);
}

/**
 * Expands a `mongodb+srv://` URI into a standard `mongodb://` replica-set URI
 * using an explicit DNS Resolver when Node.js on Windows defaults to 127.0.0.1.
 */
async function resolveMongoUri(rawUri: string): Promise<string> {
  if (!rawUri.startsWith("mongodb+srv://")) return rawUri;

  try {
    const servers = dns.getServers();
    if (servers.length === 0 || servers.every((s) => s === "127.0.0.1" || s === "::1")) {
      dns.setServers(["8.8.8.8", "1.1.1.1"]);
      dns.promises.setServers(["8.8.8.8", "1.1.1.1"]);
    }
  } catch {
    // Continue to explicit Resolver below
  }

  const parsed = new URL(rawUri);
  const host = parsed.hostname;
  const resolver = new dns.promises.Resolver();
  resolver.setServers(["8.8.8.8", "1.1.1.1"]);

  const [srvRecords, txtRecords] = await Promise.all([
    resolver.resolveSrv(`_mongodb._tcp.${host}`),
    resolver.resolveTxt(host).catch(() => [] as string[][]),
  ]);

  if (!srvRecords.length) return rawUri;

  const hosts = srvRecords.map((r) => `${r.name}:${r.port}`).join(",");
  const params = new URLSearchParams(parsed.search);

  for (const parts of txtRecords) {
    const txt = new URLSearchParams(parts.join(""));
    txt.forEach((v, k) => {
      if (!params.has(k)) params.set(k, v);
    });
  }
  if (!params.has("tls") && !params.has("ssl")) {
    params.set("tls", "true");
  }

  const auth =
    parsed.username
      ? `${parsed.username}${parsed.password ? `:${parsed.password}` : ""}@`
      : "";
  const pathname = parsed.pathname && parsed.pathname !== "/" ? parsed.pathname : "";
  return `mongodb://${auth}${hosts}${pathname}?${params.toString()}`;
}

export async function connectMongo(): Promise<typeof mongoose | null> {
  if (!isMongoConfigured()) return null;
  if (cached.conn && mongoose.connection.readyState === 1) return cached.conn;

  if (!cached.promise) {
    const rawUri = process.env.MONGODB_URI!.trim();
    const dbName = process.env.MONGODB_DB_NAME?.trim() || "preppulse";

    cached.promise = resolveMongoUri(rawUri)
      .then((resolvedUri) =>
        mongoose.connect(resolvedUri, {
          dbName,
          bufferCommands: false,
          maxPoolSize: 10,
        })
      )
      .catch((err) => {
        cached.promise = null;
        cached.conn = null;
        throw err;
      });
  }

  cached.conn = await cached.promise;
  return cached.conn;
}

export const FRESH_PASSWORD_WINDOW_SECONDS = 300;

type AmrEntry = {
  method?: unknown;
  timestamp?: unknown;
};

export function hasFreshPasswordAuthentication(
  claims: Record<string, unknown>,
  nowSeconds = Math.floor(Date.now() / 1000),
): boolean {
  if (!Number.isSafeInteger(nowSeconds) || nowSeconds < 0) return false;
  const amr = claims.amr;
  if (!Array.isArray(amr) || amr.length === 0) return false;

  const entries = amr as AmrEntry[];
  for (let i = 0; i < entries.length; i++) {
    const entry = entries[i];
    if (
      entry === null ||
      typeof entry !== "object" ||
      typeof entry.method !== "string" ||
      typeof entry.timestamp !== "number" ||
      !Number.isSafeInteger(entry.timestamp) ||
      entry.timestamp < 0
    ) return false;

    // Supabase documents AMR entries as newest-first. Reject malformed ordering
    // rather than guessing which authentication event should be trusted.
    if (i > 0) {
      const previousTimestamp = entries[i - 1].timestamp as number;
      const currentTimestamp = entry.timestamp as number;
      if (previousTimestamp < currentTimestamp) return false;
    }
  }

  const latest = entries[0];
  const latestTimestamp = latest.timestamp as number;
  if (entries.length > 1 && entries[1].timestamp === latestTimestamp) return false;
  if (latest.method !== "password") return false;
  if (latestTimestamp > nowSeconds) return false;
  return nowSeconds - latestTimestamp <= FRESH_PASSWORD_WINDOW_SECONDS;
}

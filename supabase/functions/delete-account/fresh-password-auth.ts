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
  if (latestTimestamp > nowSeconds) return false;
  if (nowSeconds - latestTimestamp > FRESH_PASSWORD_WINDOW_SECONDS) return false;

  // A TOTP event may immediately follow a password event during an MFA login.
  // Accept that sequence only when both independently timestamped events are fresh.
  const passwordEntry = latest.method === "password"
    ? latest
    : latest.method === "totp" && entries[1]?.method === "password"
    ? entries[1]
    : undefined;
  if (!passwordEntry) return false;

  const passwordTimestamp = passwordEntry.timestamp as number;
  if (passwordTimestamp > nowSeconds) return false;
  return nowSeconds - passwordTimestamp <= FRESH_PASSWORD_WINDOW_SECONDS;
}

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

  const validEntries = (amr as AmrEntry[]).filter((entry) =>
    entry !== null &&
    typeof entry === "object" &&
    typeof entry.timestamp === "number" &&
    Number.isSafeInteger(entry.timestamp) &&
    entry.timestamp >= 0 &&
    typeof entry.method === "string"
  );

  if (validEntries.length !== amr.length) return false;

  const latestTimestamp = Math.max(...validEntries.map((entry) => entry.timestamp as number));
  if (latestTimestamp > nowSeconds) return false;
  if (nowSeconds - latestTimestamp > FRESH_PASSWORD_WINDOW_SECONDS) return false;

  const latestEntries = validEntries.filter((entry) => entry.timestamp === latestTimestamp);
  return latestEntries.length > 0 && latestEntries.every((entry) => entry.method === "password");
}

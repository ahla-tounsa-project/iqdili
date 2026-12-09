import { assertEquals } from "jsr:@std/assert@1";
import { hasFreshPasswordAuthentication } from "./fresh-password-auth.ts";

const now = 1_800_000_000;

Deno.test("accepts a recent password authentication", () => {
  assertEquals(hasFreshPasswordAuthentication({ amr: [{ method: "password", timestamp: now - 60 }] }, now), true);
});

Deno.test("rejects password authentication older than five minutes", () => {
  assertEquals(hasFreshPasswordAuthentication({ amr: [{ method: "password", timestamp: now - 301 }] }, now), false);
});

Deno.test("rejects a newer non-password primary method", () => {
  assertEquals(hasFreshPasswordAuthentication({ amr: [
    { method: "oauth", timestamp: now - 5 },
    { method: "password", timestamp: now - 20 },
  ] }, now), false);
});

Deno.test("accepts fresh password followed by fresh TOTP MFA", () => {
  assertEquals(hasFreshPasswordAuthentication({ amr: [
    { method: "totp", timestamp: now - 5 },
    { method: "password", timestamp: now - 20 },
  ] }, now), true);
});

Deno.test("rejects TOTP when its password event is stale", () => {
  assertEquals(hasFreshPasswordAuthentication({ amr: [
    { method: "totp", timestamp: now - 5 },
    { method: "password", timestamp: now - 301 },
  ] }, now), false);
});

Deno.test("rejects TOTP without an immediately preceding password event", () => {
  assertEquals(hasFreshPasswordAuthentication({ amr: [
    { method: "totp", timestamp: now - 5 },
    { method: "oauth", timestamp: now - 20 },
    { method: "password", timestamp: now - 30 },
  ] }, now), false);
});

Deno.test("rejects future timestamps", () => {
  assertEquals(hasFreshPasswordAuthentication({ amr: [{ method: "password", timestamp: now + 1 }] }, now), false);
});

Deno.test("rejects string-only AMR because it has no verifiable authentication timestamp", () => {
  assertEquals(hasFreshPasswordAuthentication({ amr: ["password"] }, now), false);
  assertEquals(hasFreshPasswordAuthentication({ amr: ["oauth", "password"] }, now), false);
});

Deno.test("rejects missing or malformed AMR", () => {
  assertEquals(hasFreshPasswordAuthentication({}, now), false);
  assertEquals(hasFreshPasswordAuthentication({ amr: [{ method: "password", timestamp: "1800000000" }] }, now), false);
});

Deno.test("rejects ties containing a non-password method", () => {
  assertEquals(hasFreshPasswordAuthentication({ amr: [
    { method: "password", timestamp: now - 5 },
    { method: "oauth", timestamp: now - 5 },
  ] }, now), false);
});

Deno.test("rejects AMR entries that are not ordered newest-first", () => {
  assertEquals(hasFreshPasswordAuthentication({ amr: [
    { method: "password", timestamp: now - 20 },
    { method: "oauth", timestamp: now - 5 },
  ] }, now), false);
});

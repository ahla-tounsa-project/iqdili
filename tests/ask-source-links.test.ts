import {
  extractOfficialSources,
  isAdministrativeQuestion,
  isOfficialTunisianSourceUrl,
} from "../supabase/functions/ask-iqdili/source-links.ts";

function assert(condition: unknown, message: string): asserts condition {
  if (!condition) throw new Error(message);
}

Deno.test("accepts HTTPS Ministry of Interior source", () => {
  assert(isOfficialTunisianSourceUrl("https://interieur.gov.tn/services/card") !== null, "Ministry domain should be accepted");
});

Deno.test("accepts official gov.tn subdomains", () => {
  assert(isOfficialTunisianSourceUrl("https://portal.gov.tn/service") !== null, "gov.tn subdomain should be accepted");
});

Deno.test("rejects non-government and lookalike hosts", () => {
  assert(isOfficialTunisianSourceUrl("https://interieur-gov.tn/page") === null, "lookalike host must be rejected");
  assert(isOfficialTunisianSourceUrl("https://example.com/interieur.gov.tn") === null, "path text must not qualify as host");
});

Deno.test("rejects unsafe URL schemes, credentials and ports", () => {
  assert(isOfficialTunisianSourceUrl("http://interieur.gov.tn/page") === null, "HTTP must be rejected");
  assert(isOfficialTunisianSourceUrl("https://user:pass@interieur.gov.tn/page") === null, "credentials must be rejected");
  assert(isOfficialTunisianSourceUrl("https://interieur.gov.tn:8443/page") === null, "nonstandard port must be rejected");
});

Deno.test("extracts and deduplicates official links only", () => {
  const sources = extractOfficialSources(
    "راجع [وزارة الداخلية](https://interieur.gov.tn/a) ثم https://example.com/no وhttps://interieur.gov.tn/a"
  );
  assert(sources.length === 1, "only one unique official link should remain");
  assert(sources[0].title === "وزارة الداخلية", "Markdown title should be retained");
  assert(sources[0].url === "https://interieur.gov.tn/a", "official URL should be retained");
});

Deno.test("caps returned source links at seven", () => {
  const answer = Array.from({ length: 9 }, (_, i) => `https://portal.gov.tn/page/${i}`).join(" ");
  assert(extractOfficialSources(answer).length === 7, "source list must be capped at seven");
});

Deno.test("recognizes common administrative question wording", () => {
  assert(isAdministrativeQuestion("كيفاش نعمل مضمون ولادة؟"), "birth certificate question should be administrative");
  assert(isAdministrativeQuestion("شنوة الوثائق لاستخراج بطاقة التعريف؟"), "ID card question should be administrative");
  assert(!isAdministrativeQuestion("شنوة أحسن وصفة كسكسي؟"), "recipe question should not be administrative");
});

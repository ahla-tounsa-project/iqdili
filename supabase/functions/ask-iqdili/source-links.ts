const OFFICIAL_TN_SOURCE_HOSTS = new Set([
  "interieur.gov.tn", "services.interieur.gov.tn",
  "khadamet.gov.tn", "idaraty.tn",
  "diwan.tn", "www.diwan.tn", "lois.tn", "www.lois.tn",
  "www.commune-tunis.gov.tn", "social.tn", "www.social.tn",
  "cnss.tn", "www.cnss.tn"
]);

export function isOfficialTunisianSourceUrl(rawUrl: string): URL | null {
  try {
    const url = new URL(rawUrl);
    const host = url.hostname.toLowerCase();
    const officialHost = host === "gov.tn" || host.endsWith(".gov.tn") ||
      OFFICIAL_TN_SOURCE_HOSTS.has(host);
    if (url.protocol !== "https:" || !officialHost || url.username ||
        url.password || (url.port && url.port !== "443")) return null;
    url.hash = "";
    return url;
  } catch {
    return null;
  }
}

export function extractOfficialSources(answer: string): Array<{ title: string; url: string }> {
  const candidates: Array<{ title: string; url: string }> = [];
  const markdownLinks = /\[([^\]]{1,180})\]\((https:\/\/[^\s)]+)\)/g;
  let match: RegExpExecArray | null;
  while ((match = markdownLinks.exec(answer)) !== null) {
    candidates.push({ title: match[1].trim(), url: match[2] });
  }
  const bareUrls = /https:\/\/[^\s<>)\]]+/g;
  for (const raw of answer.match(bareUrls) || []) {
    candidates.push({ title: "فتح المصدر الرسمي", url: raw.replace(/[.,;!?،؛]+$/, "") });
  }
  const unique = new Map<string, { title: string; url: string }>();
  for (const candidate of candidates) {
    const url = isOfficialTunisianSourceUrl(candidate.url);
    if (!url || unique.has(url.href)) continue;
    unique.set(url.href, {
      title: candidate.title.replace(/[<>]/g, "").slice(0, 120) || "فتح المصدر الرسمي",
      url: url.href
    });
    if (unique.size >= 7) break;
  }
  return [...unique.values()];
}

export function isAdministrativeQuestion(question: string): boolean {
  return /وثائق|وثيقة|إجراءات|معاليم|معلوم|رسوم|أجل|آجال|شروط|ترخيص|بطاقة|جواز|رخصة|قانون|إدارة|إداري|استخراج|تجديد|ضياع|فاقد|مضمون|ولادة|شهادة|جنسية|إقامة|تصريح|مطلب|ترسيم|تسجيل|عقد|أداءات|أهلية/.test(question);
}

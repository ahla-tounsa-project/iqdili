#!/usr/bin/env python3
"""Guardrails for source verification in Tunisian administrative answers."""
from pathlib import Path

source = Path("supabase/functions/ask-iqdili/index.ts").read_text(encoding="utf-8")
source_links = Path("supabase/functions/ask-iqdili/source-links.ts").read_text(encoding="utf-8")
required = {
    "requires directly checked official Tunisian sources": "تحققت منه مباشرة في صفحة رسمية تونسية" in source,
    "keeps platform overview answers local while requiring search elsewhere": "الاستثناء المحدد هو السؤال عن أقسام أحلى توانسة وخدماتها الحالية" in source,
    "distinguishes first issue, renewal, and loss": "استخراج لأول مرة أو تجديد أو ضياع" in source,
    "rejects search snippets as sufficient evidence": "لا تعتبر صفحات التجميع أو المدونات أو مقتطفات محرك البحث مصدراً رسمياً" in source,
    "forbids guessing missing administrative details": "لا تضعه ضمن قائمة الوثائق المطلوبة" in source,
    "prevents treating residence proof as nationality proof": "لا تقل إن شهادة إقامة تثبت الجنسية" in source,
    "requires source links beside requirements": "ضع بجانب كل مجموعة من الشروط رابط الصفحة الرسمية" in source,
    "requires uncertainty disclosure when official evidence is unavailable": "لم تتمكن من تأكيده" in source,
    "extracts direct official source URLs": "function extractOfficialSources" in source_links,
    "restricts source links to Tunisian government domains": 'host.endsWith(".gov.tn")' in source_links,
    "blocks administrative answers without official links": "isAdministrativeQuestion(question) && sources.length === 0" in source,
    "detects common administrative wording beyond exact document names": "مضمون|ولادة|شهادة|جنسية|إقامة|تصريح|مطلب" in source_links,
    "returns structured sources to the frontend": "sourcesLabel:" in source,
    "frontend accepts Ministry of Interior links": "services.interieur.gov.tn" in Path("index.html").read_text(encoding="utf-8"),
}
for name, passed in required.items():
    print(("PASS" if passed else "FAIL") + ": " + name)
if not all(required.values()):
    raise SystemExit(1)
print(f"PASS: {len(required)} administrative-source guardrails.")

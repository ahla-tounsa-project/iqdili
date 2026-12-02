#!/usr/bin/env python3
"""Guardrails for source verification in Tunisian administrative answers."""
from pathlib import Path

source = Path("supabase/functions/ask-iqdili/index.ts").read_text(encoding="utf-8")
required = {
    "requires directly checked official Tunisian sources": "تحققت منه مباشرة في صفحة رسمية تونسية" in source,
    "keeps platform overview answers local while requiring search elsewhere": "الاستثناء المحدد هو السؤال عن أقسام أحلى توانسة وخدماتها الحالية" in source,
    "distinguishes first issue, renewal, and loss": "استخراج لأول مرة أو تجديد أو ضياع" in source,
    "rejects search snippets as sufficient evidence": "لا تعتبر صفحات التجميع أو المدونات أو مقتطفات محرك البحث مصدراً رسمياً" in source,
    "forbids guessing missing administrative details": "لا تضعه ضمن قائمة الوثائق المطلوبة" in source,
    "prevents treating residence proof as nationality proof": "لا تقل إن شهادة إقامة تثبت الجنسية" in source,
    "keeps official verification internal without showing source links": "استعمل الصفحات الرسمية للتحقق داخلياً من كل شرط" in source and "لا تعرض للمستخدم أسماء المصادر أو روابطها أو إحالات إليها" in source,
    "requires uncertainty disclosure when official evidence is unavailable": "لم تتمكن من تأكيده" in source,
    "does not append source names or reference lists": "لا تذكر أسماء المصادر ولا تعرض روابطها أو قائمة مراجع في نهاية الإجابة" in source,
}
for name, passed in required.items():
    print(("PASS" if passed else "FAIL") + ": " + name)
if not all(required.values()):
    raise SystemExit(1)
print(f"PASS: {len(required)} administrative-source guardrails.")

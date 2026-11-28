#!/usr/bin/env python3
"""Ensure Groq failures produce useful, bounded diagnostics without leaking secrets."""
from pathlib import Path

source = Path("supabase/functions/ask-iqdili/index.ts").read_text(encoding="utf-8")
start = source.find('if (!aiResponse.ok) {')
end = source.find('\n    const aiData =', start)
assert start >= 0 and end > start, "Groq failure handler not found"
block = source[start:end]

checks = {
    "provider error is parsed as JSON, not logged raw": "await aiResponse.json().catch(() => null)" in block,
    "user question is redacted": '.replaceAll(question, "[user question redacted]")' in block,
    "Groq key pattern is redacted": '.replace(/gsk_[A-Za-z0-9_-]+/g, "[key redacted]")' in block,
    "Bearer token pattern is redacted": '.replace(/Bearer\\s+\\S+/gi, "Bearer [redacted]")' in block,
    "provider message is bounded": ".slice(0, 500)" in block,
    "provider code is bounded": "providerError.error.code.slice(0, 80)" in block,
    "provider type is bounded": "providerError.error.type.slice(0, 80)" in block,
    "logs contain only selected diagnostic fields": "code: providerCode" in block and "type: providerType" in block and "message: safeProviderMessage" in block,
    "raw body and credentials are not logged": "console.error(\"Groq request failed\", aiResponse.status);" not in block and "groqApiKey" not in block and "Authorization" not in block,
    "public error remains generic": 'return reply({ error: "صار خلل مؤقت في إعداد الإجابة. عاود بعد شوية." }, 502);' in block,
}
for name, passed in checks.items():
    print(("PASS" if passed else "FAIL") + ": " + name)
if not all(checks.values()):
    raise SystemExit(1)
print(f"PASS: {len(checks)} Groq diagnostic safety checks.")

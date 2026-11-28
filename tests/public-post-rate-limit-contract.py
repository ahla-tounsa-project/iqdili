from pathlib import Path

source = Path("supabase/functions/submit-public-post/index.ts").read_text(encoding="utf-8")

# Every public submission (text-only or with an image) must pass through the
# same atomic IP-based hourly limiter exactly once before image processing.
assert source.count('rpc/consume_pending_image_rate_limit') == 1
limiter_at = source.index('rpc/consume_pending_image_rate_limit')
image_branch_at = source.index('    if (file) {')
insert_at = source.index('const insertResponse = await fetch')
assert limiter_at < image_branch_at < insert_at
assert 'getTrustedClientIp(req.headers)' in source
assert 'Public post rate limit check failed' in source
assert 'وصلت للحدّ المسموح لإرسال الإعلانات' in source
assert 'Pending image rate limit check failed' not in source

print("Public post hourly rate-limit contract checks passed.")

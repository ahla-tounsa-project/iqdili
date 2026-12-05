from pathlib import Path

ROOT = Path("supabase/functions")
FUNCTIONS = [
    "ask-iqdili", "submit-public-post", "upload-pending-image",
    "admin-approve-post", "admin-update-post-status", "admin-post-image",
    "delete-my-post", "delete-account", "my-posts", "admin-delete-post",
    "notify-admin-new-user",
]
OLD_HOST = "saahbii1978s.github.io"
NEW_HOST = "ahla-tounsa-project.github.io"

sources = {}
for name in FUNCTIONS:
    path = ROOT / name / "index.ts"
    assert path.is_file(), f"Missing Edge Function source: {path}"
    source = path.read_text(encoding="utf-8")
    sources[name] = source
    assert NEW_HOST in source, f"{name}: current Pages hostname is missing"
    assert OLD_HOST not in source, f"{name}: obsolete personal Pages hostname must not be reintroduced"
    assert 'ALLOWED_ORIGINS.has(req.headers.get("origin") || "")' in source, f"{name}: origin allowlist check is missing"

# Administrative writes must retain server-side authorization checks.
for name in ("admin-approve-post", "admin-update-post-status", "admin-post-image"):
    source = sources[name]
    assert "/auth/v1/user" in source, f"{name}: authenticated user lookup missing"
    assert "is_admin" in source, f"{name}: admin authorization RPC missing"

assert "/auth/v1/user" in sources["admin-delete-post"]
assert "is_owner" in sources["admin-delete-post"], "admin-delete-post: owner authorization missing"

# User-scoped reads/deletes must remain constrained to the authenticated user's ID.
assert '"user_id":"eq."+user.id' in sources["delete-my-post"] or '"user_id":"eq." + user.id' in sources["delete-my-post"]
assert 'user_id:"eq."+user.id' in sources["my-posts"] or 'user_id: "eq." + user.id' in sources["my-posts"]

# Approval must remove the private duplicate after the public copy is committed.
approval = sources["admin-approve-post"]
assert '"/storage/v1/object/pending-images"' in approval, "admin-approve-post: private image copy must be removed after approval"
assert "storage_cleanup_queue" in approval, "admin-approve-post: failed private image cleanup must be queued"

# Rejected pending posts must clean private images or enqueue a retry.
rejection = sources["admin-update-post-status"]
assert '&select=id,title,description,status,image_urls' in rejection, "admin-update-post-status: pending image paths must be loaded"
assert '"/storage/v1/object/pending-images"' in rejection, "admin-update-post-status: rejected private images must be removed"
assert r'+\.(jpg|jpeg|png|webp)' in rejection, "admin-update-post-status: image path extension regex must match normal filenames"
assert r'+\\.(jpg|jpeg|png|webp)' not in rejection, "admin-update-post-status: image path regex must not require a literal backslash"
assert 'storage_cleanup_queue' in rejection, "admin-update-post-status: failed image cleanup must be queued"

# Account deletion must retain the explicit confirmation and admin-account protection.
account = sources["delete-account"]
assert 'body.confirm !== "DELETE"' in account, "delete-account: explicit confirmation guard missing"
assert 'for (const roleTable of ["admins", "staff_roles"])' in account, "delete-account: admin and staff role protection checks missing"
assert account.index("/rest/v1/admin_notification_events") < account.index("// Remove the user's four categories of posts."), "delete-account: notification cleanup must happen before post deletion"

# Public submission, image upload, and AI requests must verify Turnstile
# against the current Pages hostname; the obsolete hostname is not accepted.
for name in ("ask-iqdili", "submit-public-post", "upload-pending-image"):
    source = sources[name]
    assert "verification.success !== true" in source, f"{name}: Turnstile success check missing"
    assert NEW_HOST in source and "verification.hostname" in source, f"{name}: Turnstile hostname verification missing"
    assert OLD_HOST not in source, f"{name}: obsolete Turnstile hostname must not be accepted"

print(f"PASS: {len(FUNCTIONS)} Edge Function source files use the current Pages hostname.")
print("PASS: admin authorization, user ownership, account deletion safeguards, and Turnstile checks remain present.")
print("NOTE: static source-contract checks only; these do not execute functions or contact production services.")

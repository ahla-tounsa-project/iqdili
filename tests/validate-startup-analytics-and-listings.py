#!/usr/bin/env python3
"""Regression checks for early page views, presence retry, and listing startup."""
from html.parser import HTMLParser
from pathlib import Path
import subprocess
import tempfile

HTML = Path("index.html").read_text(encoding="utf-8")


class InlineScripts(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.scripts = []
        self.current = None

    def handle_starttag(self, tag, attrs):
        if tag.lower() != "script":
            return
        attrs = dict(attrs)
        script_type = (attrs.get("type") or "text/javascript").lower()
        if attrs.get("src") or script_type not in {
            "text/javascript", "application/javascript", "module"
        }:
            self.current = None
            return
        self.current = []

    def handle_data(self, data):
        if self.current is not None:
            self.current.append(data)

    def handle_endtag(self, tag):
        if tag.lower() == "script" and self.current is not None:
            code = "".join(self.current)
            if code.strip():
                self.scripts.append(code)
            self.current = None


parser = InlineScripts()
parser.feed(HTML)
assert parser.scripts, "No inline JavaScript blocks were found"

for number, code in enumerate(parser.scripts, 1):
    with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8") as handle:
        handle.write(code)
        handle.flush()
        result = subprocess.run(
            ["node", "--check", handle.name],
            text=True,
            capture_output=True,
        )
    if result.returncode:
        raise SystemExit(
            f"Inline script {number} failed node --check:\n{result.stdout}{result.stderr}"
        )

checks = {
    "early page views are queued": "let pendingSitePageViews=[];" in HTML,
    "queue is bounded": "pendingSitePageViews.length<20" in HTML,
    "page views flush after client creation": "queuedPageViews.forEach(pageId=>recordSitePageView(pageId));" in HTML,
    "current two-argument analytics RPC is used": 'db.rpc("record_site_page_view",{p_page_key:pageId,p_session_id:sessionId})' in HTML,
    "presence initialization can retry": "sitePresenceRetryTimer=window.setTimeout" in HTML,
    "presence retry has generation guard": "sitePresenceGeneration" in HTML and "if(generation!==sitePresenceGeneration)return;" in HTML,
    "presence heartbeat timer is cleared on restart": "window.clearInterval(sitePresenceHeartbeatTimer)" in HTML,
    "sign-in restarts presence": 'if(event==="SIGNED_IN")' in HTML and 'notifyRecentConfirmedSignup(session);\n  restartSitePresence();' in HTML,
    "sign-out restarts presence": 'if(event==="SIGNED_OUT"){\n  restartSitePresence();' in HTML,
    "listing retry is one-time": "if(visibleListingSection&&!publicDataReadyRefreshDone){" in HTML and "publicDataReadyRefreshDone=true;\n  loadData();" in HTML,
    "late Supabase SDK load reconnects": 'supabaseSdkScript.addEventListener("load",connect,{once:true})' in HTML,
    "admin is warned when rejected-image cleanup needs follow-up": "if(result.cleanupPending)alert(result.message||" in HTML,
}
checks.update({
    "CV required name has an inline accessible error": 'id="cv-name-error"' in HTML and 'aria-describedby="cv-name-error"' in HTML,
    "CV required name field turns red when invalid": 'input[aria-invalid="true"]{border:2px solid #c62828' in HTML,
    "CV missing-name validation reveals and focuses the field": "nameError.hidden=false;" in HTML and 'nameField.setAttribute("aria-invalid","true")' in HTML and 'nameField.scrollIntoView({behavior:"smooth",block:"center"})' in HTML,
    "CV name error clears after typing": 'el("cv-name").addEventListener("input"' in HTML and 'el("cv-name-error").hidden=true;' in HTML,
})
failed = [name for name, passed in checks.items() if not passed]
for name, passed in checks.items():
    print(("PASS" if passed else "FAIL") + ": " + name)
if failed:
    raise SystemExit(1)
print(f"PASS: {len(parser.scripts)} inline JavaScript blocks passed Node syntax checks.")

# SHARED-ACCOUNTS-TOGETHER handoff

**Owner:** Cross-owner direct assignment (Accounts/Social, Together, shared integration).  
**AI agent:** Codex.  
**Branch:** feature/accounts-together-reform; no PR pushed and no Issue invented.  
**Date:** 2026-10-18.  
**Status:** Ready for cross-owner review; native device acceptance remains outstanding.  
**Base:** Existing branch/workspace retained; origin/main scope check reports the
pre-existing broad divergence and this task's explicitly approved cross-owner changes.

## Summary

Directed follows now define friendship, private requests require approval, and
persistent directed hiding/reconnection controls every account/content/contact
entry. Together adds one-to-one opt-in matching, authenticated chat, Bibi,
friend-created groups, versioned meal proposals, individual RSVP and explicit
attendance with idempotent streak credit. Historical V2 GPS/camera/test meals and
all existing streak/recovery limits remain.

## Files and shared impact

See [implementation report](../archive/reports/IMPLEMENTATION_REPORT-2026-10-18.md) for the file groups,
API, migration mapping, commands, exact tests and outstanding hardware checks.
The direct leader assignment authorizes High-impact schema/auth/privacy/client
integration changes; no merge, push, deployment or destructive migration is authorized.

## Tests and known limits

Final combined backend: 172 passed. Client: 47 passed. Typecheck/lint/Ruff/web
export passed. Browser: 6 new flows and 11 V2 checks passed. Migration and real
TCP smoke passed; 23 launcher/utility tests passed, with one expected skip.
The report includes the transient Windows socket error and successful reruns. Native device acceptance remains unrun. Scope gate
failure is reported without changing ownership policy or base. Local private
backups and synthetic browser artifacts stay ignored.

## Integration notes

Run scripts/migrate_local.py from backend before starting the updated app; it
backs up recognized databases and upgrades to revision 0010. No reset is needed.
There is no paid AI, cloud dependency, new auth provider or required API key.
Legacy friend-code APIs now mean directed follow; callers must follow back
separately and accept private requests. Closed chats are never reopened by
reconnection. Review API/schema/OpenAPI together with the client types.

## Security/privacy

Backend session identity, current membership and restriction checks are
mandatory. Private photos are authenticated. Secret Bibi answers are never
serialized before reveal. Notifications recheck current target access and expose
only minimal reconnection consent information while a restriction is active.

## Local login regression follow-up - 2026-10-18

The login health gate was still checking revision 0007 and incorrectly displayed
the unavailable-service warning against the healthy 0010 API. Updated that gate
and added `e2e/service-health.mjs`, which failed before the fix and passed after.
The real running browser/API passed five checks including incompatible-revision
rejection, network failure/Retry, and login/Profile/logout with the existing local
test account. No account reset or credential logging was performed. Typecheck,
lint, 47 client tests and whitespace checks passed. No backend code changed;
backend tests were not rerun for this follow-up. Full commands and evidence
locations are recorded in docs/archive/reports/IMPLEMENTATION_REPORT-2026-10-18.md.

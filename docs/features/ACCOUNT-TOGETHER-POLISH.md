# Account and Together refinement contract

Authorized by the direct October 18 product refinement assignment. This extends the existing
account/Together reform without introducing another friendship, chat or streak system.

Account preferences: Bibi suggestions, match celebrations, reduced motion, default post audience,
Social notifications and Together notifications. Defaults preserve existing behavior; preferences
are private and update through the authenticated account only.

Food Passport: up to three favorite catalog dishes, five shops to try, an invitation line and
up to three food stories selected from maintained prompts. Audience is private, approved followers
or public, with account privacy and restrictions checked first. Sharing one's story into an existing
authorized conversation explicitly shares that text with its members, like a normal message.

Secret Menu: each participant chooses a catalog dish and gives a short reason. The server holds
all answers until everyone finishes. Existing cancel/expiry/connection termination semantics apply.

Match reveal: a receipt per conversation member prevents repeated reveals across devices. Only a
real, active matching connection qualifies; seeing it does not follow anyone or change privacy.

Meal Tickets: derived from a completed meal with at least two confirmed attendees, not an RSVP.
Each attendee controls their public-sharing consent. Profile publication requires unanimous consent
from the current confirmed attendee set and profile access to every attendee. Restrictions override
ticket visibility and recovery. A ticket does not award additional streak credit.

Our Table: active group members propose catalog dishes/shops and vote once per proposal. The
owner/admin maintains the table description and signature dish. Planning from a suggestion opens
a new ordinary meal proposal; members still RSVP and confirm attendance individually.

Migration 0011 is additive and forward-only. No old migration is rewritten. Existing records are
preserved. API validation and authorization are server-side; mutations serialize through SQLite
transactions and unique constraints where retry deduplication is necessary.

## Completion follow-up - 2026-10-18

The leader directly requests prioritizing and completing existing Together and
Account features. Continue this task in the existing dirty branch; preserve all
unrelated work and saved accounts/media. This follow-up covers correctness,
privacy regression, client recovery/validation, API/schema documentation and
end-to-end evidence for the approved features above. It does not choose OPEN
product policies or add a new authentication, friendship, memory-editing or
streak system. No new schema migration, dependency, merge, push or deployment.

Affected paths: Account customization and Together activity/experience/meal code;
Profile/Settings/person/chat and related components/client types; focused backend,
client and browser tests, including scripts/web_smoke.py; main/migration import
ordering; media test isolation; the shared button's missing web toggle-state
accessibility metadata (additive, no visual/token/prop-contract change);
API/SCHEMA/generated OpenAPI; this contract, checkpoint and per-task handoff.
Shared edits are part of this coordinated completion assignment and remain
subject to human cross-owner review before integration.

Acceptance includes strict canonical ID bounds, real Taiwan calendar dates,
24-hour attendance guidance, one active Bibi prompt under rapid retries, private
Secret Menu cancellation/expiry, consent-controlled tickets, editable stale
Passport choices and draft preservation through transient chat transport errors.
Authorization denial must close private chat views. Complete the browser flows
using disposable accounts/SQLite/media, and distinguish simulated network faults
from real API state transitions and physical-device evidence.

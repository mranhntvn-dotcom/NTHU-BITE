# Local demo matching and 5 MB media handoff

Direct leader assignment on 2026-10-18; no invented Issue number. The request
authorizes local fictional account/public food data plus coordinated shared
media/client/API bound changes. Nothing was pushed, merged or deployed.

Created nine demo personas, 18 public imported food posts, six illustrative food
entries and two demo venues/shops. Portraits came from the supplied local folder;
food photos were downloaded once under the Unsplash License and credited in each
post and the source manifest. Fictional demographics are unrelated to the person
pictured. Original photos and existing users/data were preserved, with a private
pre-seed SQLite backup. Repeat seeding is idempotent.

Images now allow 5,000,000 decoded bytes; request/base64 bounds were updated
across every image endpoint. Removed the 16 MP application ceiling and fixed
1024/1600 px reductions, retaining private authorization, EXIF removal, format
checks and decompression-bomb safeguards. No schema migration is required.

Use [the local guide](../LOCAL_MATCHING_DEMO.md) and the ignored private
`.local/DEMO_ACCOUNTS.md` for login details. The running queue helper keeps one
demo partner searching, honors expiry/eligibility and never queues the tester.
`demo_taster` is ready to try matching without an already-consumed slot.

Validation: 174 backend tests passed; typecheck, lint, web export and scoped Ruff
passed. Client tests: 47 passed, one existing HTTP test blocked by Windows IPv4
ephemeral-port permission. Broad scripts Ruff reports three unrelated E501 lines.
No tests or assertions were removed. Live browser public feed/settings/high-res
crop/upload passed. Snapshot matching/chat/idempotency and original user/database
preservation passed. Evidence and exact limits are in docs/archive/reports/IMPLEMENTATION_REPORT-2026-10-18.md.
Native hardware acceptance was not run.

The required `--owner social --base origin/main` scope check returned 1 for this
explicitly cross-owner task and the existing broad baseline divergence. Policy
and base were not changed. Output: `.cache/local-demo-scope.txt`.

Review shared media policy, schemas/OpenAPI and all image entry points together.
Keep credentials, original portraits, downloaded assets and processed media out
of Git. Demo generation must remain an explicit local development action.

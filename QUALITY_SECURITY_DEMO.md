# Quality, Security, and Demo Delivery

## Definition of Done (required)

An Issue is `Done` only when:

1. Its acceptance criteria are demonstrated (not just written in prose).
2. Relevant unit/API tests have run; CI is green or failures are explicitly resolved.
3. A developer manually verifies UI flows when applicable.
4. Auth/ownership checks and meaningful error cases are covered.
5. Any API/schema/migration change is accompanied by updated contracts and approvals.
6. Per-task handoff exists and PR is reviewed by a **different team member**.
7. PR merged and core path smoke-tested in the integrated app.

## Suggested test tiers

- **Python unit:** food filtering/planning, 3-hour streak spacing, 3/day cap, 72-hour interval, recovery edge cases.
- **FastAPI API:** auth rejection/ownership, post creation, completed two-party check-in, GPS/manual label, protected private media, duplicate attempts.
- **Frontend:** TypeScript strict checking + lint; manual navigation, photos, loading/empty/error states on phone and web.
- **Cross-module smoke:** login → Discover → Planner → create post → invite/confirm Together → view private memory → verify streak.
- **CI:** Python format/lint/tests and TypeScript lint/typecheck on PRs. Add heavier tests only if justified.

## Security minimums

- Passwords hashed with a modern password hashing algorithm; use well-maintained libraries, not homemade cryptography.
- Server validates authorization for **each** protected endpoint and image; never rely on hidden UI buttons.
- Auth secrets in env vars only; `.env`, SQLite contents, upload directory and test people's personal data ignored by Git.
- Reject invalid uploads and oversize files; randomize filenames and prevent traversal; limit input lengths.
- Location is optional for non-GPS manual check-in and requested only when necessary; store minimal precision and retention for MVP, per team review.
- No public deployment with demo credentials or unsafe local auth without security review.
- For local HTTP on trusted LAN, treat traffic as **not encrypted**; use synthetic/demo accounts and data, not real passwords/private photos. HTTPS is necessary for a public deployment.

## Offline/local demo realities

- One laptop runs backend + SQLite + media store; clients on same reachable LAN call laptop IP (not `localhost` from a phone).
- Expo app may require a separate development server and compatible Expo Go/device setup; browser webcam/location/photo permissions can have secure-context requirements. Test on real devices *early*.
- Campus networks, mobile hotspots and firewalls can block peer connections. Rehearse a known-good private hotspot/router setup and firewall exceptions.
- GPS on simulators and indoors can be unreliable; label manual fallback and show it working.
- Keep anonymized, seeded demo data and backed-up SQLite/media snapshots; prepare a recorded backup walkthrough.
- Freeze new major features ahead of final demo (suggested 2026-12-13), fix regressions and rehearse end-to-end.

## Progress reporting

At each weekly meeting, show **running software**, not just AI claims. Each owner reports completed PRs, next Issues, blocked dependencies, tests/risks and a clear demonstration of Python contribution. Maintain weekly meeting minutes as required by course.

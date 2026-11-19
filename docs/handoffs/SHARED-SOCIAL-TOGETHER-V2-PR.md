# Proposed PR

Title: Add camera Social posts, persistent activity and two-photo Together meals

Together previously completed on mutual confirmation and allowed later gallery
memories. It now requires an accepted invitation at a selected canteen, mutual
arrival confirmation and one fresh square camera photo from each person before
completion/unchanged streak policy. Canteen proposals stop after the first
confirmation; each person may select their own shop once. A server-owned,
explicitly labeled dorm mode temporarily removes GPS, preserving test provenance.

Social adds camera4:5 blogs, optional-photo questions,2–4-option changeable-vote
polls with results after voting, likes/comments, optional venue/shop links and
adjustable avatar crop. In-app activity persists per-recipient read state and
drives accessible unread badges; target access checks follow current friendship,
audience and block rules. Meal boxes show two photos with reduced-motion-aware
card reveals and colored streak flames. Migration0007 preserves V1 history;
historical albums become read-only and pending V1 invites require reinvitation.

Validation:153 Python tests; Ruff;42 Node tests; TypeScript/ESLint;31 root script
tests (one expected skip); clean test/normal web exports; real TCP startup smoke;
three-account Edge workflow using explicitly separate in-process FastAPI transport
and a synthetic camera, with no page errors. Native devices and real campus GPS
remain unverified. Single-owner scope gates against origin/main fail for the
existing baseline plus this approved coordinated task; no exemptions hide that.

Integration: saved DB is backed up/upgraded and local dorm testing is configured.
The old schema0006 process initially blocked startup; a guarded Windows/UAC
restart resolved it. Backend0007 and Expo now run locally, with live real-HTTP
Edge login and the GPS-disabled Together banner verified. The launcher also now
decodes Metro's byte-array status response correctly; rerunning the user's exact
startup command exits0 and reuses the running services. Launcher preflight2 passed,
one expected skip. See
[handoff](SHARED-SOCIAL-TOGETHER-V2.md) for exact results, known limitations,
source/venue provenance and review scope. Exclude unrelated preexisting README
and app-description work when preparing commits. No merge/push is part of this task.

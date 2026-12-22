# Handoff index

One line per handoff, grouped by area, newest work first. When you add a handoff,
add its line here. Older entries are evidence from their date, not current status.

## Active (Dec 2026)

- [BIBI-WINDOWS-FIXES](BIBI-WINDOWS-FIXES.md) covers Bibi empty answers, Chinese requests on Windows, the new `agy` model and `tzdata`.
- [SHARED-README-SHOWCASE](SHARED-README-SHOWCASE.md) covers the product README, screenshots, and quickstart verification.
- [SHARED-FINAL-DEMO-INTEGRATION](SHARED-FINAL-DEMO-INTEGRATION.md) identifies the final demo candidate and how to verify it.
- [SHARED-VISION-DISH-UI](SHARED-VISION-DISH-UI.md) covers enabling and testing the Dish photo flow.
- [FOOD-FINAL-POLISH](FOOD-FINAL-POLISH.md) covers Planner rotation and dish illustrations.
- [SHARED-WINDOWS-LAUNCHER](SHARED-WINDOWS-LAUNCHER.md) covers the schema check in the Windows start script.

## Active (Nov 2026)

- [PITCH-AGY-DEBUG](PITCH-AGY-DEBUG.md) records the Bibi startup override, parser and Receipt client fixes, and live timings before the 23 November pitch.
- [CODEX-AVATAR-SPECIAL-POLISH](CODEX-AVATAR-SPECIAL-POLISH.md) covers the revised Gojo, Yuji, Sukuna and Kirito models and the Studio save checks.
- [CODEX-AVATAR-KNIGHT-REF](CODEX-AVATAR-KNIGHT-REF.md) covers the Lightning Knight model, face close-up, standalone GLB and verified Studio preset.
- [UX-STABILITY](UX-STABILITY.md): demo-journey e2e (Day/Night, 320/390/1280) replaces club.mjs and avatar-lobby.mjs; eslint 0 errors.
- [BIBI-AGY](BIBI-AGY.md): Bibi through the local Antigravity CLI (`BIBI_PROVIDER=agy`) and soft unverifiable constraints search with a warning.

- [SHARED-TEAM-PLAN-E2E-2026-11-12](SHARED-TEAM-PLAN-E2E-2026-11-12.md): two-person plan and 12-10 freeze, Table/Feed e2e repaired, how to run browser e2e.
- [VISION-FEWSHOT](VISION-FEWSHOT.md): recognize a dish from 3-5 photos (scaled cosine prototypes), leave-one-out threshold, CPU benchmark, leader runbook.
- [VISION-RECEIPT](VISION-RECEIPT.md): BITE Vision receipt mode via the local agy CLI (`POST /vision/receipt`, catalog matching).
- [SHARED-WEB-FEEDBACK-2026-11-12](SHARED-WEB-FEEDBACK-2026-11-12.md): pinned sheet actions and toasts, receipt dish box, Lunch Board feed, private tables with room codes, friend = mutual follow.
- [SHARED-REMOVE-BANNER-DATING](SHARED-REMOVE-BANNER-DATING.md): remove profile banner/dating UI, retire writes and banner reads with 410; preserve history.

- [SHARED-PROGRESSION-TESTS](SHARED-PROGRESSION-TESTS.md): progression route contracts, anti-cheat rules, privacy leak tests, Day and Night Market contrast tests.
- [SHARED-PROGRESSION-FRONTEND](SHARED-PROGRESSION-FRONTEND.md): Day Receipt / Night Market themes, Planner redesign, Club Pass and progression UI
- [SHARED-PROGRESSION-BACKEND](SHARED-PROGRESSION-BACKEND.md): frozen progression API, server ledger/economy, verified rewards, collection locks, privacy and actual backend checks.
- [SHARED-BITE-VISION-BACKEND](SHARED-BITE-VISION-BACKEND.md): local recognition API, raw-score rejection, offline training/evaluation/export pipeline and actual checks.
- [SHARED-SPRINT-TESTS](SHARED-SPRINT-TESTS.md): baseline test reports, BITE Vision contract tests, Brutal UI token tests, bugs found
- [SHARED-TUTORIAL](SHARED-TUTORIAL.md): interactive first-run tutorial for new accounts (replaces Trí T04).
- [SHARED-AVATAR-V3](SHARED-AVATAR-V3.md): avatar rebuild on the boy/girl base meshes. **Start here for avatar work.**
  Parts: [backend](SHARED-AVATAR-V3-BACKEND.md), [studio](SHARED-AVATAR-V3-STUDIO.md), [textures](SHARED-AVATAR-V3-TEXTURES.md)
- [SHARED-PROFILE-BANNER](SHARED-PROFILE-BANNER.md): full-page Profile and uploaded wallpaper; [focus/crop](SHARED-PROFILE-BANNER-FOCUS.md), [compact](SHARED-PROFILE-COMPACT.md)
- [SHARED-TABLE-PROFILE](SHARED-TABLE-PROFILE.md): Table Club and character Profile;
  [cohesion](SHARED-TABLE-PROFILE-COHESION.md), [acceptance](SHARED-TABLE-PROFILE-ACCEPTANCE.md)
- [SHARED-CLUB](SHARED-CLUB.md): local Club implementation; [refinement](SHARED-CLUB-REFINEMENT.md)
- [SHARED-ACCOUNTS-TOGETHER](SHARED-ACCOUNTS-TOGETHER.md): directed follows and private connections; [PR draft](SHARED-ACCOUNTS-TOGETHER-PR.md)
- [ACCOUNT-TOGETHER-POLISH](ACCOUNT-TOGETHER-POLISH.md), [SOCIAL-AVATAR-READERS](SOCIAL-AVATAR-READERS.md), [SOCIAL-PROFILE-BIO](SOCIAL-PROFILE-BIO.md)
- [LOCAL-DEMO-MATCHING](LOCAL-DEMO-MATCHING.md): demo matching data and 5 MB media limit
- [SHARED-EXPO-SDK58](SHARED-EXPO-SDK58.md): Expo SDK upgrade
- [SHARED-BRUTAL-UI](SHARED-BRUTAL-UI.md): Brutal design system v2, dish illustrations, launch intro (branch `feature/brutal-ui`)
  Phase 3 (shared screens): [Discover hero, Profile bento](SHARED-BRUTAL-UI-PHASE3.md)
- [SHARED-REPO-CLEANUP-2026-11-11](SHARED-REPO-CLEANUP-2026-11-11.md): repository cleanup and agent guide

## Superseded avatar work (v1/v2, wardrobe v3)

[SHARED-AVATAR-WARDROBE-V3](SHARED-AVATAR-WARDROBE-V3.md) ([backend](SHARED-AVATAR-WARDROBE-V3-BACKEND.md), [studio](SHARED-AVATAR-WARDROBE-V3-STUDIO.md)),
[SHARED-AVATAR-UNISEX](SHARED-AVATAR-UNISEX.md), [SHARED-AVATAR-STUDIO-UX](SHARED-AVATAR-STUDIO-UX.md),
[SHARED-AVATAR-V2](SHARED-AVATAR-V2.md), [SHARED-AVATAR-V2-PY](SHARED-AVATAR-V2-PY.md),
[SHARED-AVATAR-LOBBY](SHARED-AVATAR-LOBBY.md), [SHARED-AVATAR-LOBBY-PY](SHARED-AVATAR-LOBBY-PY.md),
[SHARED-AVATAR-CHIBI-COSTUMES](SHARED-AVATAR-CHIBI-COSTUMES.md), [SHARED-AVATAR-SHAPE-PASS-PY](SHARED-AVATAR-SHAPE-PASS-PY.md),
[SHARED-AVATAR-ACCESSORIES-PY](SHARED-AVATAR-ACCESSORIES-PY.md)

## Features (Oct 2026)

- Food: [FOOD-DISCOVERY-SORTING](FOOD-DISCOVERY-SORTING.md), [FOOD-M2A-DRAFT-FIX-001](FOOD-M2A-DRAFT-FIX-001.md), [MEAL-PLANNER-NUTRITION-SCHEDULE](MEAL-PLANNER-NUTRITION-SCHEDULE.md)
- Accounts/Social: [AUTH-USERNAME](AUTH-USERNAME.md), [AUTH-SIGNIN](AUTH-SIGNIN.md), [AUTH-FIX-01](AUTH-FIX-01.md), [02](AUTH-FIX-02.md), [03](AUTH-FIX-03.md), [FRIENDS-SOCIAL](FRIENDS-SOCIAL.md)
- Together: [TOGETHER-SWIPE-MATCHING](TOGETHER-SWIPE-MATCHING.md), [SHARED-SOCIAL-TOGETHER-V2](SHARED-SOCIAL-TOGETHER-V2.md) ([plan](SHARED-SOCIAL-TOGETHER-V2-PLAN.md), [PR](SHARED-SOCIAL-TOGETHER-V2-PR.md)), [SHARED-NOTIFICATIONS-PLAN](SHARED-NOTIFICATIONS-PLAN.md)
- UI: [SHARED-UI-DIRECTIONS](SHARED-UI-DIRECTIONS.md), [UI-REFRESH](UI-REFRESH.md), [UI-INSTAGRAM](UI-INSTAGRAM.md), [UI-REQUIREMENTS-2026-10-11](UI-REQUIREMENTS-2026-10-11.md)
- MVP integration: [MVP-COMPLETION](MVP-COMPLETION.md), [MVP-WEB](MVP-WEB.md), [LOCAL-MVP](LOCAL-MVP.md)

## Running, team and docs

[RUN-APP](RUN-APP.md), [SHARED-HOTSPOT-RUN](SHARED-HOTSPOT-RUN.md), [LOCAL-SERVER-2026-10-11](LOCAL-SERVER-2026-10-11.md),
[TEAMWORK-SETUP](TEAMWORK-SETUP.md), [TEAM-PUBLISH-001](TEAM-PUBLISH-001.md), [TEAM-PUBLISH-002](TEAM-PUBLISH-002.md),
[SHARED-ENGLISH-DOCS](SHARED-ENGLISH-DOCS.md), [APP-DESCRIPTION](APP-DESCRIPTION.md), [AUDIT-2026-10-10](AUDIT-2026-10-10.md),
[PROJECT-PROGRESS-2026-10-15](PROJECT-PROGRESS-2026-10-15.md), [PROJECT-PROGRESS-2026-10-18](PROJECT-PROGRESS-2026-10-18.md)

Meetings: [Week 7](SHARED-WEEK-7-MEETING-NOTES.md), [2026-10-23](SHARED-ACCOUNT-TOGETHER-WEEKLY-2026-10-23.md),
[2026-11-01](SHARED-WEEKLY-MEETING-2026-11-01.md), [2026-11-07](SHARED-WEEKLY-MEETING-2026-11-07.md)

## Proposal (finished 2026-10-31; files in `docs/proposal/`)

[TEXT](SHARED-PROPOSAL-TEXT.md), [RUBRIC-ALIGNMENT](SHARED-PROPOSAL-RUBRIC-ALIGNMENT.md), [ENGLISH-SCRIPTS](SHARED-PROPOSAL-ENGLISH-SCRIPTS.md),
[VIDEO-PLAN](SHARED-PROPOSAL-VIDEO-PLAN.md), [VIDEO-SHOTCRAFT](SHARED-PROPOSAL-VIDEO-SHOTCRAFT.md), [VIDEO-RENDER](SHARED-PROPOSAL-VIDEO-RENDER.md),
[FILM-REBUILD](SHARED-PROPOSAL-FILM-REBUILD.md), [HYPERFRAMES](SHARED-PROPOSAL-HYPERFRAMES.md), [FULL-HYPERFRAMES](SHARED-PROPOSAL-FULL-HYPERFRAMES.md),
[STORY-V2](SHARED-PROPOSAL-STORY-V2.md), [PROMO-MOTION-PLAN](SHARED-PROPOSAL-PROMO-MOTION-PLAN.md), [PROMO-REVISION](SHARED-PROPOSAL-PROMO-REVISION.md),
[PROMO-UPGRADE](SHARED-PROPOSAL-PROMO-UPGRADE.md), [PYTHON-BGM](SHARED-PROPOSAL-PYTHON-BGM.md), [SHOWCASE-TIMELINE](SHARED-PROPOSAL-SHOWCASE-TIMELINE.md),
[INTERACTIVE-SHOWCASE](SHARED-PROPOSAL-INTERACTIVE-SHOWCASE.md), [PRESENTATION-MORPH](SHARED-PROPOSAL-PRESENTATION-MORPH.md),
[PRESENTATION-RECOVERY](SHARED-PROPOSAL-PRESENTATION-RECOVERY.md), [PRESENTATION-SCRIPT-REVISION](SHARED-PROPOSAL-PRESENTATION-SCRIPT-REVISION.md)

## Early checkpoints (2026-10-10, checkpoint generator)

[CP-00](CP-00.md), [CP-01](CP-01.md), [CP-01A](CP-01A.md), [CP-01B](CP-01B.md), [CP-02](CP-02.md), [CP-03](CP-03.md), [CP-03A](CP-03A.md),
[CP-04](CP-04.md), [CP-04A](CP-04A.md), [CP-04B](CP-04B.md), [CP-05](CP-05.md), [CP-06](CP-06.md), [CP-06A](CP-06A.md)
- [CHAT-COMPOSER](CHAT-COMPOSER.md): chat message box focus ring on the pill and auto-growing input (2026-11-13).
- [BIBI-RANK](BIBI-RANK.md): Bibi best-match ranking, price ranges, preferences and reasons (2026-11-14).
- [COLOR-PICKER](COLOR-PICKER.md): Avatar Studio drag-to-pick colour square and hue bar replace hue/lightness strips (2026-11-19).
- [NATIVE-01](NATIVE-01.md): Android/Expo Go fixes: public profile stamps crash, Feed tutorial scroll fight, chat keyboard (2026-11-19).
- [TUTOR-HOLE-01](TUTOR-HOLE-01.md): tutorial spotlight is rounded to match the gold ring (2026-11-19).
- [CROP-01](CROP-01.md): photo crop with drag, pinch, wheel and a zoom slider instead of zoom buttons (2026-11-19).
- [BIBI-COLLAPSE-01](BIBI-COLLAPSE-01.md): collapse and expand Bibi's answer panel (2026-11-19).
- [CODEX-AVATAR-HAIR-REDO](CODEX-AVATAR-HAIR-REDO.md): boy and Special hair rebuilt as chunky rounded clumps with full scalp coverage (2026-11-19).
- [CODEX-AVATAR-OUTFIT-REDO](CODEX-AVATAR-OUTFIT-REDO.md): base wardrobe and Special outfit details, clean shoes and hems (2026-11-19).
- [CODEX-AVATAR-SWORDSMAN-REF](CODEX-AVATAR-SWORDSMAN-REF.md): Black Swordsman after the team sheet, swordsman boots, hip fix (2026-11-19).
- [AVATAR-RETIRE-SPECIALS-01](AVATAR-RETIRE-SPECIALS-01.md): three unfinished Specials retired; all 57 Studio icons regenerated (2026-11-19).
- [DEMO-POLISH](DEMO-POLISH.md): questions/polls default to Community; demo bots answer on topic and react at tables within seconds (2026-11-20).
- [FEED-MASONRY](FEED-MASONRY.md): two-column masonry feed from 700 px (2026-11-20).
- [AVATAR-ICONS-ITEM-ONLY](AVATAR-ICONS-ITEM-ONLY.md): Studio icons show the item alone in its best colour (2026-11-20).
- [QUEST](QUEST.md): daily check-in, faster early levels, rotating daily shop, wardrobe/shop buttons (2026-11-20).
- [TIPS](TIPS.md): one-time first-visit tips for features the tour skips (2026-11-20).
- [BLENDER-01](BLENDER-01.md): bpy finishing stage for avatar garments with GLB contract checks (2026-11-20).
- [AVATAR-HAIR-BLENDER](AVATAR-HAIR-BLENDER.md) and [AVATAR-HAIR-2-AND-FIXES](AVATAR-HAIR-2-AND-FIXES.md): anime-style layered hair, garment fit reverted to BLENDER-01 (2026-11-21).
- [AVATAR-FIT-AND-NEW](AVATAR-FIT-AND-NEW.md): NTHU puffer, bubble-tea beanie and chef apron modelled in Blender (2026-11-21).
- [OUTFIT-CODEC-01](OUTFIT-CODEC-01.md): outfit code v10 for more than 31 clothing items; v7-v9 unchanged (2026-11-21).
- [PITCH](PITCH.md): live table lobby/3D join pop-in, pitch.db script and pitch-mode bots (2026-11-21).
- [PLANNER-FIX-01](PLANNER-FIX-01.md): real meals only, hybrid CF/bandit taste signals, DPP-diverse options (2026-11-21).

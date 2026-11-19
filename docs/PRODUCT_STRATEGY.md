# NTHU BITE - market direction and validation plan

Analysis date: 2026-10-11. These are product hypotheses and proposed experiments, not survey results, growth commitments, or confirmed partnerships. This task did not authorize messaging organizations or releasing the app. Historical implementation observations below describe that date; later approved V2 contracts supersede them. The leader's 2026-10-15 English-only interface/documentation decision supersedes the earlier suggestion to add Traditional Chinese.

## Candid assessment of the app at the time

An Instagram-like interface is familiar but does not by itself justify installing another app. Two venues and eight DEMO dishes cannot support real dining decisions. The budget Planner existed without daily-plan persistence/nutrition at this analysis date. Together offered mutual confirmation, streak/recovery, and albums. Social had recently gained audiences/relationships but had not passed broad-release gates. See FRIENDS-SOCIAL handoff to distinguish code, tests, and operation.

| Feature | State at analysis date | Value to validate |
| --- | --- | --- |
| Social | Private/Friends/Community, authenticated feeds/images, independent Follow | Useful food recommendations rather than a duplicate Instagram photo feed |
| Friend | Code/QR, reciprocal acceptance, removal/blocking; required for Together/albums | Bring existing friends into real shared meals |
| Eat Together | Invite/accept/mutual confirmation, web GPS/manual, streak | Fewer steps from choosing food to inviting a friend; no dish/plan session link yet |
| Shared Memories | Contributions after completion for two current Friends | Meal-based relationship history without automatic public sharing |
| Locket inspiration | Intimate-photo design reference only | No direct widget delivery, push, or home-screen widget |
| Wrapped | Not implemented | Monthly/semester recap from available data, exported for voluntary sharing |

Do not combine UI, data, functionality, and release readiness into an unsupported completion percentage. A Community audience does not mean readiness for a campus-wide launch.

## Real alternatives

NTHU announced dining information/opening hours in its student information app. This establishes an alternative exists, not a direct review of the current app version. Another venue list alone is not enough differentiation. [Official NTHU announcement](https://ddfm.site.nthu.edu.tw/p/406-1494-257512,r8304.php?Lang=zh-tw).

Instagram announced reposts, an opt-in location-sharing map, and Friends in Reels. Do not position BITE on the claim that Instagram lacks friend connections or maps. The announcement described a US map rollout; it does not establish availability to every Taiwan account. [Meta, 2025-08-06](https://about.fb.com/news/2025/08/new-instagram-features-help-you-connect/).

Locket places friends' photos on home-screen widgets; BITE's album was not equivalent. [Locket Help](https://help.locket.com/en/articles/14225418-my-teen-asked-me-to-get-locket-what-is-it).

Dcard describes itself as a community for young people in Taiwan. Instagram, LINE, Dcard, and existing groups are potential recruitment channels; this research established no NTHU-specific usage figures. [Dcard About](https://about.dcard.tw/en).

## Proposed positioning

**"What should I eat at NTHU today, within my budget, and who can join me?"**

Solve a real dining decision before asking users to build a new social network. Solo value: budget/diet matching, reliable prices/sources, quick planning. Additional friend value: invite someone familiar, mutually confirm a meal, contribute to a two-person album, revisit history. Users may still prefer Instagram for wider sharing; BITE can support content they choose to take there.

Target journey, NOT fully implemented at the time: enter NT$100 and preferences -> choose real food from a dated menu -> invite a Friend from the dish/plan -> both confirm -> contribute private photos -> view a monthly recap. NT$100 is an example budget, not a verified price or savings promise.

Start with one segment: first-year/dorm friend groups or newly arrived international students. Their unfamiliarity and desire for connection are hypotheses requiring interviews. The original analysis suggested Traditional Chinese and English before a large trial; the current approved scope is English. Do not assume everyone needs the app or require strangers' friendship to use food discovery.

## Roles of Friend, Follow, Locket, and Wrapped

Follow supports content from food authors/clubs posting Community content. Friend supports a mutually accepted relationship, Together, and albums. Follow counts neither qualify users for meals nor unlock Friends posts. Albums do not become Social posts automatically; exporting another person's image needs a separate consent policy.

For Locket-style experiences, first validate whether people use in-app meal photo capture/contribution. Quick friend photo delivery, widgets, and push need separate specifications. An intermittently available local server cannot promise reliable continuous delivery. Prioritize real menus and usable invitations before widgets.

Start Wrapped monthly/per semester rather than waiting a year. Potential metrics: completed Together sessions, credited meals, distinct partners, and the user's own photos. Completion is two-account confirmation, not definitive proof of eating/spending. Streak count measures credit, not all meals. Longest streak needs an event-based definition/reconstruction; current count is not a record.

At the analysis date sessions stored no dish/venue/spend, so favorite venues, actual spending/savings, and consumed nutrition could not be inferred from plans. These metrics need relevant data and approved tasks. Sharing cards need preview; do not automatically include partner names, shared photos, GPS, or post to Instagram. Recaps support memories/invitations without replacing daily utility.

## Small real-user trial proposal

1. Interview10-15 students from one target segment about their last three meals, food choices, budget, invitations, and difficulties. Observe behavior; asking whether they would download an app is insufficient evidence.
2. Choose one dining area and verify5-8 stalls/venues with 30-50 real dishes, prices/servings/sources/update dates, correction reporting, and a named maintainer. These are trial targets, not an existing dataset.
3. Once core/server are stable, run a two-week trial with roughly 40-60 students from two existing dorm/class/club groups. Familiar groups let Together be tested without a campus-wide network.
4. Approach buddy/new-student organizers only with consent. NTHU's2026-2027 Newbie Program announcement had a15 June2026 application deadline; do not call it open recruitment or an established partnership. [NTHU OGA](https://oga.site.nthu.edu.tw/p/406-1524-309429,r9308.php?Lang=zh-tw).
5. With group/venue permission, share useful food tips and a trial QR through Instagram/LINE/Dcard or dining areas. Avoid spam and rewards solely for follows/check-ins. An accessible preview page could be a later experiment; anonymous reading is not approved.

Measure activation through useful meal selection/saving or Together completion, not registration alone. D7 means activated users performing a useful action on day 7 divided by activated users whose cohort is old enough; report n/N for small samples. Track friend groups completing at least two meals in14 days, invitation acceptance, and abandonment reasons. Roughly30% D7 is an adjustable initial target, not a researched benchmark. Distinguish plan events from confirmed meals; daily-plan saving was not yet implemented at the analysis date. Obtain consent for feedback; this task added no hidden tracking or analytics service.

If people return for food discovery but ignore Social, improve utility. A single invited photo followed by no return does not establish demand; improve the use case before adding gamification.

## Proposed completion order

- Real menus and update process; daily-plan saving; sourced nutrition without invented kcal/macros.
- Verify Friend/Follow/audiences and image authorization on phones; separately connect food/plan choices to Together invitations.
- Make post-meal albums easy and validate with small groups.
- Build a data-supported monthly recap, then consider quick photo delivery/widgets.
- Expand Community only after reporting/moderation, spam controls, stable hosting, QA, and distribution are addressed. NTHU verification is separate from BITE login; do not claim verification that does not exist.

The intended value is an affordable meal choice, easier meals with friends, and shared history worth keeping. Measure adoption in trials; visual familiarity and feature quantity do not guarantee success.

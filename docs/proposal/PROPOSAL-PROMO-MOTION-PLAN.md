# NTHU BITE — Motion-led proposal promo

> Editorial update: [Story-led V2](PROPOSAL-PROMO-STORY-V2.md) supersedes this
> document's narration, feature order, named team introduction and timeline
> treatment. Keep this file as the earlier production-method reference.

Prepared: 31 October 2026. Direct task: SHARED-PROPOSAL-PROMO-MOTION-PLAN.
Status: detailed production proposal. A follow-up creates Python BGM/SFX previews
and bilingual narration review under `artifacts/proposal-promo-motion/`; no new
film or voice recording has been produced. See the audio follow-up handoff.
Target submission: Week 8, 31 October. All public copy and narration are English.

## Direction and source authority

Make a five-minute product film in which a student's lunch decision becomes a
meal plan, a food story and an optional meal date. Use substantial motion graphics
and demonstrable app interactions, with readable outcomes between the set pieces.
The recommended title is **One lunch break. More possibilities.**

The course requirements come directly from [proposal.png](proposal.png).
`Proposal Example.pdf` (local course reference, kept in `.local/inputs/proposal/`) supplies a useful reasoning
sequence: What / Why / How / Vision, a Goal / Plan distinction for MVP and extras,
related work, named responsibilities, and a separate timeline for each member.
Borrow that information structure; re-stage it as animated scenes rather than
reproduce the example's slides or its running-app content. Related work appears
in the example but is not an additional weighted requirement on the supplied slide.

Use [the revised promo brief](PROPOSAL-PROMO-BRIEF.md) for previously supplied
names and presentation roles. The earlier face-recording and Remotion plans are
historical alternatives. This proposed cut uses HyperFrames HTML compositions
with GSAP as the visual runtime, an original synthetic English narrator and
graphic member introductions. No member face recording is a production input.

Inspected existing code includes Discover, Planner, PostComposer, MatchingSetup,
SwipeTogether and the actual color tokens. Inspected an existing full Discover
capture and the V2 repair notes. The current artifact checkpoint says V2 render
running; that is a saved report, not verified process state or a new render result.
Some prior handoffs refer to an absent HyperFrames artifact directory. Reuse only
files verified on disk; do not infer availability from those handoffs.

## Three possible films

| Direction | Story and visual language | Strength / tradeoff |
| --- | --- | --- |
| **A. One lunch break** — recommended | Follow one meal decision through real app states. A circular table motif connects food, budget, sharing and a date; it becomes a time marker in the team plan. | Connects emotional payoff with product evidence; requires coherent capture data across scenes. |
| B. Inside a Bite | Begin with a dish; separate its price, available nutrition and social meaning, then follow each through the app. Macro food photography, typographic masks and diagram reveals dominate. | Strong graphic opening; needs care to keep the middle from feeling like disconnected features. |
| C. Two seats | Follow two fictional adult students from independent lunch choices to reciprocal Likes and an accepted meal date. Intercut two real sessions and converge at a table. | Strong dating story; gives less emphasis to Food/Planner and requires more two-account recording. |

Develop A below. This is a recommendation for review, not a claim that a creative
direction has been selected by the user. B and C remain alternatives. No public
survey numbers, performance figures or successful integration claims are invented.

## Content budget and submission evidence

Target 1920 × 1080, 16:9, 30 fps, 300 seconds / 9,000 frames. Every transition,
credit and hold is inside those 300 seconds. Verify portal encoding/file-size
rules separately; they are not specified in the supplied materials.

| Required area | Course-grade weight | Allocation | What the examiner can verify |
| --- | --- | --- | --- |
| Problem and target user | 1% | 00:00–00:45, 45 s | NTHU student, meal/budget/social friction, reason to use; demand remains a hypothesis to test. |
| Realistic MVP and extras | 2% | 00:45–02:45, 120 s | Search, plan/save, Social/Profile, optional adult matching/date; local architecture; explicit extras boundary. |
| Balanced task distribution | 1% | 02:45–03:45, 60 s | Named bounded deliverables, actual ownership gaps, review/support and workload adjustment. |
| Individual timeline | 1% | 03:45–04:50, 65 s | Three personal lanes, dated outputs, mentor #2/#3 evidence/recovery. |
| Closing | No additional weight | 04:50–05:00, 10 s | Product takeaway, team and necessary production attribution. |

The weights total 5% of the course grade. Do not turn them into a completion
meter or imply that a visually impressive film guarantees the grade.

## Visual specification

Reuse app colors: white #FFFFFF, ink #000000, gray #666666 / #DBDBDB /
#F5F5F5, pink #C13584 and purple #833AB4. Color photographs retain natural color.
Use accents for the active action, mutual-match payoff and current timeline node.
Do not recolor app controls or introduce a new product design system.

Use local fonts and the actual wordmark. Preserve its letterforms rather than
invent a replacement logo; a separate circular table motif may travel around it.
Suggested 1080p types: hero 96–140 px, section 64–84 px, annotation 36–44 px,
caption 40–46 px. Measure Chinese member-name glyphs with a local supporting font.
Limit headlines to 8 words and explanatory overlays to 2 short lines per beat.

Place action in the inner 90% and essential text in the inner 80%. Reserve a
quiet caption region around y=900–972; frame UI above it so captions cannot hide
buttons. Check the final composition rather than trusting those coordinates.
No significant text/control may be cut by a crop, mask or rounded frame.

App coverage is a design target of at least 95 seconds of sourced UI evidence
within S03–S07, including about 40–60 seconds of continuous recorded interaction.
The remainder may use verified before/after states and explicitly editorial motion.
These are targets, not counts of existing footage. Aim for 35–45 shots overall:
short 1–3-second opening inserts, 4–8-second demo beats, 6–10-second team/date holds.

Use six major motion set pieces, with quiet result holds of 2–3 seconds. A large
camera move stops before the action is read. During reading, keep the UI front-on;
3D yaw/pitch is at most 6 degrees during transitions, returning to zero on controls.
Use x/y/scale/rotation/opacity on inner wrappers; titles stay still once landed.

Suggested motion values at 30 fps:

| Element | Timing / ease | Purpose |
| --- | --- | --- |
| Cursor travel | 0.35–0.60 s, power2.inOut | Follow one recorded action target at a time. |
| Editorial click ring | 0.25–0.40 s; scale 0.7 → 1.3, opacity 1 → 0 | Identify the actual click; distinguish it from native app feedback. |
| UI focus move | 0.65–0.90 s, power3.inOut | Move from full-screen context to a complete control group. |
| Graphic mask / match cut | 0.40–0.65 s, power3.inOut | Connect adjacent story objects. |
| Label stagger | 6–10 frames | Establish hierarchy without simultaneous competing reveals. |
| Small success accent | 0.40–0.60 s, back.out(1.2), maximum scale 1.04 | Mark a verified outcome; no perpetual bouncing. |
| Connector draw | 0.40–0.60 s | Lead the eye from input to result or from owner to deadline. |

BANNED for this cut: generic neon particle backgrounds, continuous floating
phones, repeated fade-and-slide entrances, cropped strips of app text, screens
tilted while reading, synthetic UI/prices presented as app results, random typing
unrelated to capture, unreadable dashboards, flashing transitions and music-led
cuts that interrupt a sentence. A secondary page label may aid navigation; do not
dock an ornamental logo over every scene.

## Locked proposal storyboard

Times are proposed slots, not measured voice durations. Frame intervals are
half-open. All sub-shots below fit inside their parent slot.

| ID | Time | Frames | Scene, action and result | Motion / sound / rubric |
| --- | --- | --- | --- | --- |
| S01 | 00:00–00:15 | 0–450 | `What’s for lunch?` A permitted food photo fills a circular crop; `What fits?` and `Who’s joining?` follow. End with the three decisions around one table motif. | Cutout choreography and typographic masks; short dish/utensil foley. Concrete problem, no long logo intro. |
| S02 | 00:15–00:45 | 450–1350 | Follow an explicitly fictional NTHU student: a meal choice, a limited budget, an invitation. Move from fragmented searches to the five real app areas. Title: `Made for NTHU students.` | Object match cuts; problem → response → user benefit. Brief capability comparison, no competitor logos or unsupported comparisons. |
| S03 | 00:45–01:10 | 1350–2100 | Discover: establish the whole viewport, type a fixture term, apply available filters, press `Search meals`, inspect a real returned dish. Title: `Find your next bite.` | Search-title mask becomes the real field; cursor taps actual controls; lift a complete dish panel and return it. Keep sourced or DEMO provenance visible. |
| S04 | 01:10–01:40 | 2100–3000 | Planner: select day, budget and mode; press `Optimize Meal Plan`; inspect a returned option, then save and reopen the day. Title: `A plan that fits.` | Budget input → editorial budget ribbon → option → calendar slot. Values come from the actual response; save and result holds. Python benefit is explicit. |
| S05 | 01:40–02:00 | 3000–3600 | Social/Profile: create a permitted food post with the visible audience; show resulting post, then a saved bio/avatar edit. Title: `Share a good bite.` | Food-photo match cut into composer; audience focus; avatar circle wipes into profile. Keep creation and result states distinct. |
| S06 | 02:00–02:30 | 3600–4500 | Together: explicit discovery opt-in, Like in each of two fictional adult sessions, match, chat, propose canteen/time, counterpart accepts. Title: `A match. A conversation. A meal.` | Two input traces converge only after the second Like; expand the actual match, focus chat, then date result. Optional adult dating and consent remain clear. |
| S07 | 02:30–02:45 | 4500–4950 | Show five-area MVP + Python/local feasibility, then a distinct optional Calories Cam concept. Titles: `Built for one semester.` / `Good to Have · Concept Preview`. | UI surface peels into client → Python → SQLite/private-media diagram; an optional branch separates physically. Concept has no fabricated calorie result. |
| S08 | 02:45–03:15 | 4950–5850 | Three real names and supplied presentation scopes, about 8 s each; last 6 s show shared integration and unassigned credits as pending. | iArt lower-third wipe; exact deliverable diagrams instead of generic profile cards. No invented workload equality. |
| S09 | 03:15–03:45 | 5850–6750 | Three 10-second beats: small end-to-end tasks; rotating review; blocker support and workload adjustment. Title: `Build. Review. Help each other.` | iArt infographic connectors draw A → B → C → A as reviewer links, not feature transfers. Show proposed process, not fake completed PRs. |
| S10 | 03:45–04:20 | 6750–7800 | Individual delivery calendar: six periods, three people, compact concrete outputs. Title: `One plan. Three accountable owners.` | A persistent time ruler expands; highlight one period across all lanes at a time. Date labels and personal deliverables hold still. |
| S11 | 04:20–04:50 | 7800–8700 | Mentor #2 then #3, 15 s each: planned vs actual, evidence, blocker, next deadline/support. | Planned path and actual marker are separate; pending evidence is neutral. No invented official meeting dates or completion progress. |
| S12 | 04:50–05:00 | 8700–9000 | Return to the table motif and real wordmark; tagline `Better meals. New connections. One shared table.` Team names and required audio attribution remain readable. | One final circular match cut, restrained sonic resolution; complete graphic lands by 04:53 and holds through the end. |

## App demonstrations: interaction choreography

Each demo follows **context → action → actual state change → readable result**.
Capture a continuous clean take first, then derive stills and editorial inserts
from that take. Retain the raw capture as evidence. A rendered MP4 shows an
interaction replay; it is not itself a live interactive application.

### Discover: 25 seconds

- 0–3: entire actual viewport, held front-on; orient the viewer to Discover.
- 3–8: focus the whole search/filter group; enter a rehearsed catalog term.
- 8–12: show the selected constraints and press `Search meals` or the actual apply
  control. The inspected code requires submission; typing alone is not live search.
- 12–19: let actual results appear, choose a dish, show its complete name and price.
- 19–25: hold the actual returned item, then return to context before the next cut.

### Planner: 30 seconds

- 0–5: select date, show budget and mode in the real planner form. NT$200 may be a
  rehearsal input because it is the inspected default; choose a feasible value
  against the disposable demo catalog, not a promised campus-price claim.
- 5–10: press `Optimize Meal Plan`, retaining real loading and response order.
- 10–18: highlight actual dishes, total and remaining budget as one coherent unit.
  A graphic ribbon may repeat those exact values; label it as an explanatory overlay.
- 18–24: select an option and the real save-to-date action; show the saved state.
- 24–30: revisit the day and hold persistence evidence. Missing nutrition stays
  visibly unknown; no nutrition completion animation without supplied data.

### Social and Profile: 20 seconds

- 0–4: frame the composer and its actual purpose/audience controls.
- 4–10: select a permitted audience, submit valid content and show the new post.
  Prefer a Question where a photo-free flow makes the capture concise; if showing
  a Meal blog, record the actual camera workflow using authorized test input.
- 10–16: open Profile, save a short synthetic bio or permitted avatar edit.
- 16–20: reopen the result. Never animate a gallery import as a camera capture.

### Together: 30 seconds

- 0–5: show explicit adult discovery consent and enable it. Matching profile save
  alone is not opt-in; preserve the privacy explanation.
- 5–10: first fictional adult account Likes a candidate. No match yet.
- 10–15: cut to the second account, show reciprocal Like and the actual match.
- 15–20: open the authorized chat; send a short permitted fictional invitation.
- 20–26: propose a canteen/time, then show the counterpart accepting it.
- 26–30: hold accepted details. An accepted date is not completed attendance.

If setup/form time is omitted, show a visible cut or `Edited demonstration` label;
do not compress a loading interval into a speed claim. Omit less important form
typing before shortening consent or result holds. If this sequence cannot be
captured clearly in 30 seconds, transfer up to 5 seconds from adjacent S05 within
the unchanged 120-second MVP budget and update all frame ranges together.

### Full-screen evidence and simulation rules

Prefer one consistent mobile-web capture around 430 × 900 CSS px at deviceScaleFactor
3, tested against the app layout, for the film's main experience. Clearly identify
it as an Expo web demo. Reuse the existing wide screenshots only if choosing a
consistent desktop-web cut; do not imply a desktop sidebar is a native phone UI.
Use two account views only where reciprocal interaction needs it; then return to
one large action panel. Desktop recording is a valid fallback with honest labels.

For each shot record viewport, source hash, route, scroll, control bounds in CSS
pixels, before/action/after timestamps and associated API outcome. Map a pointer
into the displayed frame with `stageX = originX + sourceX * scale`, likewise for Y,
including scroll/crop offsets. Verify that the pointer meets the visible button.
Use cursor graphics for web, tap indicators for touch capture; avoid a fake finger
covering the control. Refrain from adding a cursor to a still lacking action evidence.

Screenshot reconstruction can explain a verified transition; mark the segment
`Illustrative interaction` and do not describe it as continuous live footage.
Unimplemented behavior is `Concept Preview`. Existing captures contain
`DEMO menu · invented dishes and prices`; preserve that disclosure in close-ups.

## Six signature motion set pieces

1. **Three decisions become one interface — S01/S03.** A plate-sized photo crop
   and the questions arrive by different masks. The meal question aligns to the
   captured search field; the mask reveals the actual UI. The motif connects the
   question to its answer; it does not alter UI controls or fabricate a search.
2. **Budget becomes a saved day — S04.** Repeat the captured input and actual
   returned total in a single animated ribbon. Draw a connector into the real
   option, then into the saved day. Graphics surround the captured operation and
   stop for the result. Do not present a graphic sort as the Python algorithm itself.
3. **Two choices meet — S06.** Two Like traces arrive separately. A single bounded
   accent expansion follows the second verified response and reveals the match.
   This is editorial emphasis; retain the actual native match state beneath it.
4. **Inside the product — S07.** The UI plane moves aside to show client, Python
   logic and local storage. Draw request/response connectors in order. An extra
   feature takes a separate dashed branch labelled optional.
5. **Ownership becomes a working system — S08/S09.** Member-name mask reveals
   attach to deliverable symbols; a separate review loop links people. Review
   arrows never imply that one member performs another's assigned implementation.
6. **One calendar, three paths — S10/S11/S12.** A shared ruler expands into three
   personal lanes, then into checkpoint evidence. The circular marker returns to
   the closing table, giving the assessed planning material a visual story payoff.

## Named responsibilities and timeline content

The revised promo brief supplies 張明智 — Food Discovery / Python Budget Planner,
李仲哲 — Social only, 阮進英 — Profile Page. General repository ownership still
uses A Food, B Accounts/Social, C Together. This is a presentation-credit conflict
to resolve with the team; this media task does not change machine ownership rules.
Do not assign Together, authentication or privacy foundations to a named member
merely to make three equal-looking cards. Keep those credits pending in the draft.

| Name | Supplied scope | Proposed deliverable shown in S08 |
| --- | --- | --- |
| 張明智 | Food / Python Planner | Search/filter → affordable plan → save; budget/no-result checks and algorithm explanation. |
| 李仲哲 | Social only | Post → selected audience → feed outcome; relevant access/error cases and feature demonstration. |
| 阮進英 | Profile Page | Edit → validate → persist bio/avatar; permitted reader behavior and feature demonstration. |

Use the existing proposed reviewer rotation B reviews A, C reviews B, A reviews C.
Explain that each owner completes and understands their slice; compare remaining
effort weekly, pair on blockers, split oversized tasks and adjust commitments.
Balance is supported by work/evidence, not equal screen time or line counts.

| Period | Food / Planner | Social | Profile |
| --- | --- | --- | --- |
| By 31 Oct — proposal | Demo search/plan; list gaps | Demo post/audience; list gaps | Demo edit/save; list gaps |
| 1–10 Nov | Complete search and saved-plan outcomes | Complete posting/audience outcomes | Complete profile persistence outcomes |
| 11–17 Nov | Budget, empty results, missing data | Permission and error cases | Validation and avatar/access errors |
| 18–24 Nov — MVP pitch | Fix blockers; integrated rehearsal | Fix blockers; integrated rehearsal | Fix blockers; integrated rehearsal |
| 25 Nov–13 Dec — target freeze | Resolve reviewed food/planner feedback | Resolve reviewed Social feedback | Resolve reviewed Profile feedback |
| 14–27 Dec — final | Regression, algorithm explanation, demo | Regression, contribution evidence, demo | Regression, contribution evidence, demo |

In S10 show these six periods for 5 / 7 / 6 / 7 / 5 / 5 seconds respectively.
Each view has three compact personal outputs; do not display the full table as
tiny text. Proposed commitments are labelled `Proposed delivery plan`.

S11 has two 15-second checkpoint panels. Each has three member rows and fields
`Planned → Actual → Evidence → Blocker → Next deadline / Support`. Evidence should
link to actual work records in accompanying notes. Until those records are
provided, display `Evidence pending` in the draft. Confirm official mentor dates
before adding them. The 31 Oct 50% figure is a target, never measured completion.

## English narration draft

Read each paragraph as a separate take; the headings are not spoken. This draft
is conditional on the pictured flows being captured. Use present-tense operation
claims only for verified scenes; revise to planned behavior otherwise. Actual
take duration, pauses and pronunciation determine final fit, not a word estimate.
The last line fits before the final graphic hold. Names are shown graphically;
verify pronunciation separately if adding them to narration.

### S01 — Three decisions

What should I eat? What fits my budget? And who might share the table? A lunch
break starts with three small decisions. We want to bring them together.

### S02 — The student and the problem

NTHU BITE is a campus food and social app for NTHU students. Meal searches,
budget planning and invitations can happen in separate places. Our proposal
connects those choices around a familiar daily moment: lunch. Students can use
food planning on its own, or choose optional adult dating through meals. We will
test these needs with student feedback rather than assume demand.

### S03 — Discover

Start with Discover. Search the campus catalog, choose available filters, and
submit the search. Inspect the returned dish and its price before deciding.
The demonstration uses clearly identified test data. Our goal is a focused,
useful campus catalog, with transparent limits on what information is available.

### S04 — Planner

Next, give Planner a daily budget and a planning mode. Python evaluates meal
options and returns their actual costs. Choose a suitable option, save it to a
date, and revisit the saved day. Nutrition appears where sourced data exists;
missing values remain unknown. The outcome is a practical meal plan whose
choices and limits we can explain.

### S05 — Social and Profile

Share a food story with its selected audience, then see the result in Social.
Profile gives students a place for their bio and avatar. These are separate
actions with visible saved outcomes, and sharing still follows the app's access rules.

### S06 — Together

Together is optional dating through a shared meal. Explicitly enable discovery,
then Like or Pass. One Like is not a match: both people must choose each other.
A mutual match opens chat. Propose a canteen and time, and let the other person
accept. An accepted date is a plan to meet, not proof of attendance.

### S07 — Feasibility and extras

The MVP connects five areas through local Python, SQLite and protected photos.
Extras stay outside that commitment. Calories Cam is a concept without a promised
nutrition result.

### S08 — Individual responsibility

Our proposed deliverables make individual responsibility visible. Food and
Planner cover discovery, budget logic and saved plans. Social covers posting
and audience behavior. Profile covers editing and persistence. Each supplied
scope has a demonstrable outcome and relevant checks. Shared-feature contributor
credits still need team confirmation before we claim complete task coverage.

### S09 — Balance and support

Small tasks connect interface work to backend behavior and checks. Rotating
reviewers examine each other's work. Weekly demonstrations reveal blockers and
remaining effort. We pair on problems, split oversized tasks or adjust deadlines
so each owner can finish and explain their contribution. Actual work records
support our assessment of balance.

### S10 — Individual delivery plan

Each person has a dated delivery path. By the proposal, demonstrate an individual
slice and disclose its gaps. Early November completes the core outcomes. The
following week checks edge cases and access errors. By November twenty-fourth,
we target an integrated MVP rehearsal. Feedback then leads toward a December
feature freeze, regression checks and the final demonstration on December
twenty-seventh. These are proposed commitments, not completed progress.

### S11 — Checkpoints and recovery

At mentor check-ins two and three, compare each person's planned deliverable
with actual evidence: a demonstration, checks and a clear explanation. Record
what remains blocked, the next deadline and who will help. A delayed task should
produce a specific recovery action. Official checkpoint dates and actual progress
records will be confirmed before submission; we will not invent either.

### S12 — Closing

NTHU BITE. Better meals. New connections. One shared table.

## Audio and caption production

Use ElevenLabs for one consistent original stock/synthetic English narrator and
short foley/SFX. Reuse existing permitted takes where the words and delivery still
fit. Do not reuse an alignment file with a different take. Verify current available
voices/models and free quota at production time; historical handoffs are not current
account evidence. No paid generation, purchase or overage is assumed.

Voice direction: warm and clear, conversational, about 120–135 spoken words per
minute with pauses for demonstrated outcomes. Make the first question intimate,
the feature reveal confident, and the delivery-plan section precise. Avoid vocal
impersonation. Spell out spoken dates and rehearse “NTHU BITE”. Generate one test
paragraph before the remaining scenes, then only regenerate unsatisfactory takes.

Use the available timestamp-producing speech path where supported by the selected
model. The [official ElevenLabs timing endpoint](https://elevenlabs.io/docs/api-reference/text-to-speech/convert-with-timestamps)
returns character-level alignment; group the actual timed characters into words
and semantic phrases. If necessary align the exact audio locally. Do not divide
scene duration equally among words. Caption data, emphasized words and audio
offsets must share one source clock.

Apply the iArt caption principles selectively: 2-line phrase captions throughout,
with timed word emphasis on short opening/closing questions. Keep a whole phrase
stable in the assessed team/timeline scenes. Do not impose the skill's vertical
TikTok placement or perpetual per-word bouncing on this landscape proposal.

Music direction updated by direct user instruction: compose an original,
cheerful and optimistic instrumental in Python at **120 BPM**, with bright plucks,
soft keys, buoyant bass and light percussion. Each beat is exactly 15 frames at
30 fps; each 4/4 bar is 60 frames. Vary the arrangement for demo energy and
readable team/timeline sections. Use the generated separate music and SFX stems;
audition the preview before the final mix. No paid Music API or sourced track is
required. Provisional cue points follow the grid; conform them to actual spoken
anchor words and app actions before locking picture. Do not shorten consent or
reading time to force a beat alignment.

| Cue | Proposed ElevenLabs SFX prompt | Placement |
| --- | --- | --- |
| Dish | `Single gentle ceramic dish landing on a wooden table, dry close foley, no voices, no music.` | S01 opening object. |
| Interface | `One soft tactile click, short and clean, no bell tail, no background.` | Selected important actual clicks, not every cursor movement. |
| Plan | `Brief paper calendar flick and soft precise landing, no speech or music.` | S04 saved-day graphic. |
| Mutual match | `Warm two-note confirmation with a subtle organic tap, intimate, no loud sparkle or music bed.` | S06 second Like/result. |
| Transition | `Short smooth air movement, restrained and dry, no impact boom, no background.` | At most the major scene transitions. |
| Closing | `Gentle ceramic touch followed by a short warm tonal resolution, no voice, no background music.` | S12 motif landing. |

The [official SFX API](https://elevenlabs.io/docs/api-reference/text-to-sound-effects/convert)
supports text prompts and duration controls. Verify generated sounds by ear and
trim them; a requested duration does not guarantee a useful transient placement.
Reuse a small approved sound set rather than generate dozens of near-duplicates.

Mix speech, music and SFX as separate stems. Initial delivery targets: about
−16 LUFS integrated, true peak no higher than −1.5 dBTP; keep music approximately
10–16 dB below active speech and audition quiet syllables. These are production
targets, not course rules or measured results. Duck smoothly; avoid audible
pumping. Deliver matching BGM/no-BGM versions with speech/SFX in both.

## HyperFrames, GSAP and iArt implementation plan

HyperFrames owns the scene clock, preview and export; GSAP owns visual motion.
The [official HyperFrames GSAP guide](https://hyperframes.app/docs/3-guides/3-gsap-animation)
uses paused, registered timelines controlled by the runtime. Use labels/absolute
positions from [GSAP's timeline API](https://gsap.com/docs/v3/GSAP/Timeline/)
for action beats. Vendor/pin the selected compatible runtime and media locally;
do not depend on CDN availability during rendering.

“iArt” here follows the prior rebuild handoff: installed animated-infographic,
lower-thirds and caption-animation skills. No standalone iArt cloud tool/skill
was found. Apply their layout/reveal/timing principles in HTML/SVG/GSAP; their
Remotion code examples do not introduce Remotion as a second renderer. If another
service called iArt was intended, its identity/access remains a clarification.

Proposed separate production directory, not created by this planning task:

```text
artifacts/proposal-promo-motion/
  index.html                   # 300-second root, scene hosts and named audio
  compositions/                # one HTML template per S01–S12; captions separate
  assets/fonts/                # local font files with permitted redistribution
  assets/ui/                   # verified captures and bounds metadata
  assets/video/                # continuous recorded interaction takes
  assets/audio/                # source narration, SFX, music and final stems
  timeline.json                # authoritative scene/frame/audio/caption mapping
  provenance.json              # hashes, permissions, demo labels and capture source
  SPEC.md / STORYBOARD.md / REVIEW.md / README.md
  reports/                     # lint, sheets, render, encode, caption/audio checks
  out/                         # MP4s, SRT and allowlisted editable archive
```

Each scene has one `gsap.timeline({ paused: true })` registered with its own
composition ID after authoring the tweens. Use explicit `fromTo` endpoints when
repeated seeking must reconstruct a start state. Clip hosts carry stable IDs,
start/duration and track kind; animate children rather than the host's visibility.
Finite effects only: no timers, unseeded randomness, runtime network fetches or
infinite loops. Extend the timeline to its declared end hold to prevent truncation.
Use local media paths and IDs on every audio element. HyperFrames controls all
video/audio playback; do not script media play/pause/seek.

Search HyperFrames catalog for cursor, device stage, mask, lower-third, caption
emphasis and connector primitives before hand-building the retained effects.
Resolve real item names and review source before installation; no catalog items
were searched, installed or benchmarked during this documentation task.

The captured app remains its existing Expo/Reanimated product. GSAP does not need
to be installed in the app or alter its native motion. The video project has its
own dependencies; frontend/API/schema/auth/navigation/tokens remain unchanged.

## Production order and acceptance gates

1. **Content and source lock.** Confirm named shared-feature credits, proposed
   personal commitments, mentor dates/evidence, official upload constraints and
   media permissions. These gaps do not prevent a labelled draft/styleframe.
2. **Three styleframes.** Design the static final frame for Discover, mutual match
   and the individual timeline. Check hierarchy, complete control bounds and name
   glyphs. A still frame should communicate without the animation.
3. **10–15-second proof.** Build S04's input/action/result/save sequence with one
   narration test and candidate music. Validate motion quality, readability and
   render cost before producing the whole film. Do not estimate total render
   time from an unmeasured historical job.
4. **Isolated demo capture.** Use disposable synthetic SQLite/media and two adult
   demo accounts. Never run a launcher that could migrate/reset saved user data.
   Capture real operations, raw takes, hashes and state/action metadata. No app
   bug fixes are included in this media task; disclose and label missing flows.
5. **Narration and alignment.** Finalize scene text against evidence, generate or
   reuse permitted takes, record provider/voice/model/settings, derive captions.
   If a take overruns, edit wording/holds before considering any unnatural speedup.
6. **Assemble all scenes.** One source of timing; retain rubric allocations and
   result holds. Add the six major graphic sequences and sparse synchronized SFX.
7. **Preview and review.** Run HyperFrames check and snapshot review. Inspect every
   scene's entry/action/result, each cut seam and full-density timeline panels.
   Open the HyperFrames desktop app preview for editable review before delivery
   rendering. Follow the applicable skill's preview/render gate at production time.
8. **Export and delivery QA.** After that gate, render one picture master and both
   audio mixes. Inspect encoded media rather than only source stills. Verify
   duration/decoding/loudness/captions, listen to the full film and test playback.

Acceptance for the future film: all four rubric areas readable and spoken; all
12 scenes present; complete real controls with accurate pointers; actual search
submission and plan persistence; reciprocal consent before chat; explicit
MVP/extra boundary; no unverified progress or contributor claims; captions inside
safe areas, no missing assets, no audio clipping/masked speech; correct final
duration including container/audio tail. Review on a laptop/projector and a phone.

Deliver the H.264/AAC 1080p film, matching no-BGM cut, English SRT/script,
HyperFrames source with lockfile/local media, asset permissions and QA report.
The archive excludes keys, env files, private DB/media, dependencies and machine
paths. Course upload/public posting is a separate action.

If the deadline becomes tight, prioritize real demo evidence and all four rubric
areas, retain the six short set pieces, and reduce ornamental transitions. Build
a fully readable rough cut before spending time on optional visual variants.

## Open facts and planning-task validation

Before assessed submission: confirm the remaining Accounts/Together credits,
actual workload balance and commitments, mentor evidence/dates, portal rules,
pronunciation and soundtrack/asset permissions. A feature demo's operation and
native-device readiness require new checks; source inspection is not execution.

This task reads proposal sources, rules, skills, prior handoffs and selected app
source; it writes this plan and a handoff. Timeline arithmetic, document links
and the draft word budget are checked separately in the task log. No application
test suite, UI execution, new capture, HyperFrames render, audio generation,
account/quota check or subjective listening is represented as completed.

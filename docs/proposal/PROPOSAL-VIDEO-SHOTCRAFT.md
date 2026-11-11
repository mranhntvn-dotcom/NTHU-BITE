# NTHU BITE proposal — video-shotcraft production guide

> **Current direction — 29 October 2026:** Use
> [the revised promo brief](PROPOSAL-PROMO-BRIEF.md). It supersedes this guide's
> face clips, human narration, old B/C assignments and optional-feature examples.
> The current film uses rendered graphics/motion, original AI-generated English
> narration, and AI Calories Cam as a labeled Good to Have concept. The technical
> Shotcraft workflow below remains reference material where compatible with that
> brief; do not use the older copyable prompt unchanged.

Prepared: 29 October 2026. Direct task: SHARED-PROPOSAL-VIDEO-SHOTCRAFT;
no GitHub Issue supplied. Status: production guidance, not a rendered video.

Use this alongside [the existing production plan](PROPOSAL-VIDEO-PLAN.md),
which supplies the 12-scene English narration and 300-second storyboard, and
[the proposal](PROPOSAL.md), which explains the assessment requirements.
The user retains the promo-style proposal format and explicitly requires English.
This guide describes how to execute that format with the installed skill.

## Recommended approach

Build a five-minute product-launch proposal using real app recordings, restrained
motion graphics and three real member appearances. Use Shotcraft's reusable
motion implementations inside a separate Remotion project. Preserve the problem,
MVP, individual responsibilities and individual timeline required by the
[assignment slide](proposal.png).

The proposed output remains 1920×1080, 16:9, 30 fps, H.264 MP4 with AAC audio.
The timeline contains exactly **9,000 frames**, including all titles, transitions
and credits. Three 20-second face clips occupy 1,800 frames; the other scenes
occupy 7,200. Official submission constraints take precedence over these export
settings; confirm the portal, cutoff time, size limit and duration interpretation.

Shotcraft provides recipe cards, tuned TSX demos, screenshot/camera components,
audio assets, a complete template and an editing workbench. It does not supply
the team's recordings, verify app behavior, or guarantee generated English speech.
Its installed Gallery index contains 124 cards. Preview them in the
[shot library](https://vincentwei1021.github.io/video-shotcraft/library.html).

### Choose a production mode when starting the video

| Mode | Fit for this proposal | Tradeoff |
| --- | --- | --- |
| Direct Ink Press template | Useful as a short technical reference or separate teaser | Its 1,085-frame, approximately 36-second paper/ink desktop presentation does not cover this five-minute proposal. Extensive restructuring would be needed. |
| Autonomous free creation — recommended | The existing storyboard already defines the content. The agent can record its visual decisions, adapt selected cards and continue through production without repeated creative approvals. | The agent chooses composition and implementation details within the existing constraints. Missing essential recordings or factual inputs still need resolving. |
| Co-creation | Suitable if the team wants to select styleframes and individual effects before implementation | Includes confirmation of the brief, visual direction, shot mapping and complete storyboard; requires more team response time. |

This research task does not select a production mode on the user's behalf.
The execution prompt below explicitly selects autonomous free creation if the
user chooses to use it. The already selected promo format and English language
remain fixed in every mode.

## Visual and language specification

Extract final visual values from the selected recording candidate, starting with
[the actual client tokens](../../apps/client/src/components/tokens.ts) and
[the design system](../../DESIGN_SYSTEM.md). Existing source uses white surfaces,
black text, neutral separators and sparse pink/purple accents.

| Item | Direction for this video |
| --- | --- |
| Canvas | White `#FFFFFF`; black `#000000` can frame the reveal/outro, with white text. Keep app captures in their original colors. |
| Supporting colors | `#666666`, `#F5F5F5`, `#DBDBDB`; accents `#C13584` and `#833AB4`, used sparingly. No green graphic/status tokens. Food photography retains its original colors. |
| Typography | Reuse the app's available sans-serif family and existing BITE wordmark asset where available. Resolve the actual local font before capture; do not introduce a remote-font dependency. |
| Readable text | Start titles at 80–96 px. Shotcraft requires narration captions to have at least 56 px effective rendered height at 1080p and supporting text at least 32 px. Measure exported frames; CSS font size alone does not establish readability. |
| Layout | One main statement per shot; stable front-facing demos; approximately 5% safe margins. Crop to the important control rather than shrinking an entire desktop page. |
| Motion | Calm, friendly and deliberate. Simple fades/moves around 0.3–0.5 seconds; product reframing around 2–4 seconds. Preserve each selected card's critical timing and easing. |
| Holds | Brand lockup holds at least 30 frames; batch motion ends with at least 15 still frames. Important app results should stay readable for 2–3 seconds. |
| Language | English narration, face scripts, titles, captions, lower thirds, timeline and credits. Preserve verified proper names and source URLs. Use English synthetic demo content. |

The caption size above refines the older plan's smaller label suggestion for
narration captions. Check a sample on a phone before full production; reposition
the capture when captions would cover an important action.

Use only a few motion set pieces. Retain long stable intervals for explanation.
Do not stretch a 2–4 second card animation to fill an entire 30-second scene.
Run the action once, hold its result, then continue with real footage.

Record these intentional adaptations in the future `design-spec.md`: the campus
proposal uses the app's sans-serif/monochrome identity instead of paper/serif
styling; speech takes priority over energetic template music; the outro uses a
clear brand lockup rather than the library's maximal group-photo finale.

## Scene implementation map

Frame intervals are half-open: `[from, end)`. All transitions and holds fit
inside these intervals. Use the narration in the existing plan; do not add a
second full script that can drift from it.

| Scene | Time | Frames | English picture/text and implementation |
| --- | --- | --- | --- |
| S01 | 0:00–0:20 | 0–600 | Member A, real face/voice. Lower third: real name and `Food / Python Planner`. Stable framing. |
| S02 | 0:20–0:40 | 600–1200 | Sequential problem statements: `What to eat?` / `What fits your budget?` / `Who to share it with?` Simple editorial text, optionally permitted food stills. |
| S03 | 0:40–0:50 | 1200–1500 | Existing BITE wordmark and one real app view. `Find your meal. Meet your match.` Slow reveal and a readable hold; no new logo design required. |
| S04 | 0:50–1:20 | 1500–2400 | Real Discover interaction: browse → open filters → enter price/diet → submit → view actual results. `Find your next meal.` Optional `type-and-filter` treatment, subject to the evidence rules below. |
| S05 | 1:20–1:55 | 2400–3450 | Real budget input → Python result → save daily plan. `Make your budget go further.` Optional single `row-embed` presentation of an already captured result, followed by stable footage. |
| S06 | 1:55–2:15 | 3450–4050 | Member B, real face/voice. Real name and `Accounts / Social / Privacy`. |
| S07 | 2:15–2:35 | 4050–4650 | Real profile and synthetic English food post with explicit audience. `Share a good bite.` Keep the audience state visible. |
| S08 | 2:35–3:10 | 4650–5700 | Two separate demo accounts: opt-in → reciprocal Likes → match/chat → accepted future meal date. `A match. A conversation. A meal.` Use chronological footage; preserve consent and acceptance states. |
| S09 | 3:10–3:30 | 5700–6300 | Member C, real face/voice. Real name and `Together / Python Matching`. |
| S10 | 3:30–3:50 | 6300–6900 | First 10 seconds: `Core MVP` versus `Optional after core acceptance`. Next 10: `Expo → Python FastAPI → SQLite + protected local photos`. Optional `title-demote-to-label` for `Core MVP` once; architecture is an editorial diagram. |
| S11 | 3:50–4:50 | 6900–8700 | Stable A/B/C timeline with five readable periods. Keep the existing plan's 8 / 22 / 12 / 10 / 8-second allocation; avoid racing a horizontal camera past individual deliverables. |
| S12 | 4:50–5:00 | 8700–9000 | BITE brand, three real names and `Better meal planning. A new conversation. One shared table.` Optional `logo-shrink-wordmark-lockup`, reskinned and followed by a hold. |

S10 must visibly separate scope: show the five core tabs and their main outcomes.
The optional side can say `Optional: passport / recap — subject to team review`;
these remain discussion candidates, not approved delivery promises. Do not
promote Bibi/pet, achievements, AI Food Lens or other extras into the core cut.

S11 must retain dated individual work: 31 Oct proposal evidence; 1–17 Nov A/B/C
implementation and tests; 18–24 Nov stabilization and pitch; 13 Dec target freeze
and 27 Dec final; mentor #2/#3 planned-versus-actual evidence. Use real names when
supplied. Unknown mentor dates stay unnamed dates, not invented appointments.

## Use recipe cards through their actual implementations

The paths below are relative to the installed skill root:
`/home/karl-kulus/.agents/skills/video-shotcraft`.
Resolve that root again on another machine. All four names/style keys were checked
against `gallery/api/library.json`, and their recipe and TSX sources were read.
Reference clips were located in the index; their motion has not been watched or
render-tested during this guidance task.

| Candidate | Exact style key and demo | Adaptation and limitation |
| --- | --- | --- |
| S04: `type-and-filter` | Key `type-and-filter`; `demos/interaction/type-and-filter/TypeAndFilter.tsx`; Gallery `media/type-and-filter.mp4` | The demo is 73 frames. It animates screenshot fragments and does not call the app's search API. Prefer a real recorded search with framing/callouts. If retained as a stylized insert, label it `Illustrative motion`, use real captured states and preserve actual filter submission. |
| S05: `row-embed` | Key `row-embed`; `demos/ui-entrance/row-embed/RowEmbed.tsx`; Gallery `media/row-embed.mp4` | The demo is 68 frames. Capture the actual result rows, cutouts, backplate and coordinates. Present them as an editorial reveal, not as measured app loading behavior. Preserve the landing/easing/slot alignment, then add a still hold. |
| S10: `title-demote-to-label` | Key `title-demote-to-label`; `demos/typography/title-demote-to-label/TitleDemoteToLabel.tsx`; Gallery `media/title-demote-to-label.mp4` | The 246-frame demo contains two treatments. Adapt the first 112-frame section only; this is an extraction, not a separately indexed Gallery variant. Use `Core MVP`; preserve the title hold and continuous 26-frame demotion. Replace the demo's content panels with proposal scope graphics. |
| S12: `logo-shrink-wordmark-lockup` | Key `logo-shrink-wordmark-lockup`; `demos/outro/logo-shrink-wordmark-lockup/LogoShrinkWordmarkLockup.tsx`; Gallery `media/logo-shrink-wordmark-lockup.mp4` | Preserve the 132-frame action, then hold the final state for the remaining 168 frames. Replace all Shotcraft branding, remeasure the BITE wordmark, and use BITE accents instead of the demo's neon palette. Revalidate the layout after reskinning. |

For every retained card: validate the index → read the full recipe → read its
exact TSX and imported fixtures → copy the needed files into the video project
→ replace brand/content/coordinates → compare against the Gallery reference
clip → inspect rendered frames. Copy dependencies such as `_fixtures/Polish`,
`Look`, `Motion` and `PageCam2D` only when actually imported. Replace the demos'
research-dashboard textures and `live-layout.json` completely.

The capture script's output shape differs from the demo-specific layout shape.
Write an explicit adapter for the fields the retained scene consumes; replacing
one JSON file without checking its structure is insufficient. Original demos
also assume a 1920px page width in several places; adapt that math when using
mobile captures.

Do not recommend `integration-hub-map` for this architecture diagram: its
flip/neon ecosystem metaphor can imply external integrations. Do not use
`timeline-travel` for the assessed individual timeline: its fast travel motion
undermines reading. Both recipes were reviewed as unsuitable here. A simple
diagram and stable timeline are intentional custom editorial graphics.

## Production steps

### 1. Freeze the brief and prepare an isolated workspace

Record the selected mode, storyboard, visual tokens, required rubric evidence,
real-versus-planned scene status, audio direction and asset rules in
`design-spec.md`. The existing app workspace has extensive mixed uncommitted
work: preserve it; do not switch branches, stash, reset, migrate saved data or
install video dependencies into `apps/client`.

Use a separate persistent video directory chosen by the editor, for example a
`NTHU-BITE-proposal` folder under their local video-project directory. The
following is a proposed structure, not files created by this task:

```text
NTHU-BITE-proposal/
  design-spec.md
  asset-manifest.csv
  package.json / package-lock.json / remotion.config.ts
  src/
    index.ts
    Root.tsx
    Main.tsx
    timeline.ts
    captions.ts
    workbench.ts
    scenes/
    lib/
  public/
    clips/          # approved face clips and actual app recordings
    textures/       # screenshots, cutouts, backplates
    audio/          # narration, selected BGM/SFX
  props-bgm.json
  props-nobgm.json
  out/qa/
```

Record asset source, permission, scene, capture platform, recording candidate
and working-tree snapshot reference. Names such as `S04_discover.mp4` refer to
future deliverables, not existing files. Keep credentials, browser auth state,
DBs and unreviewed private media outside source control.

The skill's capture script uses Puppeteer. An adapted Playwright capture can
produce the same required screenshots/cutouts/layout; inspect available tooling
before adding another browser framework. The business app already declares
Playwright, but that does not prove a usable browser is installed.

At research time, `node` and `npm` executables were found. Standalone `ffmpeg`
and `ffprobe` were not found on PATH. Check their availability before production;
this does not establish whether Remotion's own binary helpers are available.
Browser installation, rendering readiness and performance remain untested.

### 2. Rehearse and collect the real materials

Begin with source-flow rehearsal, member-supplied recordings and only the small
safe screenshot sample needed for styleframes. The capture requirements below
describe the eventual deliverables. Defer full-page/cutout/layout collection for
the final scenes until the visual direction and storyboard are finalized in
step 3; then collect them at the start of step 4.

A supplies S01 plus Discover/Planner; B supplies S06 plus Profile/Social;
C supplies S09 plus the two-account Together journey. Each records their own
20-second English paragraph from the existing plan and checks its factual claims.
Use the same landscape framing, light and microphone distance; record three
takes with two seconds of stillness around the usable section. Do not loop faces.

Use an isolated demo app/database and synthetic English accounts/posts with
permitted images. Earlier permission for local demo portraits does not establish
permission to publish those portraits in a proposal video. Prefer assets whose
video use is explicitly permitted. No external face/voice upload is needed.

Follow [the app run guide](../RUNNING.md) and the selected candidate's actual
configuration; do not blindly run a launcher that can migrate saved data.
Capture from the working build at its native resolution. Mobile-web recordings
are acceptable if identified accurately; they do not verify native device support.
Keep a local snapshot reference for uncommitted source as well as the commit ID.

For static motion surfaces, collect full-page 2× screenshots, element cutouts,
empty backplates where needed, and `{x,y,w,h}` coordinates in page CSS pixels.
Wait for fonts, images and API results before capture. The supplied
`assets/scripts/capture-template.mjs` needs real routes, authentication and
selectors; its CRM examples will not work unchanged with Expo.

Prefer a mobile-shaped viewport around 390×844 CSS pixels at 2× when showing
phone UI. This intentionally adapts the library's 1920×1080 web-capture default.
The final video canvas remains 1920×1080. Preserve aspect ratio and record the
source page width/height in layout metadata. For close text crops, obtain higher
resolution source rather than enlarging a blurry texture.

Capture interactions as recordings as well as before/after stills. Verify the
visible states: Discover has an explicit `Search meals` submission, Planner
returns actual server results, and Together needs both Likes. Do not animate
the screenshot demo into suggesting live search, fabricated prices, instant
responses, automatic matches or GPS-proven attendance.

If an operation fails rehearsal, use a visible `Planned flow` or `Prototype`
label for that part and adjust the narration's completion claim. Do not fix
unrelated product behavior under a video-production task.

### 3. Make styleframes and a ten-second test

Create 2–3 inexpensive HTML/CSS styleframes: brand reveal, app demonstration
and the A/B/C timeline. Confirm caption size, accent restraint and phone
readability. In autonomous mode the agent records its judgment and continues;
co-creation uses the skill's stated confirmation stages.

Then create a separate Remotion project and lock its package versions. The
installed template pins Remotion/CLI 4.0.484 and React 19.2.7; these are local
reference versions, not a claim that they are current releases. All Remotion
packages in the new project must be compatible. Do not transplant video package
versions into the Expo app.

The official initializer is `npx create-video@latest`; select an appropriate
minimal project in the separate directory. See the
[official initializer documentation](https://www.remotion.dev/docs/cli/create-video).
Review its generated dependencies before installation. Use the installed skill's
demos as source material rather than importing the global skill directory at
runtime. Start without Three.js or motion-blur dependencies unless a retained
scene actually requires them.

Register `NthuBiteProposal` at 1920×1080, 30 fps and 9,000 frames. Build S03 first
as a ten-second test. Measure image/text quality, playback and render cost before
building the other scenes. A short render does not predict full-film cost exactly.
Finalize the design spec and detailed storyboard before collecting all remaining
scene textures, cutouts and coordinates.

### 4. Assemble a speech-led timeline

Collect final assets against that completed spec/storyboard using step 2's
capture requirements, including recapturing any preliminary sample whose state
or framing changed. Final assets must match the chosen scene states.

Keep `SHOTS` in `src/timeline.ts` as the single source of scene boundaries.
Derive captions, transitions, SFX cues and `workbench.ts` entries from those
boundaries. Use local scene frames and fixed seeds; avoid `Date.now()`, unseeded
`Math.random()` or fetching mutable API data while rendering.

Embed actual app clips with the version-compatible video component. The skill's
`assets/lib/ClipCard.tsx` uses `OffthreadVideo`, but defaults to a square crop
with `objectFit: cover` and supports looping. Do not use it unchanged for a
portrait app screen: preserve the full aspect ratio and use containment or a
deliberate crop. Never loop a consent/match/save journey as though it happened
again. Refer to [OffthreadVideo documentation](https://www.remotion.dev/docs/offthreadvideo)
when adapting the installed implementation.

Face clips keep their own voice audio. App captures are normally muted under
narration. Keep any card's short normalized animation on its intended local
timebase, then freeze its final frame for a longer hold; do not normalize a
132-frame outro against the entire five-minute composition.

Time each English paragraph using the actual recording. Preserve a natural
pace; shorten a line if it overruns. Split captions by spoken phrase, keep them
inside the scene and avoid covering controls. No Vietnamese or Chinese captions
belong in the final video. Replace every `[Name]` and A/B/C placeholder in the
public-facing cut with the supplied real names.

### 5. Add sound after picture and speech timing settle

Default to a quiet instrumental bed, reduced under every spoken passage, with
sparse transition and closing sounds. This deliberately adapts Shotcraft's
energetic tech-house default to the existing calm, narrated proposal brief.
Do not copy the template's `volume: 0.34` blindly: audition speech and music
together and inspect the exported mix. Remotion supports frame-varying volume;
see [the official volume guide](https://www.remotion.dev/docs/audio/volume).

If the team selects strong beat-driven music, read
`references/music-beat-sync.md` before locking cuts: analyze the actual track,
map cuts to its beat/transient structure and verify exported timing within
three frames. Do not accelerate narration or the assessed timeline to hit beats.
Avoid repetitive camera bumps and flashing transitions.

Read `references/sound-design.md` and the exact entries in
`assets/audio/ATTRIBUTION.md` for retained files. Some legacy audio entries lack
recoverable source URLs, so the folder is not a blanket permission record for
every track. Use individually documented, permitted files or omit music/SFX.
Keep the narration fully usable without music.

Use a `bgm` boolean input prop for music only. Narration, face audio and SFX
must remain in both exports. `props-bgm.json` contains `{"bgm":true}` and
`props-nobgm.json` contains `{"bgm":false}`. Use one timeline for both.

### 6. Render and review

These commands are production examples, **not commands run in this task**.
They assume the separate project, registered composition, input-prop files and
media already exist. Run from that video's project directory. The CLI accepts
composition/output arguments and JSON prop files; see the official
[render](https://www.remotion.dev/docs/cli/render) and
[still](https://www.remotion.dev/docs/cli/still) references.

```bash
npx remotion studio src/index.ts
npx remotion render src/index.ts NthuBiteProposal out/sample-reveal.mp4 --frames=1200-1499 --codec=h264
npx remotion still src/index.ts NthuBiteProposal out/qa/S03-hold.png --frame=1450
npx remotion render src/index.ts NthuBiteProposal out/NTHU-BITE-proposal.mp4 --codec=h264 --audio-codec=aac --props=props-bgm.json
npx remotion render src/index.ts NthuBiteProposal out/NTHU-BITE-proposal-nobgm.mp4 --codec=h264 --audio-codec=aac --props=props-nobgm.json
```

Inspect at least entry, action peak and settled-result frames for each scene,
plus every transition seam. After a revision, inspect affected stills and
rerender the complete cut. Inspect English spelling, sharpness, captions,
timeline readability, missing media, audio sync and privacy in the actual MP4.

Where standalone FFmpeg tools are available, examples for container/stream
metadata, a closing frame and audio clipping checks are:

```bash
ffprobe -v error -show_entries format=duration:stream=codec_name,width,height,avg_frame_rate -of json out/NTHU-BITE-proposal.mp4
ffmpeg -i out/NTHU-BITE-proposal.mp4 -ss 00:04:59 -frames:v 1 out/qa/final-second.png
ffmpeg -i out/NTHU-BITE-proposal.mp4 -vn -af volumedetect -f null -
```

Check both visual-frame duration and container/audio duration against the course
limit; AAC/container metadata can differ from the nominal composition length.
If the portal imposes a strict maximum, allow headroom within an existing hold,
update the single timeline and rerender both versions. A 9,000-frame plan alone
does not prove the uploaded file meets its limit. Listen to the full export;
peak measurements cannot establish clear speech.

Before final video delivery, the skill requires a clean-context independent
review agent. Supply both exports, keyframes, mode/design spec, rubric mapping,
storyboard, exact card/style/demo references, Gallery samples, asset provenance,
`references/final-review.md` and `references/aesthetic-rules.md`. Require frame
evidence for defects and explicit unverifiable items. Fix and rerender before
the team watch-through. This requirement applies to future film delivery;
no review agent or film review was needed for this documentation task.

## Editing workbench and hand-in

Implement `src/workbench.ts` during scene construction, using the same exported
timeline/caption/SFX data as the main composition. Expose editable English text,
color, size and position through props/schema; preserve critical easing and timing
constants. Consult `references/workbench.md` sections 2–3 for the manifest shape.

After rendering, from the skill root, use the actual project path:

```bash
node workbench/scripts/open.mjs /absolute/path/to/NTHU-BITE-proposal
```

The workbench is intended to open at `http://localhost:5198`. It may install its
own dependencies on first use. Read its setup instructions, link the separate
project and run `npm run parity` from `workbench/` to compare the imported tracks
with the original composition. Report differences; do not claim lossless editing
without running parity. Exported workbench revisions need the same QA again.

Hand in the MP4, matching no-BGM MP4 when music is used, English SRT captions,
final English script, editable source/lockfile, approved source media and a
review report. Keep a local backup. Optional Jianying export has its own guide
and is not needed to finish this proposal. No social posting, showcase submission
or course upload is part of this task.

## Team preparation and production order

| When | Deliverable | Responsible |
| --- | --- | --- |
| 29 Oct, first block | Confirm actual names, editor/narrator/submitter, individual commitments and portal requirements; record missing items | All three; the editor is one of A/B/C |
| 29 Oct, next block | Isolated setup, styleframes and ten-second reveal test | Editor, with another member checking readability |
| 29–30 Oct | Three face takes and real feature recordings; permitted synthetic demo assets | Each member supplies their own feature and checks claims |
| 30 Oct | Complete speech-led rough cut; readable scope/timeline; captions and sound | Editor; other members prepare assets/captions and resolve factual gaps |
| 30 Oct, before final export | Independent review, corrections and both exports where music is used | Agent/editor; all members watch the corrected film |
| 31 Oct, before official cutoff | Verify file/playback/upload requirements, submit, play the uploaded copy and retain backup | Named human submitter; submission is a separate action |

Record a fully readable cut before adding optional set pieces. If schedule or
rendering cost becomes a problem, remove ornamental motion, retain the real
demos, all four rubric areas, English speech/captions and the three face clips.
Do not treat this schedule as a benchmarked render-time estimate.

Unresolved inputs: real names and approved face clips, chosen narrator/editor,
official mentor dates, upload constraints, usable permitted footage/music and
the candidate's demonstrated behavior. These are production inputs, not reasons
to rewrite the agreed product scope or fabricate evidence.

## Copyable prompt for starting production later

```text
Use the installed video-shotcraft skill in autonomous free-creation mode to
produce the NTHU BITE proposal as a calm product-launch video. Read
docs/proposal/PROPOSAL-VIDEO-PLAN.md and docs/proposal/PROPOSAL-VIDEO-SHOTCRAFT.md first.

Preserve the existing 12-scene, 300-second structure and the three real
20-second member appearances. All narration, face scripts, titles, captions,
lower thirds, timeline and credits must be English. Use the supplied real names
and recordings; do not invent identities or clone anyone's voice.

Work in a separate video project. Preserve the dirty app workspace, saved data,
auth/privacy policy, navigation, design tokens and application dependencies.
Use real app recordings and screenshots from an isolated synthetic demo.
Identify unverified flows as Planned flow or Prototype and align the script.

Show the student problem, realistic Core MVP versus optional extras, each
member's full-stack responsibility, and readable dated individual timelines.
Use BITE's actual monochrome/pink-purple identity. Keep demos stable and avoid
unreadable three-dimensional camera moves. Recipe-card choices are candidates:
use only those that preserve truthful behavior and improve understanding.
Resolve each retained Gallery name/style to its exact recipe and TSX demo.

Create a design spec, styleframes and a ten-second test, record your decisions,
then continue production without repeated creative approvals. Request only
essential missing inputs that cannot safely be inferred, while progressing
independent work. Do not claim absent media, permissions or runtime evidence.

Deliver H.264/AAC 1080p video within the verified course duration limit,
English SRT/script, editable source and workbench manifest, plus both BGM and
no-BGM exports when music is used. Inspect rendered frames and the full film,
run an independent clean-context final review with frame evidence, fix defects,
and verify workbench parity. Do not publish or submit the video automatically.
```

## Research basis and limits

Read the installed skill's `SKILL.md`, free-creation pipeline, co-creation guide,
Ink Press template guide, workbench guide, final-review/aesthetic rules, audio
guidance/attribution, capture script, ClipCard and the selected recipe/demo sources.
Reviewed repository rules, actual UI/token/ranking source, proposal documents,
prior handoffs, roadmap and the current Together contract. Official Remotion
documentation linked above was checked on 29 October 2026.

Source inspection establishes how to prepare production; it does not establish
that app flows, demo recordings, package installations, renders, audio, physical
devices or uploads currently pass. No video or other media was generated here.

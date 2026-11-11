# Proposal presentation — latest interactive revision

For the new **English-only speaking scripts**, use
[the per-person Word/PDF files](speaking/README.md) and
[Google Meet setup instructions](speaking/GOOGLE-MEET-GUIDE.md).
They follow the current 35-slide deck, including its actual 12:15 / 1:20 opening
clock. The standalone wording is revised; the older embedded bilingual notes
and rehearsal files described below remain unchanged.

Current project: `artifacts/proposal-showcase-interactive/`. Read README.md,
CONTINUE.md, SPEC.md, TIMELINE-AND-MENTOR-GUIDE.md and qa.json there. Preserve this
ignored folder or its portable ZIP during machine transfer.

The direct user-approved revision uses HyperFrames, GSAP and ppt-master: ten
showcase pages, two per tab, within 25–30 seconds. Music is the first 28 seconds
of the uploaded remix, original speed, with 0.4-second fade-in and 0.7-second
fade-out. This supersedes the historical five-state/17.146-second version below.

Open NTHU-BITE-Proposal-Interactive.pptx in desktop PowerPoint with timings
enabled. Click once after slide 3: slides 4–13 run automatically, then slide 14
stops music and waits for speech. Actual desktop playback took about 28.3 seconds
and held on 14. Slide 34 advances to the native-letter logo on 35. Other spoken
pages wait for clicks. Static PDF has 34 pages, excluding the logo setup.

HyperFrames/GSAP preview: http://localhost:3032/#project/hyperframes. Restart
instructions are in the artifact README. It is a separate editable camera/cursor
version; native PowerPoint does not execute GSAP. Both replay actual captured
app interactions using disposable migrated SQLite and real FastAPI TestClient.
Playback is not a live network app; accounts/data and food-photo avatars are demo.

Timeline pages are now 29–33, retaining the clarified stages described below.
All 35 Presenter Notes and combined/individual rehearsal files match: 554 English
words, five-minute planned budget including music. English is spoken; Vietnamese
supports rehearsal. Install the supplied fonts and keep notes off the shared view.

HyperFrames checks, ppt-master delivery/readback, PowerPoint timed playback and
script/notes/audio consistency passed. Font portability remains an advisory.
Sound was measured, not heard. Actual remote audio, alternate-machine playback
and full live rehearsal remain human checks. Evidence and limits:
`docs/handoffs/SHARED-PROPOSAL-INTERACTIVE-SHOWCASE.md` and artifact qa.json.

Original deck/music/full film and unrelated app changes are preserved. No app/API/
schema change, full-film render, public upload, push or merge. The historical
30-slide deck below is a separate fallback; use the new scripts for the new deck.

## Historical 30-slide revision (superseded)

Project: `artifacts/proposal-presentation/`. Start with README.md, CONTINUE.md,
TIMELINE-AND-MENTOR-GUIDE.md and reports/qa.json.

Latest direct assignment: embed the user-uploaded 3 Strikes remix into an
automatic 15–20-second showcase, choose a clear beat section, and rewrite the
timeline clearly. The main deck now embeds a 17.146-second, approximately
140-BPM excerpt from source 91.394–108.540 seconds. It is the supplied remix,
not a claim about the original Terror Jr master. Source upload is unchanged.

Open NTHU-BITE-Proposal-Morph.pptx in desktop PowerPoint with timings enabled.
Click once after slide 3: slides 4–8 run with music automatically, then slide 9
stops music and waits for the presenter. Manual deck and static PDF are silent.
Test system audio with the actual remote Google Meet listener before presenting.

Timeline slides now explain three stages: working core flows by 14 Nov;
integration by 17 Nov, stabilization from 18 Nov, MVP pitch on 24 Nov and actual
feedback afterward; selected improvements by 12 Dec, proposed freeze on 13 Dec,
testing/rehearsal and final on 27 Dec. Each person has concrete row deliverables.
Mentor review windows are proposed; official meeting dates remain unconfirmed.

Roles preserve the user-edited proposal: Zhang covers Discover/Planner; Lee
covers Social and coordinates data collection; Ruan covers Profile/Together.
All three collect data. This does not change repository ownership policy.
Ruan Jin Ying is Leader, also 阮進英. Preserve all supplied portraits/contacts.

The current bilingual script, per-person Word files and Presenter Notes must
match content.py. English is delivered; Vietnamese is rehearsal support. The
five-minute budget requires live rehearsal. Native objects and Morph remain
editable; media and fonts are local. Back up later PowerPoint edits before
running sync_presentation.py; do not use the older initial deck generator.

Actual playback/static/file checks and remaining limits are recorded in the
project reports and docs/handoffs/SHARED-PROPOSAL-SHOWCASE-TIMELINE.md. The ignored
artifact folder/ZIP must be preserved when moving machines. No app/API/schema,
film edit/full-film MP4, public upload, push or merge is included.

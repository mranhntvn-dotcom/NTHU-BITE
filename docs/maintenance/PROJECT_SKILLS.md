# Project skill inventory

Audit:2026-11-08: 42 project skills under `.agents/skills`, matching `skills-lock.json`.
Since the 2026-11-11 cleanup, 14 remain installed (UI/UX and motion); see "Archived" below. Installed files are not evidence that every skill was
invoked or that they determine an account usage charge.

## UI/UX and motion

`animate`, `animate-expo`, `animation-vocabulary`, `apple-design`, `ask-sonner`, `break-ui`, `emil-design-eng`, `find-animation-opportunities`, `frontend-design`, `improve-animations`, `mobile-native`, `pick-ui-library`, `prototype`, `review-animations`.

## Archived 2026-11-11

The video/presentation and ElevenLabs voice skills below were used only for the
finished proposal video. ElevenLabs is a paid service outside the local MVP. They
were moved out of `.agents/skills/` to `.local/archive/agent-skills-media/` so agents
do not load their descriptions every session. Restore one with
`mv .local/archive/agent-skills-media/<name> .agents/skills/`. `skills-lock.json`
still lists them for reinstallation.

### Video and presentation

`animated-infographic`, `caption-animation`, `chart-animation`, `countdown-video`, `figma`, `hyperframes`, `hyperframes-cli`, `hyperframes-registry`, `lower-thirds`, `media-use`, `presentation-video`, `remotion-to-hyperframes`, `short-form-video`, `slideshow`.

### Voice/audio and ElevenLabs

`agents`, `dubbing`, `music`, `onboarding`, `realtime`, `setup-api-key`, `sound-effects`, `speech-engine`, `speech-to-text`, `text-to-speech`, `update-skills-from-changelog`, `voice-changer`, `voice-isolator`.

### Swift

`write-swift` (the client is Expo-only; archived with the media skills).

## Actual current-task references and cost steering

Club refinement referenced frontend-design and animate, plus globally installed
gsap-core, gsap-react, gsap-timeline and gsap-performance. Those four GSAP skills
are outside the project's42-skill catalog. Earlier turns also used broader planning,
UI/testing and multi-agent workflows; that is separate from project installation.

After the user requested reduced usage, no additional agents or long skill reads
were started. The two assigned workers finished their bounded slices; remaining
work used focused source reads/checks and a combined verification. No skill files
or ownership rules were deleted to disguise invocation behavior. No precise billing
or account usage measurement is available from this inventory.

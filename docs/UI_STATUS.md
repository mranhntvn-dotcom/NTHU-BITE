# UI implementation status and pending design choices

Five navigation labels and core account/food/planner flows are directly assigned.
Exact palette, icon set and shared UI library remain OPEN in root DECISIONS.md.
The proposed palette has not been approved; it is not adopted as project policy.

To continue safe integration work, functional screens use React Native primitives,
platform default control colors, and simple spacing/typography. There is no new
icon library, bespoke palette, cloud imagery, fabricated food photography or
claim that the premium design is complete. These screens are an integration
foundation. Strict TypeScript, ESLint and Expo web export passed in AUTH-FIX-01.
Manual browser/device UI and live API authentication remain unverified.

Account forms now show backend connection status, allow submission to display
specific validation errors, and map safe server field errors to helpful text.
Passwords remain only in component memory and are cleared after successful
authentication or switching between registration and login.

After owner approval, replace platform default visuals with approved accessible
tokens in a bounded UI checkpoint, validate contrast/touch targets, and manually
test mobile widths, keyboards, screen reader labels and the five tabs.

Social/Together tabs must explicitly state availability rather than pretend
posts/check-ins/memories/streaks exist. Their product policies remain unresolved.

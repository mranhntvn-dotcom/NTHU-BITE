# BITE Design System — Initial Standards

## Agreed visual identity

**Premium Foundation + Friendly Personality.** Clean, spacious, native-feeling surfaces; strong typography; appetizing food photography; warm social details without clutter.

- Base: **white**, with near-black/charcoal text and icons.
- Supporting accents: **pastel green, pastel red/coral, pastel purple**. No single final hex palette has been approved; establish accessible token values in a UI-specific PR.
- Typography: **native-like readable sans** for body and controls; slightly more editorial hierarchy/titles, not a jumble of font families.
- Navigation: **Discover / Planner / Social / Together / Profile**.
- Motion: **Adaptive Motion System** — quick/subtle for routine actions, richer for Together success, memories or achievements. Honor reduced-motion settings.

## Suggested tokens (placeholders, not locked color values)

```ts
// Naming shape only; values approved during UI foundation task.
colors.background
colors.surface
colors.textPrimary
colors.textSecondary
colors.accentCoral
colors.accentGreen
colors.accentPurple
colors.border
colors.error
spacing.xs / sm / md / lg / xl
radius.sm / md / lg / pill
motion.fast / normal / celebratory
```

Suggested 4pt spacing scale (4, 8, 12, 16, 24, 32), comfortable touch targets, predictable typography hierarchy, shared tab bar, consistent empty/loading/error UI. Meet color contrast and touch accessibility needs on mobile and web. Avoid expensive animation for simple UI.

## Shared components worth creating early

`BiteButton`, `BiteCard`, `BiteInput`, `BiteAvatar`, `BiteModal`, `BiteEmptyState`, `BiteLoadingState`, `BitePhoto`, and tab/navigation patterns. These names are suggestions, not existing components.

## Creative freedom by owner

Feature owners may customize layout, card arrangements, illustrations, micro-interactions and special moments within their module. They **must** reuse design tokens and global navigation/components unless a reviewed proposal justifies changing shared design. Do not copy Instagram/Apple screens verbatim; use them only as quality references.

## UI acceptance checklist

- Looks coherent with five-tab navigation and common typography/tokens.
- Works at typical narrow mobile widths; web does not overflow badly.
- Keyboard, long labels, empty lists, network errors and slow-loading states handled.
- Touchable controls distinguish active/disabled states and have accessible labels.
- Animations don't block tasks or ignore Reduce Motion.
- Food imagery remains the focus without exposing private Memories.

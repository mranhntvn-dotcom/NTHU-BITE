# BRIEF-PROFILE-POSTS-01 — Readable post tiles on the Profile

**Goal.** On Profile → Posts, a text-only post is a tiny square with 3–4 words per line ("Where is / the best / beef / noodle …") on phones and a big empty square on tablets. Nothing says what kind of post it is, when it was posted, or how people reacted. Make each tile a small, readable receipt card. Photo posts keep the photo.

**Acceptance**
- Each tile shows, top to bottom: a purpose tag (`QUESTION`, `POLL`, `MEAL BLOG`) in mono caps, the caption (or poll question) in bold, and a footer row: short date ("Nov 19"), heart + likes count, comment icon + comments count.
- Text tiles are tinted by purpose: question `palette.amber`, poll `palette.mint`, blog/legacy `colors.surface`; text on amber/mint uses `palette.onAccent` (readable in Day and Night themes).
- Photo tiles: unchanged photo, plus the same footer row overlaid at the bottom on a dark translucent strip (white text).
- The owner sees a small lock icon on posts with `visibility === 'private'`.
- Grid: 2 columns below 600 px width, 3 columns from 600 px; gap 10; tiles keep `aspectRatio: 1`. Caption `numberOfLines`: 5 on 2-column, 4 on 3-column. At 390 px the example caption fits as full words with no mid-word cut.
- A heading row **"Posts · N"** sits above the grid so it is not read as part of the Food passport.
- Tapping a tile still opens `/post` with the same params; the accessibility label stays "Open your post: <caption>" plus ", question" / ", poll" / ", meal blog".
- Empty state text unchanged.

**Allowed files**
- `apps/client/src/profile/ProfilePostTile.tsx` (new)
- `apps/client/app/(tabs)/profile.tsx` — only the posts grid block (the `shown === 'posts'` section, currently `profile.tsx:142-150`)

**Reuse**
- `Post` type: `apps/client/src/api/types.ts:106` (`purpose`, `caption`, `created_at` seconds, `likes_count`, `comments_count`, `visibility`, `image_path`, `poll`).
- `BitePhoto` (`src/components/BitePhoto.tsx:8`) for photo tiles, as the grid uses it now.
- `BiteIcon` (`src/components/BiteIcon.tsx`, Ionicons names): `heart-outline`, `chatbubble-outline`, `lock-closed`.
- Tokens: `palette`, `colors`, `typography`, `brutal` from `src/components/tokens.ts`; `layout` from `src/components/ui.tsx`.
- Date: `new Date(s * 1000).toLocaleDateString('en-US', { timeZone: 'Asia/Taipei', month: 'short', day: 'numeric' })` (same pattern as `src/table/format.ts:5`).
- Width: `useWindowDimensions` like the rest of the screen.

**Contract**
`export function ProfilePostTile({ post, columns, isOwner, onOpen }: { post: Post; columns: 2 | 3; isOwner: boolean; onOpen: () => void })`

**Steps**
1. Create `ProfilePostTile.tsx` with the layout above; style text tiles with `brutal.slab(3, tint)` and `borderRadius: 14`, padding 12.
2. In `profile.tsx`, replace the inline tile markup with the component; add the "Posts · N" heading; compute columns from width (`< 600` → 2).
3. Keep the `preview` filter (`!preview || p.visibility !== 'private'`) and the existing `router.push` call.

**Checks**
- `cd apps/client && npm run typecheck && npm run lint && npm test`

**Stop if** the post list type differs from `Post`, or the posts block is not where the brief says.

**Handoff** `docs/handoffs/PROFILE-POSTS.md`.

**Depends on** none.

# FRIENDS-SOCIAL — relationship and audience contract

Direct leader assignment, 2026-10-11. Their explicit answers approve personal
code/QR + accepted two-way Friend, unfriend/block, Private/Friends/Community,
Community readers = all signed-in BITE accounts, and independent one-way Follow.
Eat Together and Shared Memories require Friend. Shared APIs/schema and Together
access changes are necessary to this assignment; classify audience/album access
as High privacy impact. Review before integration; no deployment/merge.

## User journeys and access

- Profile → Friends and follows: display personal code and real QR; enter another
  person's code; view received/sent requests; recipient accepts or declines;
  requester cancels; either accepted friend can unfriend.
- QR encodes only the 80-bit random friend code. Scan using a phone QR reader,
  copy the result and paste into BITE. In-app camera scan/deep linking are not
  implemented. Codes can be rotated without changing existing connections.
- Social: My posts / Following / Friends / Community. Following contains only
  Community posts from followed authors. Friends contains accepted friends'
  Friends/Community posts. Existing newest-first ordering and bounded pagination
  apply. There is no account directory or email search added by this feature.
- New posts default to Private. Owner chooses audience before posting and can
  explicitly change it later. Photos enforce the same policy as feed rows.
- Post options allow Follow/Unfollow and Block of another visible author.
- Follow requires no recipient approval. Reciprocal follows do not create Friend;
  accepting Friend does not create either follow automatically.
- Together's invite sheet picks an accepted friend. Server requires current
  accepted friendship for invite, accept and confirm, including completed retry.
  Existing email invitation contract is retained but also requires friendship.
- Shared album list/add/image require BOTH session participation and current
  accepted friendship. Only completed sessions accept contributions. Unfriend
  or either-direction block makes old albums inaccessible until reconnection;
  rows/files are retained. Other friends/followers/Community never inherit access.
- Old meal/streak history remains private to its original participants. Pending
  sessions may still be cancelled without current friendship; they are not
  silently deleted or completed. Credit/recovery/GPS rules are unchanged.
- Blocking removes the friendship/request and both follow edges atomically,
  prevents friendship/follow requests and meal actions, and hides both users'
  posts from each other. Either user's block suffices. Unblocking removes only
  the caller's block; it never restores relationships.

| Resource | Owner | Accepted friend | Follower | Other signed-in | Anonymous |
| --- | --- | --- | --- | --- | --- |
| Private post/photo | Yes | No | No | No | No |
| Friends post/photo | Yes | Yes | No | No | No |
| Community post/photo | Yes | Yes | Yes | Yes | No |
| Shared album/photo | Participant AND Friend | Only if also participant | No | No | No |

Either-direction block overrides other-user post reads. Community is not a
verified NTHU membership group. No emails, friend codes or other users' avatars
are returned in author/relationship summaries. Existing own-avatar access remains.

## Implementation work and acceptance

1. Social-owned code/friend/follow/block tables and additive post visibility
   migration 0005; old rows become Private without fabricating connections.
2. Auth-facing stable-ID lookup; Social-facing current-friend policy used by
   Together rather than importing another feature's internal tables.
3. Serialize mutable relationships and Together actions using SQLite
   BEGIN IMMEDIATE. Duplicate requests/follows are idempotent; crossed requests
   remain pending until explicit acceptance. Client identities are never trusted.
4. Authenticated local QR PNG generation with qrcode 8.2 and existing Pillow;
   no remote QR services, personal tokens in URLs, paid/cloud services or new
   frontend dependencies. This small library is required by the selected QR path.
5. Typed API/UI reuse existing buttons, sheets, avatar initials and bearer images;
   preserve five tabs and the no-green Instagram design. Profile grid stays own-only.
6. Test relationship lifecycle, forgery, self operations, concurrency, every
   audience/feed/direct-image combination, block/unblock, Follow vs Together,
   third-party album access, current friendship and migration preservation.
7. Run Python checks, client tests/types/lint/export and rendered multi-account
   workflows when local browser access permits. Report device/camera limitations.

## Remaining release work

Community is implemented for local review, not released to a general audience.
Report/moderation workflow, anti-spam operations, sustained server availability,
device QA and distribution remain necessary before broad public release. They
are not silently resolved by the approved audience choice. Shared memory editing,
Locket home-screen widget/push and Wrapped are separate unimplemented scopes.
Broader avatar readers and nutrition/day-plan decisions remain unanswered.

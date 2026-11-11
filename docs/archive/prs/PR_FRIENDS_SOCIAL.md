# Friend, one-way Follow and opt-in Social audiences

Social previously showed only the author's private posts, while Together accepted
any registered partner email. This adds independent one-way Follow and accepted
two-way Friend, plus Private/Friends/Community posts. Following an author shows
their Community posts without granting Friends content or Together/album access.
Community requires BITE login; NTHU membership is not verified.

Code/QR Friend supports explicit accept/decline/cancel, unfriend and block. Together
actions/Shared Memories require current Friend; albums also require original
participation. Unfriend/block revokes album access while retaining data. Block
removes friendship and both follows; unblock does not reconnect. Streak/GPS rules
remain intact. Migration0005 defaults old posts Private; launcher backs up SQLite
and verifies original rows before upgrade. qrcode8.2 generates QR locally with
existing Pillow. Same five tabs/no-green UI; Profile remains own-only.

Validation:121 Python tests, Ruff,39 Node tests, TS/lint, clean normal/test web
exports, E2E syntax and13 script tests passed; one launcher test skipped.
New rendered flow is unverified: localhost JS denied even after escalation.
Physical-device/QR scan/public release not tested.

Integration: saved DB/live port8000 still0004 because Windows denied stopping
the verified old process. Stop from its owning terminal, then run updated launcher.
Review audience/privacy impact before integration. Moderation, hosting/distribution,
shared editing, widgets/Wrapped and earlier nutrition/day retention remain separate.
No PR published or merge performed.

[Feature contract](../../features/FRIENDS-SOCIAL.md),
[handoff](../../handoffs/FRIENDS-SOCIAL.md),
[product strategy](../../PRODUCT_STRATEGY.md).

# Decision Register

**Legend:** `AGREED` = explicitly agreed in planning conversation; `RECOMMENDED DEFAULT` = technical suggestion in this package, can be changed by Impact-Based Approval; `OPEN` = not yet decided. Do not treat recommendations as user-approved requirements.

## Agreed

| Area | Decision |
|---|---|
| Product | Modular food/social super-app for NTHU; long-term vision separated from MVP |
| Client | React Native + Expo + TypeScript, targeting iOS, Android, Web |
| API | Python FastAPI; REST/OpenAPI primarily, WebSocket where real-time delivers value; REST-first MVP |
| Server | **Modular monolith** (one FastAPI backend, distinct feature modules) |
| Data | Shared database, logically owned tables per module; SQLite for MVP |
| Deployment | **Local-first, cloud-ready**, no paid services for MVP |
| Auth | **Real local authentication** for MVP; previous managed-auth decision superseded for MVP; managed auth remains a future possibility |
| Media | Local image files for MVP; cloud object storage replaceable later |
| Team | Feature Ownership; all 3 do frontend and backend |
| Git | One GitHub **monorepo**; one task branch per Issue; PR reviews before merge |
| Coordination | GitHub Issues + Projects; per-task handoff notes; task-focused AI context |
| Change control | Impact-based approval for shared code/data contracts |
| Quality | Balanced testing: Python unit/API tests, manual UI checks, basic CI, PR review |
| Design | Premium Foundation + Friendly Personality; clean white, pastel green/red/purple, charcoal-black; native-feeling type + editorial headings; shared design tokens |
| Navigation | Five tabs: **Discover, Planner, Social, Together, Profile** |
| Motion | Adaptive: restrained everyday motion, expressive special moments; owner creative freedom within system |
| Scope | Layered Core MVP → High-value Extensions → Experimental |
| Together | GPS attempt + mutual confirmation + manual fallback; verification method recorded |
| Streak | Per pair; one qualifying meal = +1; max **3 streak points per pair per Taiwan-local day**; >=**3h** between credited events; **72h** continuity threshold |
| Recovery | One-Tap Recovery; **2 uses per month per streak**; **48h** recovery window after 72h lapse; successful recovery requires valid Together check-in; group streaks future |

## Recommended implementation defaults (not yet agreed as binding)

- Python **SQLAlchemy 2.x + Alembic** and Pydantic models; one migrations history.
- Password hashing with **Argon2id** via a maintained library; short-lived access tokens, secure refresh/session design; server-side authorization on every protected operation.
- Expo Router, TanStack Query for server state, Zustand only for small client state; React Hook Form + Zod if needed.
- Expo Image Picker and Expo Image; Reanimated for custom motion where warranted.
- Generate TypeScript API types from FastAPI OpenAPI contract when feasible, with schema verification in CI.
- No WebSocket until a working REST/polling check-in flow is stable.
- Local backend with a stable LAN address for device demos, with a rehearsal and backup demo video.

## Open questions requiring product-owner approval before related feature implementation

1. **Shared Memories ownership/editing:** shared editing vs individual contributions vs creator-only. Default suggestion: shared album, individual contributions.
2. **Together GPS thresholds:** max distance, accuracy threshold, location freshness, and definition of manual fallback. Never claim GPS establishes real-world identity/colocation with certainty.
3. **Together session lifecycle:** expiry/cancellation; who can invite; duplicate overlapping sessions; check-in separation for *session creation* (independent of 3h streak credit).
4. **Recovery edge cases:** when exactly a use is spent, whether unused one-tap activation can expire without charge, month-boundary handling, how a streak counts after window ends.
5. **Streak count semantics after recovery:** whether recovered check-in increases visible count by one (suggested), and how non-creditable valid sessions affect the 72-hour continuity timer (suggestion: explicitly define as credited sessions only to prevent farming).
6. **Social scope specifics:** friends vs follows, post visibility, social feed ordering, moderation rules.
7. **Exact MVP food data:** canteens, menu update process, nutrition claim policy; calories only if trustworthy.
8. **UI details:** exact color hex codes, accessibility contrast validation, icon set and shared UI library.

Resolve an OPEN question in a GitHub Issue/PR discussion and record the signed-off outcome here. Agent-generated defaults must never silently become policy.

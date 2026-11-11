# Technology Overview

Current Club web motion uses the explicitly requested `gsap` and `@gsap/react`
with scoped cleanup and reduced-motion handling. A platform module boundary keeps
GSAP/DOM code out of native; native uses existing Reanimated. `expo-font` is a
direct pinned Expo-compatible dependency for local licensed TrueType fonts.
These additions do not introduce a paid or remote runtime service.


## Platform layers

| Layer | Selected / suggested technology | Reason |
|---|---|---|
| Cross-platform client | **Expo + React Native + TypeScript** (selected) | One shared app for iOS/Android/Web |
| Navigation | **Expo Router** (suggested) | File-based navigation supports five tabs/deep links |
| Server / API | **Python FastAPI** (selected) | Python business logic, OpenAPI, HTTP + WebSocket |
| Database MVP | **SQLite** (selected) | Free, local, simple demo |
| ORM / migrations | **SQLAlchemy 2.x + Alembic** (suggested) | Relational modeling and reproducible changes |
| Validation | **Pydantic** on backend; **Zod** optionally on client | Explicit request/response validation |
| Server state | **TanStack Query** (suggested) | API cache, retries, loading/error state |
| Local UI state | React state; **Zustand** only when needed | Avoid overengineering |
| Motion | Built-in navigator motion; **Reanimated** when needed | Adaptive animation |
| Images | **Expo Image Picker / Expo Image** (suggested) | Photo selection, presentation and caching |
| Media storage | **Private local directory** (selected) | Free demo, replaceable storage adapter |
| Local login | FastAPI-backed credential flow (selected); Argon2id suggested | No cloud dependency |
| Tests | **pytest**, FastAPI test client/httpx; TypeScript lint/typecheck | Fast feedback across features |
| CI | **GitHub Actions** (selected testing strategy; workflows suggested) | Shared automated gate |
| Task management | **GitHub Issues + Projects** (selected) | Transparent ownership and progress |

## Cloud-ready, not cloud-required

Use adapters/services for authentication and media so migration to managed auth, PostgreSQL and object storage is possible later. **Do not implement speculative cloud complexity in the MVP.** If managed-auth migration is ever performed, identity reconciliation/migration must be explicitly planned; preserving records is not automatic.

## Development environment baseline

- Install a consistent **Node.js LTS** and Python version across team. Pin exact supported versions after verifying Expo and dependencies; keep them in `.nvmrc`/`.python-version` or comparable files.
- Node package manager: **npm** unless team explicitly agrees otherwise; commit lockfile.
- Python: one `.venv` per developer; pin dependencies; keep one documented set of install/test/start commands.
- Keep sample configuration in `.env.example`; real `.env`, tokens, passwords and database contents out of Git.
- Avoid machine-specific absolute paths and scripts that work only on macOS or Windows.
- Prefer simple scripts over Docker for first local MVP, unless reproducibility becomes painful.

## Suggested conventions

- Python: type hints, clear FastAPI routers, format/lint with Ruff, `pytest` tests.
- TypeScript: strict mode, meaningful component props and typed API functions, ESLint/Prettier (or one equivalent unified formatter).
- API prefix: `/api/v1/`; resource-oriented naming; stable JSON error envelope.
- Represent time internally in UTC; display local-day limits in **Asia/Taipei**.
- Use database migrations rather than silently modifying tables on startup.

All unspecified library choices are **recommendations**, not immutable requirements. Record any change to shared standards via Impact-Based Approval.

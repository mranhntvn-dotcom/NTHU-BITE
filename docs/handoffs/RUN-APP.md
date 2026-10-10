# RUN-APP handoff

Date: 2026-10-10. Direct user request: run the app. Status: blocked.

Backend startup smoke executed and exited 1: missing fastapi, uvicorn, sqlalchemy, argon2, pydantic_settings and email_validator. Client start executed with npm.cmd start -- --web --offline and exited 1: expo executable unavailable. Neither application server started. No successful startup or UI test is claimed.

Dependency checks and registry/PyPI TCP probes confirmed missing packages and PermissionError errno 13 / WinError 10013. No repeated installation was attempted. Existing source, database and original planning documentation preserved.

Evidence: docs/checkpoints/run-app-attempt.json. Next: follow exact first-time install and two-terminal startup commands in docs/RUNNING.md from an internet-enabled PowerShell. After installation run blocked checkpoints and startup smoke, fixing actual failures before claiming completion.

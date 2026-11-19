# Shared backend infrastructure

All files here are shared. Read root AGENTS.md and TEAM_WORKFLOW.md impact rules.
Feature ownership grants read access, not automatic edit approval for database,
authentication, media authorization, errors, rate limits, body limits or config.
Request a scoped shared change with affected owners; preserve other feature tests.
Never bypass current_user, image checks or FK constraints to unblock feature UI.

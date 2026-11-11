# Use username and password for registration and login

Users previously needed email, password and a display name to register. Both
account forms now use only username/password; new profiles default their display
name to the normalized username. Duplicate usernames and invalid credentials
produce clear errors, with unchanged Argon2id/session/permission behavior.

Register/login and Profile contracts use username. Existing email-based accounts
can use their original email in the Username field. The ORM maps username to the
existing unique SQLite identifier column, preserving data without a migration.
Supporting client types, tests, local account tooling and API/docs are updated.

Validation:138 backend and40 client tests; typecheck/lint/Ruff;11 provisioning
and2 launcher tests (1 skipped); real disposable HTTP startup smoke and OpenAPI
export passed. Real Edge Auth checks passed at320/390/1024, including two-field
forms, registration/login, validation, duplicate username and wrong password.
Physical devices and full
integrated browser journeys were not run. See [handoff](../../handoffs/AUTH-USERNAME.md).

The existing private snapshot backend remains the demo runtime. The original
saved DB is unchanged at0004; no paid/cloud service, merge or push is included.

# Connect Table and Profile sections and reduce visible controls

Profile previously stacked identity, character, actions and tabs as separate
blocks. They now form one member space, with the current outfit beside its
Wardrobe action, three text tabs and one menu for secondary/private destinations.
Wide layouts put identity beside the character. Appearance options are selectable
rows and character controls open from one icon.

Table now uses a connected board with text tabs, a next-meal row, one global
create action and clickable table rows. Filters open from one summary control;
chat links stay contextual and Inbox remains separate from matching.

No API/schema/dependency/privacy change. Reuses the current GSAP/native motion,
protected media, server authority and static model fallback. The mixed tree and
original data are preserved.

Validation: 63 client tests, TypeScript/ESLint, web and Android exports, real
Table/Profile browser flows including menus/filters/reduced motion/asset failure,
live preview checks and Club viewport regression. Final evidence and explicit
unrun checks: [handoff](../../handoffs/SHARED-TABLE-PROFILE-COHESION.md).
Native device acceptance and the TA's Python metric remain open. Scope checks
correctly fail for the existing mixed tree; separate reviewed changes before merge.

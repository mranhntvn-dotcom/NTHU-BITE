# T03 — Label the Table header buttons

**Why.** The Table tab header has icon-only buttons (refresh, chat, bell) and a round **+**.
A new user does not know that **+** creates a table, which is part of the TA's "Together"
item (canteen proposals). Unclear buttons → we must explain → −3%.

**Where.** `app/(tabs)/together.tsx` and the header pieces it renders (follow the imports).

## Do
- Give the **+** a visible text label: "New table". Keep it the primary (accent) button.
- Under the tab chips, when the Explore list is empty or has tables, one helper line:
  "Join an open table, or start one at a canteen with New table."
- Make sure every icon-only button has an `accessibilityLabel` ("Refresh", "Chats",
  "Notifications", "Join with code").
- Fits at 320 and 390 px without wrapping into two rows of chaos (wrap neatly or shorten labels).

## Don't
Change table logic, the API, or other tabs.

## Done when
A first-time user can say what each header button does without asking; checks pass.
Commit: `Table: the create button and header icons say what they do`

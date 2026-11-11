# Local matching demo

This is an explicitly requested local development dataset. Nothing is deployed.
The supplied portraits are sample images for fictional personas, not claims
about anyone pictured. Original photographs are read only. Processed media and
login credentials remain in ignored local storage.

There are nine demo accounts aged 19-28 with varied fictional genders and food
preferences, six illustrative dishes, two demo venues/shops, and 18 public
imported food posts. All demo account names start with Demo; catalog entries and
post captions start with [DEMO]. Menus/prices are invented and labeled. Food
image authors, original pages and license links appear in each caption and
[the source manifest](data/demo-food-images.json). Images were downloaded once;
viewing the app needs no remote image service or API key.

## Try it

1. Open http://localhost:8081. Login details are in the private local file
   `.local/DEMO_ACCOUNTS.md`. Start with `demo_taster`.
2. Open Social > Community for public food posts. My posts shows that account's
   own imported samples.
3. Open Together. Preferences are already saved; Edit matching preferences lets
   you change them. Use Any gender and age 18-100 for the first test.
4. Agree to share the matching card, then Join matching queue. A demo partner is
   waiting through the ordinary matching API. No prebuilt match or automatic
   follows are created by the seed.
5. Open the match/chat and Bibi. Use a second browser or incognito window to sign
   in as the matched demo persona and test replies, secret answers and meal RSVP.

The optional foreground queue helper keeps one demo persona waiting at a time,
respecting the usual 30-minute queue expiry. It prevents the demo pool from
matching itself before the tester joins. It does not change age/gender filters,
restriction rules, one-active-match slots or friendship. It never joins the
tester account's queue. Stop the helper to stop re-enqueuing; existing entries
expire normally. Demo personas do not send automatic chat replies.

## Repeat the seed or start the queue helper

Run from the repository root, using the supplied `1710Photos` directory. Food
assets must first exist at `.local/demo-assets/<key>.jpg`, using the six URLs
in the source manifest. No photo files are committed to the repository.

```powershell
# Set this to the supplied portrait folder on your machine.
$photosPath = 'C:\path\to\1710Photos'
.\backend\.venv\Scripts\python.exe scripts/seed_matching_demo.py --apply --photos $photosPath
.\backend\.venv\Scripts\python.exe scripts/seed_matching_demo.py --apply --queue-only --watch
```

The helper needs the installed backend development dependencies (TestClient).
It makes a private SQLite backup before seeding, refuses conflicting demo IDs
or account credentials, and never resets users/passwords or removes records.
Stable post IDs make repeated imports idempotent. Existing prepared demo profile
edits are kept on rerun. Imported posts use the existing legacy/imported-media
representation; no fake camera receipt or capture-time proof is fabricated, and
the app's camera-only creation flow is unchanged.

This Windows agent environment intermittently denies IPv4 socket pairs
(WinError 10013). The executed local runtime wrappers use IPv6 only for asyncio's
internal socket pair; API/data/authorization behavior is unchanged. This is a
local process workaround, not a machine-wide network/configuration change.

## Image policy

All image inputs now allow up to 5,000,000 decoded bytes of JPEG/PNG, with a
7,000,000-byte request ceiling including base64/JSON. There is no 16 MP
application limit. Format checks, metadata stripping, authenticated photo
access and Pillow decompression-bomb safeguards remain. Crop uploads retain
resolution and start at JPEG quality 95 instead of forcing a 1024 px thumbnail;
storage preserves resolution within the 5 MB budget instead of forcing 1600 px.
Larger source files need compression/cropping to meet the 5 MB upload budget.

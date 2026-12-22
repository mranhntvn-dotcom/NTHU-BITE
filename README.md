<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/media/readme/hero-night.webp" />
    <img src="docs/media/readme/hero-day.webp" width="100%" alt="NTHU BITE. Good food, small budget, better company. Bibi, a white bun, waves from a food stall with noodles, steamed buns and bubble tea." />
  </picture>
  <h1>NTHU BITE</h1>
  <p>The campus dining app for National Tsing Hua University in Hsinchu, Taiwan.<br />
  Find a meal, keep it within budget, and get a table together.</p>
  <p>
    <img src="https://img.shields.io/badge/Expo-58-FFC531?style=flat-square&amp;labelColor=1B1B1B&amp;logo=expo&amp;logoColor=white" alt="Expo 58" />
    <img src="https://img.shields.io/badge/React%20Native-0.88-8FE3C0?style=flat-square&amp;labelColor=1B1B1B&amp;logo=react&amp;logoColor=white" alt="React Native 0.88" />
    <img src="https://img.shields.io/badge/TypeScript-6.0-FF8A6B?style=flat-square&amp;labelColor=1B1B1B&amp;logo=typescript&amp;logoColor=white" alt="TypeScript 6.0" />
    <img src="https://img.shields.io/badge/Python-3.13-FFC531?style=flat-square&amp;labelColor=1B1B1B&amp;logo=python&amp;logoColor=white" alt="Python 3.13" />
    <img src="https://img.shields.io/badge/FastAPI-0.115-8FE3C0?style=flat-square&amp;labelColor=1B1B1B&amp;logo=fastapi&amp;logoColor=white" alt="FastAPI 0.115" />
    <img src="https://img.shields.io/badge/SQLite-local--first-FF8A6B?style=flat-square&amp;labelColor=1B1B1B&amp;logo=sqlite&amp;logoColor=white" alt="SQLite local--first" />
  </p>
  <p>
    <a href="#a-look-inside">A look inside</a> ·
    <a href="#features">Features</a> ·
    <a href="#quickstart">Quickstart</a> ·
    <a href="#architecture">Architecture</a> ·
    <a href="#documentation">Documentation</a>
  </p>
</div>

---

It's 11:58. Class just ended, there is NT$100 in your pocket, and three canteens have a
thousand dishes between them. NTHU BITE answers the three questions that follow:
**what** to eat, **what it costs** you today, and **who** is coming along.

<table>
  <tr>
    <td align="center" width="25%"><h3>1,064</h3>dishes in the catalog</td>
    <td align="center" width="25%"><h3>3</h3>campus canteens<br /><sub>小吃部 · 水木 · 風雲樓</sub></td>
    <td align="center" width="25%"><h3>5</h3>planning goals</td>
    <td align="center" width="25%"><h3>0</h3>cloud services required</td>
  </tr>
</table>

## A look inside

The app has a Day theme called *Receipt* and a Night theme called *Night Market*.
Switch GitHub between light and dark mode to see both.

<table>
  <tr>
    <td align="center" valign="top" width="33%">
      <strong>Ask Bibi</strong><br />
      <sub>Say what you crave, in your own words</sub><br /><br />
      <picture><source media="(prefers-color-scheme: dark)" srcset="docs/media/readme/bibi-night.webp" /><img src="docs/media/readme/bibi-day.webp" width="250" alt="Bibi answers a request for vegetarian noodles under 100 with matching catalog dishes" /></picture>
    </td>
    <td align="center" valign="top" width="33%">
      <strong>Explore the campus</strong><br />
      <sub>Pick a canteen, open its menu</sub><br /><br />
      <picture><source media="(prefers-color-scheme: dark)" srcset="docs/media/readme/map-night.webp" /><img src="docs/media/readme/map-day.webp" width="250" alt="Illustrated campus map with the Shuimu canteen selected and its dish count" /></picture>
    </td>
    <td align="center" valign="top" width="33%">
      <strong>Plan the day</strong><br />
      <sub>Lunch and dinner on one receipt</sub><br /><br />
      <picture><source media="(prefers-color-scheme: dark)" srcset="docs/media/readme/planner-night.webp" /><img src="docs/media/readme/planner-day.webp" width="250" alt="A day plan printed like a receipt: lunch and dinner for NT$170 of a NT$200 budget" /></picture>
    </td>
  </tr>
  <tr>
    <td align="center" valign="top" width="33%">
      <strong>Snap your plate</strong><br />
      <sub>BITE Vision suggests, you confirm</sub><br /><br />
      <picture><source media="(prefers-color-scheme: dark)" srcset="docs/media/readme/vision-night.webp" /><img src="docs/media/readme/vision-day.webp" width="250" alt="BITE Vision asks the user to confirm a curry fried croquette donburi for NT$95" /></picture>
    </td>
    <td align="center" valign="top" width="33%">
      <strong>Share a table</strong><br />
      <sub>Open one, or join with a room code</sub><br /><br />
      <picture><source media="(prefers-color-scheme: dark)" srcset="docs/media/readme/table-night.webp" /><img src="docs/media/readme/table-day.webp" width="250" alt="Table shows the next shared meal, its room code and open tables with free seats" /></picture>
    </td>
    <td align="center" valign="top" width="33%">
      <strong>Make it yours</strong><br />
      <sub>A 3D avatar, streaks and quests</sub><br /><br />
      <picture><source media="(prefers-color-scheme: dark)" srcset="docs/media/readme/profile-night.webp" /><img src="docs/media/readme/profile-day.webp" width="250" alt="Profile with a 3D avatar, meal streak, daily check-in and follower counts" /></picture>
    </td>
  </tr>
</table>

<sub>Captured from the running web app with disposable accounts and sample tables.</sub>

## Features

| | What you get |
| :-- | :-- |
| **Discover** | Search and filter by canteen, price, diet or type. Bibi turns a sentence into filters, and every result is a real catalog entry. |
| **Planner** | Set a budget and choose a goal: balanced, cheapest, high protein, calorie target or month-end saver. Compare the options, save one, then log what you really ate. |
| **BITE Vision** | Photograph one dish and confirm the match. When the model is unsure it says so, and you pick from the menu. Receipt mode reads the items and prices on a receipt. |
| **Feed** | Share food posts, questions and polls. Choose the audience for each post: only you, friends or the community. |
| **Table** | Open a public or private table for two to five people, invite friends, and plan in the table's own chat. |
| **Profile** | Dress your 3D avatar, collect meal tickets and badges, and level up through daily quests. |

### Built on a few firm rules

- **No invented food facts.** Dishes and prices come from the catalog. Missing nutrition is shown as missing.
- **Allergies are never guessed.** Bibi cannot verify allergens, so it declines and sends you to the stall.
- **Photos stay protected.** The server checks permission each time it serves a protected photo.
- **A plan is not a meal.** Planned dishes and logged meals stay separate, so your journal stays honest.

## Quickstart

You need the versions in [`.python-version`](.python-version) and [`.nvmrc`](.nvmrc): Python 3.13 and Node 24.
These steps create a new local database and load the campus menus.

**1. Start the API**

```bash
git clone https://github.com/mranhntvn-dotcom/NTHU-BITE.git
cd NTHU-BITE/backend
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m alembic upgrade head
python -m app.modules.food.import_catalog data/campus_food_catalog.json --database data/bite.db
python -m app.modules.food.import_catalog data/shuimu_food_catalog.json --database data/bite.db
python -m app.modules.food.import_catalog data/fengyun_food_catalog.json --database data/bite.db
python -m uvicorn app.main:app --port 8000
```

**2. Start the app** in a second terminal, from the repository root

```bash
cd apps/client
npm ci
npm run web
```

**3. Open [localhost:8081](http://localhost:8081)** and create a test account. The interactive
API docs are at [localhost:8000/docs](http://localhost:8000/docs).

> [!IMPORTANT]
> Run the import once, on a new database. If you already have data, follow the
> [runbook](docs/RUNNING.md#database-setup-and-upgrades) to back up and upgrade it.

<details>
<summary><strong>Windows (PowerShell)</strong></summary>
<br />

Use these commands to create and activate the environment, then continue from
`python -m alembic upgrade head` above. Windows has no system time zone database, so the
backend also needs `tzdata`.

```powershell
cd NTHU-BITE\backend
py -3.13 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt tzdata
```

</details>

<details>
<summary><strong>Optional: Bibi AI, dish recognition and receipts</strong></summary>
<br />

The core app runs without these. Bibi falls back to a local parser when AI is off.

| Feature | Needs | Data leaves the machine? |
| :-- | :-- | :-- |
| Dish recognition | A local ONNX model bundle ([Vision runbook](docs/handoffs/VISION-FEWSHOT.md)) | No |
| Bibi AI | The Antigravity CLI, signed in, or a Gemini API key ([settings](backend/.env.example)) | Yes, your request goes to Google |
| Receipt reading | The Antigravity CLI, signed in ([settings](backend/.env.example)) | Yes, the receipt photo goes to Google |

</details>

<details>
<summary><strong>Phones, camera and location</strong></summary>
<br />

The browser app is the tested path. Native camera and location still need checks on real devices.
A phone needs your computer's LAN address, matching CORS origins and camera permission.
See [phone setup](docs/RUNNING.md#phones-camera-and-location).

</details>

## Architecture

One client, one Python server and one database file. The server owns every rule that matters:
validation, permissions, ranking and meal planning.

```mermaid
flowchart LR
    App["Expo + React Native"] -->|"HTTP / JSON"| API["FastAPI<br/>modular monolith"]
    API --> Food["Food<br/>catalog · planner · Bibi"]
    API --> People["People<br/>feed · tables · chat · progress"]
    API --> Vision["BITE Vision<br/>dish · receipt"]
    Food --> DB[("SQLite")]
    People --> DB
    Vision --> DB
    People --> Media["Protected local media"]
    Vision -.-> Model["Local ONNX model"]
    Food -.-> AI["Optional AI provider"]
    Vision -.-> AI
```

<sub>Dotted lines are optional.</sub>

| Path | What lives there |
| :-- | :-- |
| [`apps/client`](apps/client/) | Expo routes, screens, themes and the typed API client |
| [`backend`](backend/) | FastAPI modules, migrations and tests |
| [`ml/bite_vision`](ml/bite_vision/) | Offline training and evaluation for dish recognition |
| [`scripts`](scripts/) | Launchers, demo data, and verification tools |
| [`docs`](docs/README.md) | Decisions, contracts, runbooks and handoffs |

## Documentation

| Read this | To learn |
| :-- | :-- |
| [Product map](docs/APP_DESCRIPTION.md) | What each part of the app does, and its limits |
| [Architecture](ARCHITECTURE.md) | How the pieces fit together |
| [API](docs/API.md) and [schema](docs/SCHEMA.md) | Endpoints, rules and tables |
| [Design system](DESIGN_SYSTEM.md) | Themes, components and visual language |
| [Runbook](docs/RUNNING.md) | Setup, upgrades, demo data and troubleshooting |
| [Decisions](DECISIONS.md) | What the team chose, and why |

## Contributing

Read the [team workflow](TEAM_WORKFLOW.md) and the [ownership map](docs/FEATURE_OWNERSHIP.md), then branch from `main`.
On Linux or macOS, `make test` runs the backend, tooling and client checks. The
[verification guide](docs/VERIFICATION.md) covers other setups. Keep databases, credentials and
private photos out of commits.

<div align="center">
  <br />
  <img src="docs/media/readme/bibi.svg" width="48" alt="" />
  <p><strong>Hungry? Bibi is waiting.</strong><br />
  <sub>A student project at National Tsing Hua University, Hsinchu.</sub></p>
</div>

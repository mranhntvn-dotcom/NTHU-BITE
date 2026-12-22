<div align="center">
  <img src="docs/media/readme/night-market.webp" width="960" alt="Illustration of students sharing rice bowls and noodles at a Taiwanese campus night market" />
  <h1>NTHU BITE</h1>
  <p><strong>Campus menus, budget meal plans, and shared tables.</strong></p>
  <p>A campus dining app for National Tsing Hua University students in Hsinchu, Taiwan.</p>
  <p>
    <a href="#app-preview">App preview</a> ·
    <a href="#what-you-can-do">Features</a> ·
    <a href="#run-locally">Quickstart</a> ·
    <a href="#architecture">Architecture</a>
  </p>
  <p><code>Expo</code> · <code>React Native</code> · <code>TypeScript</code> · <code>Python</code> · <code>FastAPI</code> · <code>SQLite</code></p>
</div>

NTHU BITE puts the campus menu, a budget planner, and group dining in one place.
Browse meals around Xiao Chi Bu, Shuimu, and Fengyun, pick something that fits your
budget, and invite friends to a table. After eating, record the meal in your private
journal or share a post with an audience you choose.

## App preview

<table>
  <tr>
    <td align="center" width="33%"><strong>Explore the campus menu</strong></td>
    <td align="center" width="33%"><strong>Build a budget plan</strong></td>
    <td align="center" width="33%"><strong>Recognize a dish</strong></td>
  </tr>
  <tr>
    <td align="center" valign="top"><img src="docs/media/readme/campus-map.png" width="250" alt="Discover shows the illustrated campus map, selectable canteens, and Shuimu’s dish count" /></td>
    <td align="center" valign="top"><img src="docs/media/readme/planner.png" width="250" alt="Planner displays meals and total prices for a daily TWD budget" /></td>
    <td align="center" valign="top"><img src="docs/media/readme/dish-vision.png" width="250" alt="BITE Vision asks the user to confirm the recognized Li Ze croquette donburi" /></td>
  </tr>
</table>

<sub>Screens captured from the running web app using test accounts.</sub>

## What you can do

| Area | In the app |
| --- | --- |
| **Discover** | Search by dish, filter by canteen, price, or diet, and open the campus map. Ask Bibi for something like “vegetarian noodles under NT$100.” Results come from the catalog. |
| **Planner** | Set a TWD budget, pick meal slots, compare plans, and save one for the day. Track what you actually ate and spent in a private journal. |
| **BITE Vision** | Use a plate photo to look up a dish with a configured local ONNX model. Check the result against the menu before logging it, or use the manual picker when Vision is unsure. |
| **Feed and Table** | Share food posts, questions, and polls. Browse public tables, arrange private meals, and chat with the people joining you. |
| **Profile** | Customize your avatar and view your food passport, meal tickets, and progress. |

## Run locally

Use the Python and Node versions in [`.python-version`](.python-version) and
[`.nvmrc`](.nvmrc). The quickstart launches the browser app with a **labeled demo catalog**
and a local SQLite database.

```bash
git clone https://github.com/mranhntvn-dotcom/NTHU-BITE.git
cd NTHU-BITE
python3.13 -m venv backend/.venv
source backend/.venv/bin/activate
cd backend
python -m pip install -r requirements.txt
python -m alembic upgrade head
python -m app.modules.food.import_catalog ../docs/data/demo-catalog.json
python -m uvicorn app.main:app --port 8000
```

In a second terminal, start from the repository root.

```bash
cd apps/client
npm ci
npm run web
```

Open [http://localhost:8081](http://localhost:8081) and create a test account. FastAPI
serves the [interactive API docs](http://localhost:8000/docs) on port 8000.
The demo catalog import is for an empty catalog. Follow the runbook for an existing database.

<details>
  <summary>Windows, campus menus, and phone setup</summary>

Follow the [Windows setup](docs/RUNNING.md#windows) for PowerShell. If Python on Windows
cannot load the `Asia/Taipei` time zone, install `tzdata` in the backend virtual environment.
The runbook also covers the [campus catalog workflow](docs/RUNNING.md#demo-data) and
[phone setup over LAN](docs/RUNNING.md#phones-camera-and-location).

The local catalog, Planner, Feed, and Table run without a cloud service. Dish recognition
requires a compatible local model bundle. Receipt reading requires a separately configured
provider. See the [Vision runbook](docs/handoffs/VISION-FEWSHOT.md) and
[Vision API notes](docs/features/SHARED-BITE-VISION.md).

</details>

## Architecture

```mermaid
flowchart LR
    App["Expo + React Native"] -->|"HTTP / JSON"| API["FastAPI"]
    API --> Catalog["Catalog and Planner"]
    API --> Social["Accounts, Feed and Table"]
    API --> Vision["BITE Vision"]
    Catalog --> DB[("SQLite")]
    Social --> DB
    Social --> Media["Protected local media"]
    Vision --> DB
    Vision --> Model["Optional local ONNX model"]
```

- **[`apps/client/`](apps/client/)** contains Expo routes, React Native screens, and the typed API client.
- **[`backend/`](backend/)** owns validation, authorization, meal planning, and SQLite migrations.
- **[`ml/bite_vision/`](ml/bite_vision/)** contains the offline training and evaluation pipeline for dish recognition.
- **[`docs/`](docs/README.md)** holds design decisions, contracts, workflow notes, and handoffs.

The server checks permissions when serving protected photos. The app keeps meal plans and
confirmed journal entries separate. Menus and prices reflect the imported catalog, and
nutrition shows where data is available. [Architecture](ARCHITECTURE.md) · [API](docs/API.md) · [Schema](docs/SCHEMA.md)

## Contributing

Start with the [team workflow](TEAM_WORKFLOW.md) and [feature ownership map](docs/FEATURE_OWNERSHIP.md).
Use [`make test`](Makefile) for the backend, tooling, and client checks, or follow the
[verification guide](docs/VERIFICATION.md) for platform-specific steps.
Keep local databases, account credentials, and private photos out of commits.

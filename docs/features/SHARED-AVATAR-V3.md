# SHARED-AVATAR-V3 — two base bodies, lock hair, layered wardrobe, decal faces

**Status:** Approved by the leader/owner 2026-11-10 (direct assignment, no Issue number).
Supersedes [SHARED-AVATAR-V2](SHARED-AVATAR-V2.md) for assets, catalog and appearance shape; the
lobby, table and time-option APIs are unchanged. Handoff: [SHARED-AVATAR-V3](../handoffs/SHARED-AVATAR-V3.md).

**Split:** Claude Code owns the generator (`scripts/avatar/`), the GLB assets, and the client renderer
(`apps/client/src/avatar/AvatarFigure.tsx`, `look.ts`, `apps/client/src/api/character.ts` types).
Codex owns the Python catalog/validation/migration/outfit codes (`backend/app/modules/club/`), backend
tests, `docs/API.md`, and then the Studio UI and icons. This file is the contract both sides build to;
change it only together.

## Assets

- `apps/client/assets/avatar/bite-avatar-boy.glb`, `bite-avatar-girl.glb` (one per `body_type`:
  `male` → boy, `female` → girl) and `bite-avatar-v3.json` (manifest: mesh, material, joint, clip and
  morph names, sizes, sha256). Build: `.venv/bin/python scripts/avatar/build.py --out apps/client/assets/avatar`.
- Both files have the **same** mesh, material, joint, morph (`width`, `head`, `proportions`) and clip
  (`Idle`, `Wave`, `Cheer`, `Sit`) names. Height 1.25 m, +Y up, +Z forward. Budget ≤ 10 MB each.
- Every mesh except `Body`, `Under_top`, `Under_shorts` is hidden by default (`extras.visible`).

## Meshes and materials

| Mesh | Materials | Notes |
|---|---|---|
| `Body` | `Skin` | always shown |
| `Under_top`, `Under_shorts` | `Underwear` | hide `Under_top` when a top or dress is worn, `Under_shorts` when a bottom or dress is worn |
| `Face_<face>` ×10 | `Iris` (eye colour), `FaceInk` (fixed `#FFFFFF`) | exactly one shown |
| `Hair_<style>` ×7 | `Hair`, `HairTie` (twintails only) | exactly one shown |
| `Top_tee` | `Top`, `TopAccent` | |
| `Top_shirt` | `Top`, `TopAccent`, `Button` | turn-down collar |
| `Top_hoodie` | `Top`, `TopAccent`, `Print` | NTHU chest print |
| `Top_stripe` | `TopStripe` | textured stripes |
| `Top_cardigan` | `TopKnit`, `Button` | textured pinstripes |
| `Neck_tie` | `Tie` | textured stripes |
| `Outer_blazer` | `Outer`, `OuterTrim`, `DetailDark` | |
| `Outer_varsity` | `Outer`, `OuterAccent`, `OuterRib`, `DetailWhite` | |
| `Bottom_pleated`, `Bottom_ruffle`, `Bottom_wide`, `Bottom_shorts` | `Bottom` | |
| `Bottom_straight`, `Bottom_cargo` | `Bottom`, `BottomAccent` | cuffs / pockets |
| `Dress_starry` | `Dress`, `DressAccent`, `DressBow` | textured stars |
| `Legs_tights` | `Legwear` | |
| `Legs_warmers` | `Legwear2` | |
| `Shoes_sneakers`, `Shoes_hightops` | `Shoes`, `ShoesAccent`, `DetailWhite` | |
| `Shoes_boots`, `Shoes_loafers` | `Shoes`, `ShoesAccent` | |

Textured materials multiply their colour by a texture (white areas take the colour). Accessories
(`Acc_*`) come later; the accessory list ships empty.

## Catalog (`GET /club/wardrobe`)

```jsonc
{
  "model_id": "bite_avatar_v3", "version": 3,
  "body_types": [
    {"id": "male", "label": "Boy", "asset": "boy", "default": { /* full Outfit, see Defaults */ }},
    {"id": "female", "label": "Girl", "asset": "girl", "default": { }}
  ],
  "body": {"height_cm": {"min": 145, "max": 200, "default": 170},
           "sliders": [{"id": "width", "label": "Width", "default": 50}, {"id": "head", ...}, {"id": "proportions", ...}]},
  "skins": [Swatch],                      // unchanged tone_1..tone_6
  "faces": [{"id": "bright", "label": "Bright", "icon": "face_bright", "mesh": "Face_bright", "set": "boy"}],
  "eyes": {"colors": [Swatch]},           // tints material Iris
  "hair": {"styles": [{"id": "short", "label": "Short", "mesh": "Hair_short", "icon": "hair_short", "set": "boy"}],
           "colors": [Swatch]},
  "slots": [{"id": "top", "label": "Top", "required": false}, ...],   // order: top, neck, outer, bottom, dress, legwear, shoes
  "items": [CatalogItem],
  "accessories": {"points": ["head", "face", "neck", "back", "waist", "hand", "tail"], "items": []},
  "poses": ["Idle", "Wave", "Cheer"]
}
```

`Swatch = {id, label, color, accent?}`. `set` (`"boy"`/`"girl"`) only orders and groups the pickers:
**any body may use any face or hair**.

```jsonc
CatalogItem = {
  "id": "varsity", "slot": "outer", "label": "Varsity jacket", "collection": "basic" | "nthu",
  "meshes": ["Outer_varsity"],          // shown together
  "tint": {"Outer": "color", "OuterRib": "accent", "OuterAccent": "#F4F1EA", "DetailWhite": "#FFFFFF"},
  "colors": [Swatch], "icon": "item_varsity", "description": "…",
  "requires": null | {"slot": "top", "items": ["shirt"]}
}
```

`tint` values: `"color"` → swatch.color; `"accent"` → swatch.accent, or when the swatch has none a
derived shade (×0.86 on light colours, ×1.25 on dark; same rule as v2); `"print"` → contrast lettering
(`#6B2C91` on light swatches, `#FFFFFF` on dark); `"#RRGGBB"` → fixed.

### Faces (10) and hair (7)

| set | faces (id → label) | hair styles |
|---|---|---|
| boy | `bright` Bright, `grin` Grin, `cool` Cool, `wink` Wink, `sleepy` Sleepy | `short` Short, `messy` Wolf cut, `part` Curtain part |
| girl | `sweet` Sweet, `joy` Joy, `sparkle` Sparkle, `cheeky` Cheeky, `shy` Shy | `bob` Bob, `long` Long, `twintails` Twin tails, `bun` High bun |

Eye colours: `brown #5A3A2E`, `black #2A2228`, `hazel #8A6A3C`, `blue #4F7FB8`, `green #5E8F55`,
`violet #7D63B8`. Hair colours: v2 list plus `white #EDEBF2`.

### Items (ids are frozen; append only)

| id | slot | meshes | tint | colours |
|---|---|---|---|---|
| `tee` | top | Top_tee | Top=color, TopAccent=accent | BASIC |
| `shirt` | top | Top_shirt | Top=color, TopAccent=accent, Button=#F2EFE8 | WHITE, sky `#CFE0F2`, pink `#F4D6DF`, BLACK |
| `hoodie` | top | Top_hoodie | Top=color, TopAccent=accent, Print=print | BASIC + cream `#F6EFD8` + PURPLE (nthu) |
| `stripe_knit` | top | Top_stripe | TopStripe=color | WHITE, cream, sky, pink |
| `cardigan` | top | Top_cardigan | TopKnit=color, Button=#F2EFE8 | lilac `#8C83D6`, cream, pink, sage `#9DB89A`, navy |
| `tie` | neck | Neck_tie | Tie=color | wine `#8E2B3E`, navy, BLACK, PURPLE — requires top `shirt` |
| `blazer` | outer | Outer_blazer | Outer=color, OuterTrim=accent, DetailDark=#2B2630 | BLACK (accent `#5468B0`), navy, grey, cream |
| `varsity` | outer | Outer_varsity | Outer=color, OuterRib=accent, OuterAccent=#F4F1EA, DetailWhite=#FFFFFF | PURPLE (accent `#3E2466`, nthu), navy, BLACK, forest |
| `pleated_skirt` | bottom | Bottom_pleated | Bottom=color | grey `#6E6B78`, BLACK, navy, PURPLE, pink `#E8A6B9` |
| `ruffle_skirt` | bottom | Bottom_ruffle | Bottom=color | BLACK, WHITE, pink, lilac |
| `wide_pants` | bottom | Bottom_wide | Bottom=color | BLACK, denim `#7D93BE`, grey, cream, navy |
| `straight_pants` | bottom | Bottom_straight | Bottom=color, BottomAccent=accent | BLACK, navy, grey, sand `#BFA680` |
| `cargo_pants` | bottom | Bottom_cargo | Bottom=color, BottomAccent=accent | khaki `#6E6A4E`, BLACK, grey, sand |
| `shorts` | bottom | Bottom_shorts | Bottom=color | navy, BLACK, denim, sand |
| `starry_dress` | dress | Dress_starry | Dress=color, DressBow=accent, DressAccent=#E9ECF8 | night `#27306B` (accent `#1E2558`), PURPLE, BLACK, pink |
| `tights` | legwear | Legs_tights | Legwear=color | BLACK `#2C2830`, grey, WHITE |
| `leg_warmers` | legwear | Legs_warmers | Legwear2=color | cream `#F7F4EE`, grey, pink, BLACK |
| `tights_warmers` | legwear | Legs_tights, Legs_warmers | Legwear=color, Legwear2=accent | BLACK (accent cream) , grey (accent WHITE) |
| `sneakers` | shoes | Shoes_sneakers | Shoes=color, ShoesAccent=accent, DetailWhite=#FFFFFF | WHITE, BLACK, grey, PURPLE |
| `high_tops` | shoes | Shoes_hightops | Shoes=color, ShoesAccent=accent, DetailWhite=#FFFFFF | WHITE, BLACK, navy, PURPLE |
| `boots` | shoes | Shoes_boots | Shoes=color, ShoesAccent=accent | WHITE, BLACK, BROWN |
| `loafers` | shoes | Shoes_loafers | Shoes=color, ShoesAccent=accent | BLACK, BROWN |

BASIC, WHITE, BLACK, PURPLE, BROWN are the v2 swatches.

## Appearance (`GET/PUT /club/avatar`)

```jsonc
{
  "model_id": "bite_avatar_v3",
  "body_type": "male" | "female",          // picks the GLB
  "body": {"width": 50, "head": 50, "proportions": 50, "height_cm": 170 | null, "height": 45},
  "skin": "tone_3", "face": "bright", "hair": {"style": "short", "color": "black"},
  "eyes": {"color": "brown"},
  "clothing": {"top": Equipped|null, "neck": Equipped|null, "outer": Equipped|null, "bottom": Equipped|null,
               "dress": Equipped|null, "legwear": Equipped|null, "shoes": Equipped},
  "accessories": [],
  "pose": "Idle" | "Wave" | "Cheer",
  "revision": 3
}
```

Validation (Python): every id from the catalog and the colour from that item's `colors`; `dress` set
⇒ `top`, `bottom`, `neck` are null; `dress` null ⇒ `top` and `bottom` both set; `neck` only with a top
listed in the tie's `requires`; `shoes` required. Height stays owner-only (public views get
`height_cm: null`), as in v2.

### Defaults (also `body_types[].default`)

- male: skin `tone_3`, face `bright`, hair `short`/`black`, eyes `brown`, top `tee`/white,
  bottom `wide_pants`/black, shoes `sneakers`/white.
- female: skin `tone_2`, face `sweet`, hair `bob`/`brown`, eyes `brown`, top `shirt`/white,
  neck `tie`/wine, bottom `pleated_skirt`/grey, shoes `high_tops`/white.

### Migration

Stored v1/v2 appearances and saved outfits are converted **on read**: keep `body_type`, skin, hair
colour, body sliders and height; everything else becomes the body type's default. The next save writes
v3. Outfit codes get a new version; older codes return the existing "This outfit code is not valid."

### Clarifications (2026-11-10, from the backend run)

- Outfit codes are **code version 7** (2-6 shipped for v2); every older version is rejected. Catalog
  and appearance stay version 3.
- Reading a migrated saved-outfit slot regenerates its code for the converted outfit (slot, name and
  `updated_at` kept); the next write persists it.
- Legacy v1/robot PUT bodies stay accepted (strict legacy validation) and become the v3 default look
  with pose `Idle`; v2-shaped PUT bodies are rejected.
- Repeated colour names: light pink `#F4D6DF` for shirt, stripe knit and cardigan, v2 pink `#E8A6B9`
  elsewhere; grey `#6E6B78` only on the pleated skirt, v2 grey `#9CA3AF` elsewhere; cream `#F6EFD8`
  except leg warmers `#F7F4EE`. Owner to confirm the palette before codes are released.

## Client resolution (`resolveLook`, Claude)

Meshes: `Body`, `Face_<face>`, the hair mesh, every `meshes` entry of each worn item, plus
`Under_top` / `Under_shorts` per the rule above. Colours: `Skin`, `Hair`, `Iris` (eye colour),
`Underwear #FAFAFA`, `HairTie #8A6BC8`, `FaceInk #FFFFFF`, then each worn item's `tint`. Slot layering
is geometric (offsets in the generator), so the client never reorders anything.

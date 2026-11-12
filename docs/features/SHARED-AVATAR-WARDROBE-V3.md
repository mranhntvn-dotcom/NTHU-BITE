# SHARED-AVATAR-WARDROBE-V3: more clothing, hair and accessories on the shared body

**Status:** Approved by the leader on 2026-11-09 with full autonomy ("tôi cho bạn toàn bộ quyền quyết định"). The reference sheets are `design/references/avatar/outfits.webp` and `phukien.webp`, both team-supplied (removed from the repo on 2026-11-12; still in git history). The art is original procedural Python, not copied from the sheets.
**Builds on:** [SHARED-AVATAR-V2](SHARED-AVATAR-V2.md) and the shared unisex body from [SHARED-AVATAR-UNISEX](../handoffs/SHARED-AVATAR-UNISEX.md).

Every list below is **append-only**: existing ids, meshes and order never change. Mesh names are the GLB contract. The client shows a mesh by name and tints materials by name.

## Clothing (append to `ITEMS`; 16 → 31, the 5-bit item index maximum)

| # | id | slot | mesh | label | notes |
|---|----|------|------|-------|-------|
| 17 | `varsity_jacket` | outer | `Outer_varsity` | Varsity jacket | Two-tone: `Outer` body, sleeves in `OuterAccent`. Swatches set `accent` for the sleeve colour. |
| 18 | `cargo_pants` | bottom | `Bottom_cargo` | Cargo pants | Side pockets |
| 19 | `high_tops` | shoes | `Shoes_hightops` | High-top sneakers | Ankle collar; white sole and laces (Detail) |
| 20 | `blazer` | outer | `Outer_blazer` | School blazer | Lapels in `OuterAccent`; gold buttons (Detail) |
| 21 | `school_shirt` | top | `Top_schoolshirt` | Shirt and tie | Tie in `DetailRed` |
| 22 | `adventurer_tunic` | top | `Top_tunic` | Adventurer tunic | Leather belt and pouch (Detail); pairs with `royal_cape` and `boots` |
| 23 | `boots` | shoes | `Shoes_boots` | Boots | Calf-high |
| 24 | `onesie` | dress | `Dress_onesie` | Cozy onesie | Full-body suit with long sleeves and legs; zip in `DressAccent`; pairs with `dino_hood` and `slippers` |
| 25 | `slippers` | shoes | `Shoes_slippers` | Fluffy slippers | Round, plush |
| 26 | `pleated_skirt` | bottom | `Bottom_pleated` | Pleated skirt | Box pleats; hem band in `Bottom` |
| 27 | `idol_dress` | dress | `Dress_idol` | Idol dress | Tiered ruffles in `DressAccent`; big chest bow (DetailRed) |
| 28 | `sailor_top` | top | `Top_sailor` | Sailor top | Square collar in `TopAccent`; red bow (Detail) |
| 29 | `princess_gown` | dress | `Dress_princess` | Princess gown | Long, puff sleeves, frill collar and hem in `DressAccent` |
| 30 | `striped_tee` | top | `Top_striped` | Striped tee | Horizontal stripes in `TopAccent` |
| 31 | `overalls` | bottom | `Bottom_overalls` | Overalls | Bib and straps, worn over a top |

## Hair (append to `HAIR_STYLES`; 9 → 16, the 4-bit v5 hair index maximum)

| id | mesh | label |
|----|------|-------|
| `space_buns` | `Hair_spacebuns` | Space buns |
| `braids` | `Hair_braids` | Twin braids |
| `idol_tails` | `Hair_idoltails` | Idol pigtails |
| `long_wavy` | `Hair_longwavy` | Long waves |
| `side_part` | `Hair_sidepart` | Side part |
| `messy` | `Hair_messy` | Messy |
| `curly` | `Hair_curly` | Curly |

Hair is also optimised: there are fewer triangles per strand, and every style is refitted to the shared head.

## Accessories (append to `ACCESSORIES`; 24 → 34)

| id | point | mesh | label |
|----|-------|------|-------|
| `neko_headband` | head | `Acc_nekoband` | Neko headband |
| `halo` | head | `Acc_halo` | Angel halo |
| `devil_horns` | head | `Acc_devilhorns` | Devil horns |
| `sun_hat` | head | `Acc_sunhat` | Flower sun hat |
| `angel_wings` | back | `Acc_angelwings` | Angel wings |
| `devil_wings` | back | `Acc_devilwings` | Devil wings |
| `winged_backpack` | back | `Acc_wingpack` | Winged backpack |
| `bubbles` | back | `Acc_bubbles` | Floating bubbles |
| `fox_tails` | tail | `Acc_foxtails` | Nine fox tails |
| `devil_tail` | tail | `Acc_deviltail` | Devil tail |

Each accessory has its own material, `Acc<Name>` (for example `AccNekoband` or `AccFoxtails`), and may use fixed `Detail*` trims. Head-wear hair rules on the client:
- `sun_hat` counts as a **hat**.
- `halo`, `devil_horns` and `neko_headband` do not.

## Outfit code v6

There are now 34 accessories, more than a 5-bit index allows. v6 is v5 with a **6-bit accessory index**:

- Payload: 121 bits in 16 bytes, followed by CRC16.
- Encoding: 32 Crockford base32 digits, so codes are `BITE-` plus 8 groups of 4 digits (**44 characters**).
- Decoding:
  - 44-character codes decode as v6.
  - 39-character codes keep decoding as v5, then v4, then v3.
  - 29-character codes keep decoding as v2.
- New saves use v6.

## Icons

Every new item, hair style and accessory gets an icon named after its id (`hair_<id>` for hair), following the existing icon rules.

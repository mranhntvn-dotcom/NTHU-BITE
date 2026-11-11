# BITE Vision photo guide

How to take photos that train a good model. Part of [SHARED-BITE-VISION](../features/SHARED-BITE-VISION.md).

## Where photos go

```text
.local/vision-data/
  beef-noodle-soup/        one folder per dish, lowercase-with-dashes
    20261112-lunch-anh-01.jpg
    20261112-lunch-anh-02.jpg
  braised-pork-rice/
  ...
```

File name: `<yyyymmdd>-<meal>-<your name>-<nn>.jpg`. The date matters, because the test set
is chosen by day. `.local/` is git-ignored: **never commit photos**.

## What "30 photos per dish" means

**30 photos in total, spread over several meals. Not 30 photos of one bowl.**

If all 30 photos show the same bowl, table and light, the model memorizes *that bowl*
and fails on the next one. We also keep one whole day of photos aside to test the model
honestly; a dish photographed in a single meal cannot be tested.

| | How | Result |
|---|---|---|
| ❌ | 1 meal × 30 photos | Bad: the model learns one bowl |
| ✅ Minimum | 3 meals × 10 photos, on at least 2 different days | Enough for the pitch teaser |
| ⭐ Best | 5–6 meals × 5–6 photos, many days, different people and phones | Much better on new bowls |

Easiest way for three people: **each person eats the dish once and takes 10 photos**.
Three phones are a bonus, because the model gets used to different cameras.

### Workload

10 dishes × 3 meals = **30 photographed meals** for the team. That is about 10 meals per person
in 6 days, or 1–2 meals a day that you were eating anyway.

- Eating together: each person shoots their own dish, plus a friend's if it is on the list.
- Buffet stalls: the display trays count, if nobody is in the frame.
- Other people's food: ask first, and keep faces out.

## One meal: 10 photos in about 1 minute

1. Straight down from above: 2–3 photos, turning the bowl between shots.
2. 45° angle: 3–4 photos, close and far.
3. Low side view: 2 photos.
4. Half-eaten: 1–2 photos.

Do not use burst mode; near-identical shots add nothing.

### What to vary

| Vary | How |
|---|---|
| Angle | Top-down, 45°, low side view |
| Distance | Close (dish fills the frame), medium (bowl + tray), far (some table visible) |
| Rotation | Turn the bowl or plate between shots |
| Light | Canteen light, window light, evening; do not use flash on every shot |
| State | Untouched, half-eaten (a few shots only) |

## Do

- Keep the dish as the main object, mostly in frame.
- Photograph the same dish on **different days and at different stalls**, if it is sold in several places.
- Take ordinary phone photos (JPEG); a 12 MP default is fine.

## Do not

- Faces, hands with rings or tattoos, student ID cards, receipts, phone screens.
- Screenshots or internet images: they are copyrighted and do not match real canteen photos.
- Several different dishes in one photo (for now).
- 15 nearly identical shots in one second: burst mode adds no information.

## "Not food" folder

Also collect about 100 photos in `.local/vision-data/_not_food/`: empty trays, tables, drinks
only, menus, a bag. They teach the model to answer "Not sure".

## Daily check

Run the dataset check after uploading (available once Phase 1 starts):

```bash
.venv/bin/python ml/bite_vision/check_dataset.py .local/vision-data
```

It prints the count per dish, flags duplicates and blurry or very dark photos, and shows which
dishes still need more photos.

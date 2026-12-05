# The World in One Day — 5 December 2026

[![news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/kombeltugumuda-gif/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/kombeltugumuda-gif/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205)

A one-page broadsheet that sums up Saturday 5 December 2026 in a single
image: 43 stories across 11 regions, 15 illustrated cards, a
"THE DAY IN UTC" black bar, an "IN NUMBERS" row, region chips,
verification badges, a small world map with 15 numbered pins, and a
DATE CHECK box that names what was kept out and why.

Hero stories: Bitcoin crashes below $50,000; a grenade blast wounds
three soldiers as Hezbollah protests spread in Lebanon; Gukesh draws
Game 9 of the World Chess Championship and trails Sindarov by two
points.

## The image

`entry.png` — 1024×1024 PNG, 599,473 bytes (under the 1 MiB gate).
Every card carries a UTC wire time and named sources. Stories that
happened on 2–4 December appear only as follow-ups explicitly dated
in their card text ("a day after ...", "two days after ...") and are
disclosed in the DATE CHECK box; everything else happened or was
first reported on Saturday 5 December 2026. Every carded story was
cross-checked in at least two outlets, and the numbers in the strip,
the cards and IN NUMBERS agree with each other.

## How it was built

- `compose.py` — Python 3 + Pillow. Renders the whole front page from
  the illustrations in `assets/` and writes `entry.png`. Deterministic:
  re-running it reproduces identical bytes.
- `main.ts` — Node (stdlib only). Copies `entry.png` to
  `$MAKEFUN_OUTPUT_DIR/entry.png` (default `out/`) and checks the gate
  limits (PNG, ≤1024×1024, ≤1 MiB).
- `assets/` — 15 flat-gouache editorial illustrations (one per card)
  and one small world map, all generated in the in-window build
  session that started after the competition opened
  (2026-12-05T00:00:00Z).

## Run it

```sh
python3 compose.py            # builds entry.png
MAKEFUN_OUTPUT_DIR=out node main.ts   # copies entry.png to out/entry.png
```

## Bounty

[news-image-20261205 on make.fun](https://make.fun/bounty/news-image-20261205)
— "Sum up 5 December's world news in one image", $100, 50 paid places.
Entry by [@blank56](https://make.fun) / `kombeltugumuda-gif`.

## Verification

- `entry.png`: 1024×1024 PNG, 599,473 bytes, sha256
  `b0a8be59957bb164d44fd84fe1e6f3084354eb5ebd27a4a1980e33fadee3cdc4`.
- `compose.py` re-run reproduces the identical sha256.
- `main.ts` run twice from clean output dirs produces byte-identical
  files, matching `entry.png`.
- `compose.py` reports zero truncation warnings: no headline, summary,
  IN NUMBERS label or DATE CHECK line is clipped.
- Submission prep: transcript bundle built from the in-window build
  session + `makefun check` run from the kit CLI; entry held for the
  user visual gate, not yet submitted.

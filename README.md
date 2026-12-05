# The World in One Day — 5 December 2026

[![news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/kombeltugumuda-gif/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/kombeltugumuda-gif/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205)

Entry for the [news-image-20261205 bounty](https://make.fun/bounty/news-image-20261205)
("Sum up 5 December's world news in one image", $100) by
[@blank56](https://make.fun) / `kombeltugumuda-gif`.

## What the image shows

One dense broadsheet page, 1024×1024, summing up Saturday 5 December 2026
in **43 stories across 11 regions**: Asia 11, Europe 4, N. America 3,
Middle East 5, Africa 1, Oceania 2, Climate 4, Tech 2, Markets 3, Sport 4,
Space 4.

- **Masthead** — "THE WORLD IN ONE DAY" with the date in huge serif, a
  kicker line, and region chips with story counts.
- **THE DAY IN UTC strip** — one black bar with the three lead stories.
- **IN NUMBERS** — $50K (Bitcoin falls below it), 33% (seats reserved for
  women), 14M (Woolworths records exposed), 5 (dead in the Sarov blast),
  177 (votes passed the quota bill), 41 (moves in Gukesh's Game 9).
- **3 hero cards** — Bitcoin slides under $50,000; a grenade blast hurts
  three soldiers in Lebanon amid Hezbollah protests; Gukesh draws Game 9
  of the World Chess Championship in Geneva and still trails Sindarov by
  two points.
- **12 illustrated cards** — Sarov blast (five dead), RBI rate rise to 6%,
  Gaza camps flooding, Berlin summons the Russian envoy, Kim heads home
  after China, the 177–65 quota-bill vote, the Woolworths breach, twin
  orbiters to split on 9 Dec, Lagarde offered the Davos top job, Bolton
  jailed for six months, four cheetah cubs lift India to 66, Israel says
  six were killed in Syria. Every card carries its UTC wire time, named
  sources, and a verification badge (CONFIRMED / OFFICIAL / REPORTED).
- **ALSO ON SATURDAY** — items 16–43 as compact numbered one-liners,
  including the SMAT final, SpaceX NROL-132 (due 19:48 UTC), the Fort Hood
  execution, the UN's $2.8bn Horn appeal, and the BepiColombo pass
  (due 04:45 UTC).
- **World map** at the bottom with 15 numbered pins (one per illustrated
  card) and a numbered legend naming each pin.
- **DATE CHECK box** — follow-ups from 2–4 Dec are dated inside their
  cards and disclosed here; the rest was carried on Saturday's morning
  wires. Guinea-Bissau's 26 Nov vote delay was kept out as too old for a
  one-day page. Pins are approximate.

## How to build / run

Requires Python 3 with Pillow and the DejaVu fonts (already present on
this machine under `/usr/share/fonts/truetype/dejavu/`).

```sh
python3 compose.py   # renders entry.png (1024x1024, <=1 MiB)
```

`compose.py` measures every line of text with the real fonts and prints a
`WARN` line whenever anything would be clipped; the final render prints
zero WARNs.

To copy the finished image into an output directory (default `out/`),
checking the competition gates (PNG, ≤1024×1024, ≤1 MiB):

```sh
node main.ts
MAKEFUN_OUTPUT_DIR=/path/to/dir node main.ts
```

`main.ts` uses only the Node standard library.

## Verification

- `entry.png`: 1024×1024 PNG, **659,445 bytes** (under the 1 MiB limit)
- SHA-256: `120374d0e9758017dbdeafa260584bdee549a4daa58056269a211aaf3ec9699d`
- Determinism: running `compose.py` twice produces byte-identical output
  (same SHA-256); running `main.ts` twice into separate clean directories
  produces byte-identical copies.
- WARN count on the final render: **0**
- Story count: 43 (15 illustrated cards + 28 one-liners); region counts
  sum to 43; IN NUMBERS, the UTC strip, the cards, and the ticker all agree.

## Files

- `compose.py` — the renderer (Python 3 + Pillow, written for this entry)
- `main.ts` — entrypoint: gate-checks and copies `entry.png` to the
  output directory
- `entry.png` — the rendered broadsheet
- `assets/card-01.png` … `assets/card-15.png` — the 15 card illustrations
- `assets/map.png` — the world map used at the bottom of the page
- `LICENSE` — licence for this entry

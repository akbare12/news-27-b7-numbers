# The World in One Day — Friday 27 November 2026

[![make.fun](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/akbare12/news-27-b7-numbers/rank.svg)](https://make.fun/bounty/news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/akbare12/news-27-b7-numbers/reward.svg)](https://make.fun/bounty/news-image-20261127)

A one-page newspaper front page summing up Friday 27 November 2026: 36 stories
across 6 regions, drawn in the classic front-page genre — a giant serif date,
a six-number strip, three illustrated heroes side by side, thirteen drawn cards,
a dotted world map with numbered pins, a numbered ALSO list, and a two-part
DATE CHECK box.

## The day's three biggest stories

1. **Russia fires 155 drones at Ukraine overnight** — 83 of them jet-powered
   Shaheds; 110 downed, 27 sites hit, power and rail struck in 9 regions.
2. **The EU summit ends with no deal** — no agreement on the 2028–34 budget
   or the €45bn Ukraine loan after 12+ hours in Brussels.
3. **Zelenskyy to the BBC** — calling Putin a "friend" is like befriending
   Hitler; he also slams late air-defence deliveries.

The supporting tech card covers VS Code 1.148 (released **25 Nov**, labelled
"25 NOV · THIS WEEK"): its Rust-based diff compiled to WebAssembly runs over
2× faster at the median, per Microsoft's early rollout measurements.

## How it is built

- `gen.py` (Pillow, build time only) draws `entry.png` at 1024×1024, with
  asserts that the date title is the largest text on the page, every card
  carries drawn art at least 40% of its height, and the map is dotted tan
  (never a green schematic).
- `main.py` (Python standard library only) copies `entry.png` to
  `$MAKEFUN_OUTPUT_DIR/entry.png` with `shutil.copyfile`, mode 0644.
- No network, no third-party imports in `main.py`, no `mkstemp`, no chmod on
  any directory — the grader runs as an unprivileged user.

## Run it

```sh
python3 gen.py            # renders entry.png (1024x1024, < 1 MiB)
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

## Sources

BBC · AP · Reuters · RNZ · Kyiv Post · OpenChronicle · Brief Daily ·
Microsoft release notes (VS Code 1.148). Every card carries its source and a
confidence badge: C = confirmed (2+ outlets), R = reported (1 outlet),
CL = claim (one side, unverified). Stories from earlier days are kept out of
the front page and listed in the DATE CHECK box instead — including the
25 Nov Trump tariffs, the 25 Nov Houthi Ras Tanura strike, the 24 Nov Huawei
verdict, and the 25 Nov Shenzhou-24 launch — plus a "Not yet" section for the
New Zealand re-election and the COP31 final vote.

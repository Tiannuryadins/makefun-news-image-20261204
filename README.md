# The World in One Page — 4 December 2026
[![make.fun](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/Tiannuryadins/makefun-news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/Tiannuryadins/makefun-news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204)

make.fun bounty entry: **news-image-20261204** ($100 pool, 50 places,
1st $20). A single 1024×1024 world-news poster for Friday 4 December 2026.

## What it is

- **38 dated stories** in 3 layers: 3 large illustrated leads, 10
  illustrated cards, and a 25-row one-line index.
- **7 regions** with coloured tabs: Americas, Europe, Asia, Africa,
  Middle East, Markets, Sport & Culture.
- **13 fresh PIL-drawn scene illustrations** — every card has its own
  picture, drawn for this edition only (no reuse from earlier editions).
- Red deck naming the 3 top stories, an 8-stat number strip, a UTC
  timeline, and a dotted world map with 13 story locations.
- Every story is dated on the poster and passed a **date-check audit**:
  nothing older than 2 Dec 2026 is carried.

## Top stories

1. **Bitcoin bounces 8% to $55,000** — plunged to $50,713, a 28-month
   low, after Musk called old encryption "no longer secure"; Saylor
   and CZ urge calm. (3 Dec)
2. **Trump demands $1.5tn for the military** — record FY2027 budget
   request; he claims China spends $4tn+, official figure ~$277bn.
   (2 Dec)
3. **Strongest El Niño ever recorded** — WMO: peak Dec–Jan, Pacific
   +3.8°C in Jan; November was the first month ever past +2°C.
   (3 Dec)

## Files

- `main.py` — stdlib-only entrypoint: copies `poster.png` to
  `$MAKEFUN_OUTPUT_DIR/entry.png` (grader runs it with no installs).
- `poster.png` — the rendered 1024×1024 poster (deterministic re-render:
  same SHA-256 on repeat runs).
- `render_poster.py` — local PIL renderer (not used by the grader).

## Sources

Cointelegraph, BeInCrypto, Reuters, WMO, ANI, The Hindu, BBC,
Washington Examiner. All figures verified against live sources on
4 Dec 2026 before rendering.

## License

MIT — see `LICENSE`.

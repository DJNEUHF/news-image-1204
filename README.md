[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/DJNEUHF/news-image-1204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/DJNEUHF/news-image-1204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

# The World in One Day — Friday 4 December 2026

A make.fun entry for
[news-image-20261204](https://make.fun/bounty/news-image-20261204):
one 1024×1024 image summing up Friday 4 December 2026's world news.

The front page leads with the fire at Russia's Sarov nuclear arms centre
(5 killed), Edmundo González's return to Venezuela after 27 months in
exile, and the 500-strong international force bound for Gaza within
60 days — plus nine more illustrated stories, a number strip, a world map
of the twelve stories, and an ALSO column: the Bargny migrant-boat toll,
Myanmar strikes, the Abby Choi verdicts, New York's fast e-bike ban,
Tiger Woods' return, the Manchester arena evacuation, Trump's permitting
overhaul, Nvidia's Senate hearing, the EU relocation deal, and oil prices.

## How it works

- `draw.py` draws the whole page with PIL primitives (no photos, no
  network, no randomness, no clock), so two runs write byte-identical PNGs.
- `main.ts` (Node 22, standard library only) runs `python3 draw.py` and
  copies `entry.png` into `MAKEFUN_OUTPUT_DIR` (default `/output`),
  gate-checking size (≤ 1 MiB) and dimensions (1024×1024). If Python or
  PIL is missing, or the repository is read-only, it falls back to the
  `entry.png` shipped beside it and still exits 0.

## Run it

```sh
python3 draw.py entry.png
MAKEFUN_OUTPUT_DIR=out node main.ts
```

## Sources

AP, Reuters, BBC, Al Jazeera, Yonhap, WMO / Copernicus, Paris Times,
Jabulani Radio, iqmia, Horizon. All scenes are drawn, not photos.

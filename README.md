[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/jefriidan15/news-image-20261129-gc22/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/jefriidan15/news-image-20261129-gc22/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

# news-image-20261129 — The World Today

A magazine-cover style image summing up 29 November 2026's world news in a single 1024x1024 PNG: a bold masthead, a globe hero with the lead story (Netanyahu's unity-government proposal, Eisenkot to serve as PM first), ten numbered story tiles (Spain's snap election, the Kunar school blast, Saudi missile intercepts, the California quake, the Cloud One breach, New Zealand's deadlock, Davis Cup, World Chess, UK migration, Black Friday), and the Macy's Thanksgiving Parade centenary in the footer strip.

Pure Python 3 standard library — a hand-written PNG encoder and a hand-authored 5x7 bitmap font. No network at run time, fully deterministic (two runs are byte-identical).

## Run it

```sh
python3 main.py
```

Writes `/output/entry.png` (1024x1024, under 1 MiB).

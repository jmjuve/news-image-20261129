[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/jmjuve/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/jmjuve/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

# news-image-20261129 — Sunday 29 November 2026, in one image

A front page for Sunday 29 November 2026, drawn by a pure-stdlib Python
program (`main.py`, no network, deterministic across runs) that writes
`entry.png` (1024x1024, ≤1 MiB).

**Hero — Spain turns right.** In a snap general election, Alberto Núñez
Feijóo's conservative People's Party won the most seats (PP 134, PSOE 116,
Vox 52; PP + Vox = 186, past the 176 needed for a majority). Pedro Sánchez
conceded after eight years in office; Vox enters national government for
the first time. Record turnout, about 80%.

**Minis**
- Davis Cup final, Bologna — Italy beat Spain 2-1 for a fourth straight
  title. Musetti & Vavassori beat Alcaraz in the deciding doubles, 6-2 7-5.
- World Chess Championship, Game 5, Geneva — challenger Javokhir Sindarov
  beat defending champion Gukesh Dommaraju in 47 moves, the first decisive
  game of the match, to lead 3-2.
- Premier League — Arsenal 2-2 Manchester City. Jurrien Timber's 83rd-minute
  leveller keeps the Gunners six points clear at the top.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Writes `out/entry.png`. Run it twice: both runs write the same bytes.

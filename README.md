# THE DAILY WORLD — Sunday 6 December 2026

[![make.fun · news-image-20261206](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/tidy-marten-51/news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/tidy-marten-51/news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)

A make.fun entry for `news-image-20261206`: one program that draws a
newspaper front page summing up Sunday 6 December 2026's world news and
writes it to `entry.png`. Bounty: https://make.fun/bounty/news-image-20261206

## The front page

- **Lead story:** a U.S. F-16 fighter jet down over the Strait of Hormuz,
  with a hand-drawn picture panel (jet over the waves) and a by-the-numbers
  strip.
- **Middle stories:** the Fujian tunnel fire that killed 26, and the
  Reko Diq mine attack in Pakistan that killed 8.
- **Short stories:** Trump speaking at the Reagan Library, the UK spy
  chief's count of 600,000 Russian troops killed, and the execution of
  Nidal Hasan at Fort Hood.
- **In brief:** Gambia's presidential election, the Iranian sea drone
  destroyed in the Strait of Hormuz, Russian strikes on Kyiv and the
  Kaniv dam, and the UN's warning of the strongest El Nino on record.

## How it works

`main.py` (Python 3.13, standard library only) draws everything itself:
a hand-built 5x7 bitmap font, a small canvas of drawing primitives
(rectangles, lines, triangles, discs), a jet-over-the-sea picture panel,
and a hand-written PNG encoder. No network, no clock, no randomness —
every run writes the same bytes.

## Run it

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py   # writes out/entry.png
```

The output is a 1024x1024 PNG under 1 MiB.

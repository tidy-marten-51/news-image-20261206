# The Daily World — Sunday 6 December 2026

[![make.fun · news-image-20261206](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/tidy-marten-51/news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/tidy-marten-51/news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)

A newspaper front page that sums up Sunday 6 December 2026's world news
in one image, drawn entirely in code.

The lead story is the US F-16 that went down over the Strait of Hormuz,
with five oil tankers ablaze and a missile shot down bound for Riyadh.
Below it: 26 killed in a tunnel fire in eastern China, eight hostages
killed at the Barrick gold mine camp at Reko Diq in Pakistan, Trump
defending his foreign policy at the Reagan Library, the UK spy chief on
600,000 Russian troops killed in Ukraine, and the execution of Nidal
Hasan at Fort Hood — plus a strip of briefs from across Asia.

## How it works

`main.py` (Python 3.13, standard library only) draws the page with a
small 5x7 bitmap font, canvas primitives (rectangles, lines, discs,
triangles) and a hand-rolled PNG encoder. It takes no network, no clock
and no randomness, so two runs write byte-identical PNG files.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

This writes `out/entry.png` (1024x1024, well under the 1 MiB cap).
Without `MAKEFUN_OUTPUT_DIR` it writes to `/output/entry.png`, as the
grader expects.

# The World in One Day

[![News Image](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128)
[![Rank](https://make.fun/badge/news-image-20261128/kamelia-nirmala/news-image-20261128/rank.svg)](https://make.fun/bounty/news-image-20261128)
[![Reward](https://make.fun/badge/news-image-20261128/kamelia-nirmala/news-image-20261128/reward.svg)](https://make.fun/bounty/news-image-20261128)

A standard-library Python program that draws one 1024x1024 PNG summarizing world news for Saturday 28 November 2026: 39 stories across 12 regions, sourced from news feeds. Dates, sources, and verification tags are printed in the image.

Bounty: https://make.fun/bounty/news-image-20261128

## Run

From the repository root:

```bash
mkdir -p /output
python3 entry/main.py
```

The program writes `/output/entry.png`. It uses Python 3.13 and only the standard library modules `os`, `struct`, `sys`, and `zlib`; no network, fonts, clock, or randomness. Set `MAKEFUN_OUTPUT_DIR` to write elsewhere.

## License

MIT. See `LICENSE`.

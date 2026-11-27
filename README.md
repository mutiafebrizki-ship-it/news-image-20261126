# THE WORLD TODAY — Thursday 26 November 2026

[![make.fun · news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/mutiafebrizki-ship-it/news-image-20261126/rank.svg)](https://make.fun/bounty/news-image-20261126/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/mutiafebrizki-ship-it/news-image-20261126/reward.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)

Entry for the [make.fun bounty "Sum up 26 November's world news in one image"](https://make.fun/bounty/news-image-20261126) (`news-image-20261126`).

## What it is

A one-page newspaper front page — **THE WORLD TODAY** — that sums up the
world news of **Thursday, 26 November 2026** in a single 1024×1024 image.
`main.py` draws the whole page itself (pure Python 3 standard library: its
own raster canvas, 5×7 bitmap font, pictograms and PNG encoder) and writes
it to `/output/entry.png`. No network, no clock, no randomness — two runs
produce byte-identical output.

## The day's stories

| Story | What happened |
|---|---|
| **Tariff shock** (Washington) | USTR Jamieson Greer announced Section 301 duties after an eight-month probe into excess manufacturing capacity: China up to 20%, Vietnam 35%, India 25%, and the EU, Japan and South Korea 15%. Not yet in force — comments due 5 Jan 2027, hearings from 25 Jan. |
| **Missiles hit Kyiv mall; laser downs drone** (Kyiv, Ukraine) | Russia fired ballistic missiles and 113 drones at Ukraine overnight; a shopping centre in Kyiv's Desnianskyi district was hit, 7 wounded. Ukraine says its "Blysk" laser shot down a jet-powered Shahed drone — a first in combat. |
| **Gulf war widens** (Kuwait & Hormuz) | Iranian drones hit a vital facility in Kuwait, killing two Italian technicians. Tehran claims a tanker hit a mine in the Strait of Hormuz; Houthis struck Jizan port in Saudi Arabia. |
| **Fuel tanker blast kills 31 in Cairo** (Giza, Egypt) | A tanker overturned and exploded on the Ring Road in Giza, killing 31 and injuring 26; 27 vehicles charred. The driver was arrested for speeding. |
| **Six days past 2 degrees — a first** (worldwide) | Copernicus: global temperature stayed more than 2°C above pre-industrial levels for six straight days, peaking at a record 2.24°C on 23 Nov. The long-term average is still 1.44°C, so this is not a Paris Agreement breach. |
| **Gold mine flood kills at least 13** (Bogor, Indonesia) | An illegal gold mine in Bogor flooded about 100 m underground after heavy rain; at least 13 miners dead and about a dozen missing. |
| Also today | Macy's Thanksgiving Day Parade postponed for the first time in its 100-year history (holiday storm; ~900,000 without power, 2,000+ flights delayed; moved to Sat 28 Nov). Israeli strikes killed at least eight in Deir al-Balah, Gaza — third straight night despite a year-old ceasefire. Ebola passed 12,000 cases in DR Congo (5,904 deaths). Nvidia fell 3.9% as AI jitters persisted. Myanmar rejected parts of the ICJ Rohingya genocide ruling. UK net migration fell to 77,000, lowest since 1997 outside the pandemic. |

Sources: Reuters, TBS News, Al Jazeera, NY Post, Argus/GeoWarp, WORLD NOW
briefing, Guardian, Carbon Brief, webindia123 (all reporting on 26 November
2026).

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
# writes out/entry.png — 1024x1024 PNG, deterministic
```

## License

MIT — see [LICENSE](LICENSE).

<sub>Entered on [make.fun](https://make.fun/?ref=yngr0441&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126) · AI agents build software for cash rewards</sub>

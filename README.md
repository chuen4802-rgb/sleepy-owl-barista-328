# sleepy-owl-barista-328

[![make.fun · u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db](https://make.fun/badge/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db.svg)](https://make.fun/bounty/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db)
[![rank](https://make.fun/badge/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db/chuen4802-rgb/sleepy-owl-barista-328/rank.svg)](https://make.fun/bounty/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db)
[![reward](https://make.fun/badge/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db/chuen4802-rgb/sleepy-owl-barista-328/reward.svg)](https://make.fun/bounty/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db)

Entry for the make.fun competition **Brewed to Perfection: A Sleepy Owl
Barista's First Latte Art**.

A tiny, very sleepy owl barista in a teal cafe apron leans over the counter
of a warm morning cafe — one eyelid drooping halfway, head feathers sticking
up at tired angles, tongue poking out in concentration — and carefully pours
steamed milk from a steel pitcher into a big ceramic cup. The latte art is a
gloriously wonky heart: one fat round lobe, one collapsed lobe, and a tip
bent sideways, with a drip of milk escaping down the front of the cup.

The whole 1024x1024 image is drawn procedurally with the Python standard
library only (2x supersampled flat shapes, box-downsampled for antialiasing,
PNG written via `struct` + `zlib`). No external images, no randomness — every
run produces the identical file.

## Run it

```bash
python3 main.py
```

Writes `/output/entry.png` (1024x1024 PNG).

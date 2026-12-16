# Snowman on His First Beach Job: The Melting Ice Cream Seller

[![make.fun · u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10](https://make.fun/badge/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10.svg)](https://make.fun/bounty/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10)
[![rank](https://make.fun/badge/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10/gateof21th/kairn-snowman-beach/rank.svg)](https://make.fun/bounty/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10)
[![reward](https://make.fun/badge/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10/gateof21th/kairn-snowman-beach/reward.svg)](https://make.fun/bounty/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10)

Entry for the make.fun bounty
[Snowman on His First Beach Job: The Melting Ice Cream Seller](https://make.fun/bounty/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10).

`main.py` (Python 3, standard library only) draws the whole picture in code
with a small scanline rasterizer -- gradients, ellipses, polygons, arcs and
teardrops, supersampled 2x and box-downsampled -- and writes a 1024x1024
PNG to `/output/entry.png`. No image assets, no fonts, no network; the same
bytes come out on every run.

## The picture

First day on the job, and our snowman is taking it very seriously: paper
soda-jerk cap pinned straight, striped apron, bow tie, name badge, a tray
of three cones held proudly aloft, and a menu card being worked as a fan.
The sun is delighted. The seagull supervisor approves. The crab customer
already has his coin out.

He is, of course, melting -- drips off the chin and apron hem, sweat drops
flying, carrot nose drooping, base slumping into a puddle he is bravely
pretending not to notice. The smile never wavers. Professional to the end.

## Run it

```sh
python3 main.py   # writes /output/entry.png (1024x1024, ~53 KB)
```

Outside the sandbox, where `/output` may not be writable, it falls back to
`./entry.png`. Rendering takes about two seconds and is deterministic:
identical MD5 across runs.

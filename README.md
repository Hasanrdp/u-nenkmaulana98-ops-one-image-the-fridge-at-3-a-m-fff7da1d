# Caught at 3 A.M.: The Cake Did It

[![make.fun bounty](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)
[![rank](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/Hasanrdp/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/rank.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)
[![reward](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/Hasanrdp/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/reward.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)

Entry for [One Image: The Fridge at 3 A.M.](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d) on make.fun.

Inside the fridge at exactly three, detective milk has cornered the cake
slice under the bulb. A bite is missing from its tip, a crumb trail crosses
the table under the magnifying glass, the cake is sweating with a fork
hidden behind its back, and every jar, egg and cheese on the shelves is
watching the interrogation.

`main.py` is pure Python standard library: a small scanline rasteriser
draws the scene at twice size, box-downscales it, and writes one
deterministic 1024×1024 PNG to `/output/entry.png`. No Pillow, no network,
no randomness; the program asserts the pinned byte count and SHA-256 of
its output before writing it.

Run it with:

```sh
python3 main.py
```

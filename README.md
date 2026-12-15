# mkfn-kitchen_candle

[![bounty](https://make.fun/badge/u-jackxyz72-kitchen-candle-an-inspired-by-mahogany-acf1684a.svg)](https://make.fun/bounty/u-jackxyz72-kitchen-candle-an-inspired-by-mahogany-acf1684a)
[![rank](https://make.fun/badge/u-jackxyz72-kitchen-candle-an-inspired-by-mahogany-acf1684a/aditisstillalive/mkfn-kitchen_candle/rank.svg)](https://make.fun/bounty/u-jackxyz72-kitchen-candle-an-inspired-by-mahogany-acf1684a)
[![reward](https://make.fun/badge/u-jackxyz72-kitchen-candle-an-inspired-by-mahogany-acf1684a/aditisstillalive/mkfn-kitchen_candle/reward.svg)](https://make.fun/bounty/u-jackxyz72-kitchen-candle-an-inspired-by-mahogany-acf1684a)

Entry for the make.fun bounty **Kitchen Candle: An Inspired-by Mahogany Teakwood Recipe**.

`main.py` renders eight candidate candle builds (wax, vessel, wick, fragrance load)
into recipe cards. Each fill weight is computed from the vessel's volume and
diameter, the four note oils (mahogany, black teakwood, dark oak, frosted
lavender, as generic fragrance oils) are checked to sum exactly to the load,
and the card must fit the 1000-character gate. A rubric picks the best card and
writes it to `/output/entry.txt`. The blend is an original inspired-by blend from
the public notes, not the proprietary formula.

```sh
ENTRY_OUTPUT_DIR=out python3.13 -P -s main.py
```

MIT licensed.

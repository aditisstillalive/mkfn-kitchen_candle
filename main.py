"""Kitchen Candle: inspired-by Mahogany Teakwood recipe card builder.

Eight candidate builds (wax, vessel, wick, load) are rendered into recipe
cards. Each build's fill weight comes from the vessel's geometry, the four
note oils must sum exactly to the stated fragrance load, and the card must fit
the 1000-character gate. The rubric then picks the card a first-timer can pour.
"""
import math
import os
import sys

CAP = 1000
LIQUID_DENSITY = 0.86  # g/ml, melted soy/coconut container wax

# Public notes only, as generic candle-safe fragrance oils; shares of the blend.
NOTES = [("rich mahogany", 0.36), ("black teakwood", 0.28), ("dark oak", 0.22), ("frosted lavender", 0.14)]

# name, wax, max load, load, vessel label, brim ml, inner diameter cm, wick, melt C, pour C, cure days
BUILDS = [
    ("soy tumbler", "464 soy wax", 0.10, 0.08, "260 ml candle-safe glass jar", 260, 7.5, "ECO 10", 85, 57, 14),
    ("coco tin", "coconut-soy wax", 0.12, 0.10, "170 ml tin", 170, 7.0, "CD 8", 82, 60, 10),
    ("travel tin", "464 soy wax", 0.10, 0.08, "120 ml tin", 120, 6.0, "ECO 4", 85, 57, 14),
    ("wood wick", "464 soy wax", 0.10, 0.08, "260 ml glass", 260, 7.5, "wood 0.03 in x 0.5 in", 85, 57, 14),
    ("bowl", "464 soy wax", 0.10, 0.08, "500 ml bowl", 500, 10.0, "2 x ECO 6", 85, 57, 14),
    ("high load", "464 soy wax", 0.10, 0.10, "260 ml tumbler", 260, 7.5, "ECO 10", 85, 57, 14),
    ("paraffin", "paraffin-soy blend", 0.12, 0.10, "260 ml jar", 260, 7.5, "CD 10", 80, 65, 7),
    ("beeswax", "beeswax-soy 1:3", 0.08, 0.05, "260 ml jar", 260, 7.5, "CD 12", 80, 65, 7),
]

HEADROOM_CM = 1.0

# Wick series rated for a container's inner diameter (cm), container soy.
WICK_FOR_DIAMETER = {"ECO 4": (5.0, 6.4), "ECO 6": (6.0, 7.0), "ECO 10": (7.0, 8.0),
                     "CD 8": (6.4, 7.6), "CD 10": (7.0, 8.3), "CD 12": (7.6, 8.9)}


def fill_grams(brim_ml, diameter_cm):
    area = math.pi * (diameter_cm / 2) ** 2
    return (brim_ml - area * HEADROOM_CM) * LIQUID_DENSITY


def exact_wax(total, load):
    """Whole-gram wax weight, nearest the vessel's fill, whose oil at `load` is whole grams."""
    target = total / (1 + load)
    exact = [w for w in range(int(target * 0.85), int(target * 1.15) + 1)
             if abs(w * load - round(w * load)) < 1e-9]
    return min(exact, key=lambda w: abs(w - target))


def wick_fits(wick, dia):
    lo, hi = WICK_FOR_DIAMETER.get(wick, (0, 0))
    return lo <= dia <= hi


def f(c):
    return round(c * 9 / 5 + 32)


def split(total_fo):
    """Whole-gram note amounts that sum exactly to total_fo."""
    grams = [round(total_fo * share) for _n, share in NOTES]
    grams[0] += total_fo - sum(grams)
    return grams


def render(b):
    name, wax_kind, max_load, load, vessel, brim, dia, wick, melt, pour, cure = b
    wax = exact_wax(fill_grams(brim, dia), load)
    fo = round(wax * load)
    grams = split(fo)
    if sum(grams) != fo or abs(fo - wax * load) > 1e-9:
        raise ValueError(f"{name}: oils do not add up to the load")
    pour_g = wax + fo
    # The pour must really reach ~1 cm below the rim (within 3 mm).
    gap_cm = (brim - pour_g / LIQUID_DENSITY) / (math.pi * (dia / 2) ** 2)
    if abs(gap_cm - HEADROOM_CM) > 0.3:
        raise ValueError(f"{name}: pour leaves {gap_cm:.2f} cm, not {HEADROOM_CM} cm")
    woods = round(100 * sum(grams[:-1]) / fo)
    blend = ", ".join(f"{n} {g} g" for (n, _s), g in zip(NOTES, grams))
    card = (
        f"Mahogany Teakwood-inspired kitchen candle: {pour_g} g, one {vessel} ({dia:g} cm inside)\n"
        f"An original blend of generic fragrance oils from the public notes; not the brand's formula.\n"
        f"Weigh: {wax} g {wax_kind} + {fo} g oil ({load:.0%} of wax) = {blend}. "
        f"Woods carry {woods}%, so lavender stays a cool top note.\n"
        f"Wick: {wick}, pre-tabbed, sized for {dia:g} cm. Tools: scale, thermometer, pouring jug, pan.\n"
        f"1. Stick the wick tab (wick sticker) to the centre of a clean, dry jar.\n"
        f"2. Melt the wax in the jug over simmering water to {melt} C ({f(melt)} F).\n"
        f"3. Off the heat, add all {fo} g oil; stir slowly 2 min.\n"
        f"4. Cool to {pour} C ({f(pour)} F); pour slowly to 1 cm below the rim; hold the wick upright with a peg over a skewer.\n"
        f"5. Set 24 h untouched; trim the wick to 6 mm.\n"
        f"6. Cure lidded {cure} days. First burn 3 h, until the melt pool reaches the glass.\n"
        f"Safety: stop burning when 13 mm of wax is left; below that the glass base overheats and can crack."
    )
    return card, (wax, fo, load, max_load)


def score(b, card, numbers):
    _wax, _fo, load, max_load = numbers
    s = 0
    s += 3 if len(card) <= CAP else -99
    s += 2 if wick_fits(b[7], b[6]) else -5      # wick must match the vessel diameter
    s += 2 if load <= max_load - 0.02 else 0    # headroom below the wax's oil limit
    s += 2 if "soy" in b[1] and "blend" not in b[1] else 0  # forgiving for beginners
    s += 1 if b[0] in ("soy tumbler", "coco tin") else 0     # single wick, kitchen jar
    return s


def main():
    cards = []
    for b in BUILDS:
        try:
            card, numbers = render(b)
        except ValueError as err:
            print(f"skipped {err}", file=sys.stderr)
            continue
        cards.append((score(b, card, numbers), -BUILDS.index(b), card))
    best = max(cards)[2]
    out_dir = os.environ.get("ENTRY_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.txt"), "w", encoding="utf-8") as f:
        f.write(best)
    print(f"{len(best)} chars\n{best}", file=sys.stderr)


if __name__ == "__main__":
    main()

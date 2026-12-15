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
NOTES = [("mahogany", 0.36), ("black teakwood", 0.28), ("dark oak", 0.22), ("frosted lavender", 0.14)]

# name, wax, max load, load, vessel label, brim ml, inner diameter cm, wick, melt C, pour C, cure days
BUILDS = [
    ("soy tumbler", "464 soy wax", 0.10, 0.08, "260 ml straight glass tumbler", 260, 7.5, "ECO 10", 85, 57, 14),
    ("coco tin", "coconut-soy wax", 0.12, 0.10, "170 ml tin", 170, 7.0, "CD 8", 82, 60, 10),
    ("travel tin", "464 soy wax", 0.10, 0.08, "120 ml tin", 120, 6.0, "ECO 4", 85, 57, 14),
    ("wood wick", "464 soy wax", 0.10, 0.08, "260 ml glass", 260, 7.5, "wood 0.03 in x 0.5 in", 85, 57, 14),
    ("bowl", "464 soy wax", 0.10, 0.08, "500 ml bowl", 500, 10.0, "2 x ECO 6", 85, 57, 14),
    ("high load", "464 soy wax", 0.10, 0.10, "260 ml tumbler", 260, 7.5, "ECO 10", 85, 57, 14),
    ("paraffin", "paraffin-soy blend", 0.12, 0.09, "260 ml jar", 260, 7.5, "CD 10", 80, 65, 7),
    ("beeswax", "beeswax-soy 1:3", 0.08, 0.06, "260 ml jar", 260, 7.5, "CD 12", 80, 65, 7),
]

HEADROOM_CM = 1.0


def fill_grams(brim_ml, diameter_cm):
    area = math.pi * (diameter_cm / 2) ** 2
    return (brim_ml - area * HEADROOM_CM) * LIQUID_DENSITY


def split(total_fo):
    """Whole-gram note amounts that sum exactly to total_fo."""
    grams = [round(total_fo * share) for _n, share in NOTES]
    grams[0] += total_fo - sum(grams)
    return grams


def render(b):
    name, wax_kind, max_load, load, vessel, brim, dia, wick, melt, pour, cure = b
    total = fill_grams(brim, dia)
    wax = round(total / (1 + load) / 5) * 5
    fo = round(wax * load)
    grams = split(fo)
    assert sum(grams) == fo
    blend = ", ".join(f"{n} {g} g" for (n, _s), g in zip(NOTES, grams))
    return (
        f"Mahogany Teakwood-inspired candle ({vessel}, {dia:g} cm wide)\n"
        f"Original blend from the public notes, not the brand formula.\n"
        f"You need: {wax} g {wax_kind}; {fo} g fragrance oil ({fo / wax:.0%} load): {blend}; "
        f"{wick} wick; scale, thermometer, pouring jug, pan.\n"
        f"1. Stick the wick to the jar's centre.\n"
        f"2. Melt the wax in the jug over simmering water to {melt} C.\n"
        f"3. Off heat, add the oils, stir gently 2 min.\n"
        f"4. Cool to {pour} C, pour slowly to 1 cm below the rim; clip the wick upright.\n"
        f"5. Set 24 h, trim wick to 6 mm, cure lidded {cure} days.\n"
        f"Safety: never leave it burning unattended; stop when 13 mm of wax is left."
    ), (wax, fo, load, max_load)


def score(b, card, numbers):
    _wax, _fo, load, max_load = numbers
    s = 0
    s += 3 if len(card) <= CAP else -99
    s += 2 if load <= max_load - 0.02 else 0    # headroom below the wax's oil limit
    s += 2 if "soy" in b[1] and "blend" not in b[1] else 0  # forgiving for beginners
    s += 1 if b[0] in ("soy tumbler", "coco tin") else 0     # single wick, kitchen jar
    return s


def main():
    cards = []
    for b in BUILDS:
        card, numbers = render(b)
        cards.append((score(b, card, numbers), -BUILDS.index(b), card))
    best = max(cards)[2]
    out_dir = os.environ.get("ENTRY_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.txt"), "w", encoding="utf-8") as f:
        f.write(best)
    print(f"{len(best)} chars\n{best}", file=sys.stderr)


if __name__ == "__main__":
    main()

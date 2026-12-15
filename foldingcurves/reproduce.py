"""Reproduce the revised manuscript's seven example calculations as JSON.

Run from the repository root: python -m foldingcurves.reproduce --depth 5
"""

import argparse
import json
import math

from .analysis import (COUNTING_CLASSES, critical_components_comparable,
                       reachable_vertices, rooted_path_counts, spectral_radius)
from .squaregrid import FoldingSequence, MIDGRID_ALPHABET, end_squaregrid_word

# Figure dragon, Figure symmetric five-fold, and Table "Five generating words".
EXAMPLES = {
    "dragon": "+",
    "symmetric-five": "++--",
    "I": "++--+-+---+-++-++-+---++",
    "II": "+---++-+++--+--",
    "III": "++--+---++-++--",
    "IV": "+-+---++",
    "V": "+---+++-",
}


def reproduce(name, depth=5):
    """Return computed data; measure labels invoke the manuscript's theorem."""
    signs = EXAMPLES[name]
    fold = FoldingSequence(signs)
    x, y = end_squaregrid_word(fold.folding_morphism("A"))
    c = math.hypot(x, y)
    six = fold.boundary_six_type_matrix()
    quotient = fold.boundary_counting_matrix()
    counts = rooted_path_counts(quotient, depth)
    radii = [spectral_radius(quotient, r) for r in (0, 1, None)]
    return {
        "example": name,
        "signs": signs,
        "endpoint": [x, y],
        "expansion": c,
        "six_type_order": list(MIDGRID_ALPHABET),
        "rules": fold.boundary_rules(),
        "B6": six.tolist(),
        "counting_order": list(COUNTING_CLASSES),
        "M": quotient.tolist(),
        "depth": depth,
        "path_counts": dict(zip(COUNTING_CLASSES, counts)),
        "reachable": {
            COUNTING_CLASSES[r]: [COUNTING_CLASSES[v]
                                  for v in reachable_vertices(quotient, r)]
            for r in (0, 1)
        },
        "radii": dict(zip(("A", "B", "boundary"), radii)),
        "dimensions": dict(zip(("A", "B", "boundary"),
                               (math.log(r, c) for r in radii))),
        "critical_measure": {
            label: "infinite" if critical_components_comparable(quotient, r)
            else "finite positive"
            for label, r in zip(("A", "B", "boundary"), (0, 1, None))
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--example", choices=EXAMPLES, help="default: all examples")
    parser.add_argument("--depth", type=int, default=5)
    args = parser.parse_args()
    if args.depth < 0:
        parser.error("--depth must be nonnegative")
    names = [args.example] if args.example else EXAMPLES
    print(json.dumps([reproduce(name, args.depth) for name in names], indent=2))


if __name__ == "__main__":
    main()

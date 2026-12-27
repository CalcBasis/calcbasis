"""Numbers for the note how-far-off-are-the-friction-factor-formulas: the explicit formulas of mechanical/P-303
against the Colebrook equation, over the turbulent part of the Moody chart. Prints what the note quotes.

Run from the repository root: uv run python site/scripts/note_friction_formulas.py
"""

from __future__ import annotations

import math

from calcbasis_mechanical.piping.p303_friction_factor import TURBULENT, colebrook

EXPLICIT = [name for name in TURBULENT if name != "colebrook"]


def spaced(low: float, high: float, count: int) -> list[float]:
    """count values from low to high, evenly spaced on a logarithmic scale."""
    return [low * (high / low) ** (i / (count - 1)) for i in range(count)]


def scan(title: str, reynolds: list[float], roughness: list[float]) -> None:
    print(f"\n{title}: {len(reynolds) * len(roughness)} points")
    points = [(re, rr, colebrook(re, rr)) for re in reynolds for rr in roughness]
    for name in EXPLICIT:
        errors = [(100 * (TURBULENT[name](re, rr) / f - 1), re, rr) for re, rr, f in points]
        low, high = min(errors), max(errors)
        sizes = sorted(abs(e[0]) for e in errors)
        print(
            f"  {name:12} {low[0]:+.3f} % (Re {low[1]:.3g}, e/d {low[2]:.2g}) to {high[0]:+.3f} % "
            f"(Re {high[1]:.3g}, e/d {high[2]:.2g}); median size {sizes[len(sizes) // 2]:.2f} %, "
            f"above 1 % at {100 * sum(s > 1 for s in sizes) / len(sizes):.0f} % of the points"
        )


def repeats(reynolds: list[float], roughness: list[float]) -> None:
    """Largest error after putting 1/sqrt(f) back into the Colebrook equation, starting from Haaland."""
    worst = [0.0] * 5
    for re in reynolds:
        for rr in roughness:
            exact, x = colebrook(re, rr), TURBULENT["haaland"](re, rr) ** -0.5
            for i in range(len(worst)):
                worst[i] = max(worst[i], 100 * abs(x**-2 / exact - 1))
                x = -2 * math.log10(rr / 3.7 + 2.51 * x / re)
    print("\nHaaland, then repeats of Colebrook, largest error: " + ", ".join(f"{w:.2g} %" for w in worst))


if __name__ == "__main__":
    all_re, all_rr = spaced(4000, 1e8, 221), spaced(1e-6, 0.05, 189)
    scan("Re 4000 to 1e8, e/d 1e-6 to 0.05", all_re, all_rr)
    scan(
        "Range stated for Swamee-Jain, Re 5000 to 1e8, e/d 1e-6 to 0.01",
        spaced(5000, 1e8, 216),
        spaced(1e-6, 0.01, 161),
    )
    scan("Smooth pipe, Re 4000 to 1e8", spaced(4000, 1e8, 441), [0.0])
    repeats(all_re, all_rr)
    print("\nBelow the turbulent range, Re 1000, smooth: 64/Re = 0.064")
    for name in EXPLICIT:
        print(f"  {name:12} {TURBULENT[name](1000, 0.0):.4f}")

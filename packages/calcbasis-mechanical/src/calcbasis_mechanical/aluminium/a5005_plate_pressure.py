"""mechanical/A-5005 — flat plates under pressure (mechanics)."""

from __future__ import annotations

from math import pi

from calcbasis import Calculation, Output, Source, register

from ._en1999 import EPS, bad, choice, load, outside, passes, positive

CALC_ID = "mechanical/A-5005"


def _formula(v, ctx):
    long, short = v["long_side"], v["short_side"]
    if short > long * (1.0 + EPS):
        raise bad("The short side is longer than the long side.", "Swap the two sides.")
    young, nu, thick = v["youngs_modulus"], v["poisson_ratio"], v["thickness"]
    load_ = v["pressure"] / 1.0e3
    stiff = young * thick**3 / (12.0 * (1.0 - nu**2))
    sag = along = across = 0.0
    for m in range(1, 80, 2):
        for n in range(1, 80, 2):
            term = (-1.0) ** ((m + n) // 2 - 1) / (m * n * ((m / long) ** 2 + (n / short) ** 2) ** 2)
            sag += term
            along += term * ((m / long) ** 2 + nu * (n / short) ** 2)
            across += term * ((n / short) ** 2 + nu * (m / long) ** 2)
    sag *= 16.0 * load_ / (pi**6 * stiff)
    bend_long, bend_short = (6.0 * 16.0 * load_ * s / pi**4 / thick**2 for s in (along, across))
    number = load_ * short**4 / (young * thick**4)
    if number > 400.0:
        raise outside(CALC_ID, "the plate is too thin for this load and method.", "Use a thicker plate or add ribs.")
    out = {"small_deflection": sag, "load_number": number, "small_stress": bend_short}
    pull_long = pull_short = 0.0
    if long / short <= 2.0 * (1.0 + EPS):
        a, b = 1.0 / long**2, 1.0 / short**2
        held_long = held_short = 0.0
        if v["edges"] == "held":
            held_long = young / (1.0 - nu**2) * pi**2 / 8.0 * (a + nu * b)
            held_short = young / (1.0 - nu**2) * pi**2 / 8.0 * (b + nu * a)
        membrane = young * thick * pi**4 / 16.0 * (a**2 + b**2) + thick * pi**2 * (held_long * a + held_short * b)
        share = membrane / (stiff * pi**4 * (a + b) ** 2)
        low, high = 0.0, sag
        for _ in range(100):
            middle = 0.5 * (low + high)
            if middle + share * middle**3 < sag:
                low = middle
            else:
                high = middle
        reduced = high / sag if sag > 0.0 else 1.0
        sag = high
        bend_long, bend_short = bend_long * reduced, bend_short * reduced
        pull_long = (pi**2 * young / 8.0 * a + held_long) * sag**2
        pull_short = (pi**2 * young / 8.0 * b + held_short) * sag**2
    elif sag > 0.5 * thick:
        ctx.warn(
            "membrane_ignored",
            "For plates longer than twice their width only bending is counted. The real deflection is smaller.",
        )
    out |= {
        "deflection": sag,
        "stress": bend_short + pull_short,
        "stress_long": bend_long + pull_long,
        "membrane_stress": pull_short,
    }
    uses = []
    if v["design_strength"] is not None:
        uses.append(max(out["stress"], out["stress_long"]) / v["design_strength"])
    if v["deflection_limit"] is not None:
        uses.append(sag / v["deflection_limit"])
    if uses:
        out["utilization"] = max(uses)
        passes(ctx, out["utilization"], "The plate")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Flat aluminium plate under even pressure, small and large deflection",
        version="1.0.0",
        summary=(
            "Deflection and stresses at the centre of a rectangular aluminium plate with hinged edges under "
            "even pressure, with the help of membrane action when it deflects more than about half its "
            "thickness."
        ),
        keywords=(
            "aluminium plate uniform pressure deflection stress",
            "large deflection thin plate membrane stress",
            "aluminum sheet panel wind pressure rectangular",
            "铝板 均布荷载 挠度 应力",
            "铝合金板 大挠度 薄膜应力",
        ),
        inputs=(
            positive("long_side", "Longer side between supports.", "mm", "a"),
            positive("short_side", "Shorter side between supports.", "mm", "b"),
            positive("thickness", "Thickness of the plate.", "mm", "t"),
            load("pressure", "Even pressure or suction.", "kPa", "p"),
            choice(
                "edges",
                (
                    "sliding if the supports can move in the plane of the plate but stay straight, held if they "
                    "cannot move."
                ),
                "sliding",
                "held",
                default="sliding",
                default_reason="Larger deflection; few frames can hold the pull of a plate.",
            ),
            positive(
                "design_strength", "Strength for the check of the stress at the centre.", "MPa", "f", required=False
            ),
            positive("deflection_limit", "Deflection limit.", "mm", "w_lim", required=False),
            positive(
                "youngs_modulus",
                "Elastic modulus of the aluminium.",
                "MPa",
                "E",
                default=70000.0,
                default_reason="Value of GB 50429 and EN 1999-1-1 for all wrought alloys.",
            ),
            positive(
                "poisson_ratio",
                "Poisson ratio.",
                "1",
                "ν",
                hard_max=0.49,
                default=0.3,
                default_reason="Value of GB 50429 and EN 1999-1-1.",
            ),
        ),
        outputs=(
            Output("deflection", "Deflection at the centre.", "mm", "w"),
            Output("stress", "Stress on the surface across the short side.", "MPa", "σ_b"),
            Output("stress_long", "Stress on the surface along the long side.", "MPa", "σ_a"),
            Output("membrane_stress", "Part of σ_b that is even through the thickness.", "MPa", "σ_m"),
            Output("small_deflection", "Deflection by bending alone.", "mm", "w_0"),
            Output("small_stress", "Stress by bending alone.", "MPa", "σ_0"),
            Output("load_number", "Load number of the plate.", "1", "Q"),
            Output("utilization", "Largest utilization; at most 1.", "1", "U"),
        ),
        formulas=(
            "D = E·t³/(12·(1 − ν²)), Q = p·b⁴/(E·t⁴) ≤ 400",
            "w_0 = 16·p/(π⁶·D)·Σ Σ ±1/(m·n·(m²/a² + n²/b²)²), m and n odd",
            "w + β·w³ = w_0; β = 0 if a > 2·b",
            "β = (E·t·(1/a⁴ + 1/b⁴)/16 + t·(H_a/a² + H_b/b²)/π²)/(D·(1/a² + 1/b²)²)",
            "H_a = π²·E·(1/a² + ν/b²)/(8·(1 − ν²)), H_b likewise with a and b swapped; 0 if sliding",
            "σ_m = (π²·E/(8·b²) + H_b)·w²",
            "σ_b = σ_0·w/w_0 + σ_m, σ_a likewise",
            "U = max(σ_b/f, σ_a/f, w/w_lim)",
        ),
        assumptions=(
            "All four edges are hinged and stay flat.",
            "The membrane part uses one half wave in each direction.",
        ),
        limitations=(
            (
                "Compared with a solution with 16 terms, w lies between 1 % below and 17 % above for a ≤ 2·b "
                "and Q ≤ 400, and the stresses at the centre are too high: mostly by up to 70 %, along the long "
                "side at a = 2·b by up to 100 %."
            ),
            (
                "At large deflection the stress near the corners and at held edges can be higher than at the "
                "centre. Check them by finite elements if σ is near its limit."
            ),
            "Held edges pull hard on the frame; the frame must carry this force.",
        ),
        sources=(
            Source(
                title=("Navier solution with a one-term membrane correction for a rectangular plate (own derivation)"),
                license_status="own_derivation",
                note=(
                    "The bending part is the double sine series of Navier (Timoshenko and Woinowsky-Krieger, Theory "
                    "of Plates and Shells). The membrane part follows from the von Karman equations with one half "
                    "wave and the Galerkin method."
                ),
            ),
        ),
        related=(
            "mechanical/G-9202",
            "mechanical/M-1504",
            "mechanical/A-5001",
        ),
        formula=_formula,
    )
)

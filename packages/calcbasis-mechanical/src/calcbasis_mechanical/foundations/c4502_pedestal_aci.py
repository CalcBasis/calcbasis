"""mechanical/C-4502 — Bars and ties of a pedestal (ACI 318-95)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._codes import INCH, YIELD_STRENGTH, aci318, block, check_range
from ._codes import SCOPE_CODES as SCOPE
from ._gb import positive, zero

CALC_ID = "mechanical/C-4502"


def _formula(v, ctx):
    f, fy = v["concrete_strength"], v["yield_strength"]
    check_range("aci318_95", f, fy, CALC_ID)
    h, b, bar, count = v["depth"], v["width"], v["bar_diameter"], v["bar_count"]
    a = v["steel_cover"]
    if a >= h / 2.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: steel_cover must be less than half the depth.",
            hint="It goes from the edge to the middle of the bars.",
        )
    gross, steel = b * h, count * math.pi * bar**2 / 4.0
    if steel >= gross:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the bars do not fit into the section.",
            hint="Check the number and the diameter of the bars.",
        )
    most = 0.80 * 0.70 * (0.85 * f * (gross - steel) + fy * steel) / 1e3
    rules = block("aci318_95", f, fy)

    def strength(c):
        """Load and moment in N and N·mm for the depth c of the neutral axis."""
        depth = min(rules.depth * c, h)
        force = 0.85 * f * b * depth
        moment = force * (h - depth) / 2.0
        for place in (a, h - a):
            stress = min(max(rules.modulus * rules.strain * (c - place) / c, -fy), fy)
            stress -= 0.85 * f if place < depth else 0.0
            force += stress * steel / 2.0
            moment += stress * steel / 2.0 * (h / 2.0 - place)
        return force, moment

    load = v["load"] * 1e3
    low, high = 1e-6 * h, 1e3 * h
    for _ in range(200):
        c = math.sqrt(low * high)
        low, high = (low, c) if 0.70 * strength(c)[0] >= load else (c, high)
    holds = max(0.70 * strength(high)[1] / 1e6, 0.0)
    use = 100.0 * v["load"] / most
    turning = 0.0
    result = {
        "axial_utilization": use,
        "axial_strength": most,
        "moment_strength": holds,
        "steel_area": steel,
        "steel_ratio": 100.0 * steel / gross,
        "minimum_steel": 0.01 * gross,
        "minimum_dowels": 0.005 * gross,
        "tie_diameter": (3.0 if bar <= 1.27 * INCH * 1.001 else 4.0) * INCH / 8.0,
    }
    if use <= 100.0 * (1.0 + 1e-9) and holds > 0.0:
        turning = 100.0 * v["moment"] / holds
        result["moment_utilization"] = turning
    if use > 100.0 * (1.0 + 1e-9) or turning > 100.0 * (1.0 + 1e-9):
        ctx.warn("not_strong_enough", "The pedestal is too weak for these loads. Make it larger or add bars.")
    tie = v["tie_diameter"] or result["tie_diameter"]
    if tie < result["tie_diameter"] * (1.0 - 1e-3):
        ctx.warn("thin_ties", f"The ties must be at least {result['tie_diameter']:.3g} mm thick.")
    gap = min(16.0 * bar, 48.0 * tie, b, h)
    result |= {"tie_spacing": gap, "first_tie": gap / 2.0}
    if steel > 0.08 * gross * (1.0 + 1e-9):
        ctx.warn("too_much_steel", "The bars fill more than 8 % of the section.")
    elif steel < 0.005 * gross * (1.0 - 1e-9):
        ctx.warn(
            "too_little_steel",
            "The bars fill less than 0.5 % of the section, the least even for an oversized one (10.8.4).",
        )
    elif steel < 0.01 * gross * (1.0 - 1e-9):
        ctx.warn(
            "oversized_section",
            "Less than 1 % steel is allowed only if a smaller section of 1 % steel, at least half as large, carries the loads (10.8.4).",
        )
    if count < 4.0:
        ctx.warn("too_few_bars", "A tied rectangular pedestal needs at least 4 bars.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Bars and ties of a pedestal (ACI 318-95)",
        version="1.0.0",
        summary="Strength of a short tied pedestal under an axial load with a moment, its smallest and largest steel, and its ties, to ACI 318-95.",
        keywords=(
            "pedestal",
            "concrete pier",
            "short column",
            "ties",
            "minimum column steel",
            "axial load and moment",
            "ACI 318",
            "美标墩柱",
            "短柱配筋",
            "箍筋间距",
            "基础墩",
            "偏心受压",
        ),
        inputs=(
            positive("load", "Factored axial load, compression.", "kN", "P_u"),
            zero(
                "moment",
                "Factored moment at the foot of the pedestal, with the shear times the height.",
                "kN*m",
                "M_u",
                "no moment acts",
            ),
            positive("depth", "Side along the moment.", "mm", "h"),
            positive("width", "Side across the moment.", "mm", "b"),
            positive("steel_cover", "Distance from the edge to the middle of the bars.", "mm", "a_s"),
            positive("bar_diameter", "Diameter of the upright bars.", "mm", "d"),
            positive("bar_count", "Number of all upright bars, half of them on each side across the moment.", "1", "n"),
            positive("concrete_strength", "Specified cylinder strength of the concrete.", "MPa", "f_ck"),
            YIELD_STRENGTH,
            positive(
                "tie_diameter", "Diameter of the ties. Without it the smallest allowed one counts.", "mm", "d_v", False
            ),
        ),
        outputs=(
            Output("axial_utilization", "Load over the axial strength.", "percent", "η_p"),
            Output("moment_utilization", "Moment over the moment strength at this load.", "percent", "η_m"),
            Output("axial_strength", "Largest axial load that the code allows.", "kN", "P_a"),
            Output("moment_strength", "Moment that the section carries together with the load.", "kN*m", "M_a"),
            Output("steel_area", "Area of all bars.", "mm**2", "A_st"),
            Output("steel_ratio", "Bars over the section.", "percent", "ρ"),
            Output("minimum_steel", "Smallest steel of a column, 1 % of the section.", "mm**2", "A_min"),
            Output("minimum_dowels", "Smallest steel across the joint with the footing, 0.5 %.", "mm**2", "A_d"),
            Output("tie_diameter", "Smallest diameter of the ties.", "mm", "d_t"),
            Output("tie_spacing", "Largest spacing of the ties.", "mm", "s"),
            Output("first_tie", "Largest distance of the first tie from the footing.", "mm", "s_1"),
        ),
        formulas=(
            "P_a = 0.80·0.70·(0.85·f_ck·(b·h − A_st) + f_yk·A_st)",
            "P_u = 0.70·(0.85·f_ck·b·β_1·c + Σ A_i·σ_i) gives c",
            "M_a = 0.70·(0.85·f_ck·b·β_1·c·(h − β_1·c)/2 + Σ A_i·σ_i·(h/2 − y_i))",
            "σ_i = 0.003·E_s·(c − y_i)/c, |σ_i| ≤ f_yk, less 0.85·f_ck in the pressed zone",
            "η_p = P_u/P_a, η_m = M_u/M_a",
            "A_min = 0.01·b·h, A_d = 0.005·b·h, A_st ≤ 0.08·b·h",
            "d_t = No. 3 (9.5 mm) for bars up to No. 10, else No. 4 (12.7 mm)",
            "s = min(16·d, 48·d_v, b, h), s_1 = s/2",
        ),
        assumptions=(
            "Half of the bars lie on each of the two sides across the moment.",
            "The strength reduction factor is 0.70 also for small axial loads, where the code allows more.",
            "The pedestal is short: its height is at most three times its smaller side.",
        ),
        limitations=(
            SCOPE,
            "Slender columns need the larger moment of 10.10 to 10.13.",
            "Moment about one axis only. Shear needs its own check.",
            "Every corner bar and every other bar needs a tie corner, and no bar may lie more than 6 in. clear from a held bar (7.10.5.3).",
            "Plain concrete pedestals follow chapter 22 of the code.",
            "Anchor bolts need ties near the top of the pedestal; newer editions of ACI 318 give rules for them.",
        ),
        sources=(
            aci318(
                "7.10.5, 9.3.2.2, 10.2, 10.3.5.2, 10.8.4, 10.9.1, 10.9.2 and 15.8.2.1",
                "Strength, steel limits and ties of tied compression members.",
            ),
        ),
        related=(
            "mechanical/C-4204",
            "mechanical/C-4501",
            "mechanical/C-4503",
            "mechanical/C-1412",
        ),
        formula=_formula,
    )
)

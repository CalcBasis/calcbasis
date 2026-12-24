"""mechanical/R-6603 — Other bars in place of the planned ones (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    SCOPE,
    STEEL,
    gb50010,
    least_ratio,
    need_together,
    strain_factor,
)

CALC_ID = "mechanical/R-6603"


def _formula(v, ctx):
    old_steel, new_steel = v["old_steel"], v["new_steel"]
    d1, d2 = v["old_diameter"], v["new_diameter"]
    old_area = v["old_count"] * math.pi * d1**2 / 4.0
    one = math.pi * d2**2 / 4.0
    old_force, bar_force = old_area * STEEL[old_steel][1], one * STEEL[new_steel][1]
    by_strength = float(math.ceil(old_force / bar_force * (1.0 - 1e-9)))
    count = by_strength
    result = {"count_by_strength": by_strength, "old_area": old_area, "old_force": old_force / 1000.0}
    if (v["width"] is None) != (v["height"] is None):
        raise CalcError(
            "missing_input", f"{CALC_ID}: width and height belong together.", hint="Give both sizes of the beam."
        )
    beam = need_together(
        CALC_ID,
        "Give all of them to compare the cracks, or none.",
        effective_depth=v["effective_depth"],
        service_moment=v["service_moment"],
        side_cover=v["side_cover"],
    )
    if beam:
        if v["width"] is None or v["concrete"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the comparison of cracks needs width, height and concrete.",
                hint="Give both sizes of the beam and the strength grade.",
            )
        if v["effective_depth"] >= v["height"]:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: effective_depth must be below height.",
                hint="Check the sizes of the beam.",
            )
        cover = min(max(v["side_cover"], 20.0), 65.0)

        def crack(number: float, d: float, steel: str) -> float:
            area = number * math.pi * d**2 / 4.0
            stress = v["service_moment"] * 1e6 / (0.87 * v["effective_depth"] * area)
            ratio = max(area / (0.5 * v["width"] * v["height"]), 0.01)
            thick = d / (0.7 if steel == "HPB300" else 1.0)
            return (
                1.9
                * strain_factor(v["concrete"], ratio, stress)
                * stress
                / STEEL[steel][2]
                * (1.9 * cover + 0.08 * thick / ratio)
            )

        old_crack = crack(v["old_count"], d1, old_steel)
        allowed = max(old_crack, v["crack_limit"] or 0.0)
        by_crack = 1.0
        while crack(by_crack, d2, new_steel) > allowed * (1.0 + 1e-9):
            by_crack += 1.0
        count = max(by_strength, by_crack)
        result.update({"count_by_crack": by_crack, "old_crack": old_crack})
    elif v["crack_limit"] is not None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: crack_limit needs the data of the beam.",
            hint="Give width, height, effective_depth, service_moment, side_cover and concrete.",
        )
    result["needed_count"] = count
    used = v["new_count"] if v["new_count"] is not None else count
    if used < count * (1.0 - 1e-9):
        ctx.warn("too_few_bars", f"At least {count:.0f} of the new bars are needed.")
    if beam:
        result["new_crack"] = crack(used, d2, new_steel)
    result.update({"new_area": used * one, "strength_ratio": used * bar_force / old_force})
    if v["width"] is not None and v["concrete"] is not None:
        least = least_ratio(v["concrete"], new_steel) * v["width"] * v["height"]
        result["least_steel"] = least
        if used * one < least * (1.0 - 1e-9):
            ctx.warn("below_least_steel", "The new bars are below the least steel of a beam (8.5.1).")
    if new_steel == "HPB300" and old_steel != "HPB300":
        ctx.warn("plain_bars", "Plain bars bond less and need hooks at their ends. Avoid them as main bars.")
    if d2 > 25.0 >= d1:
        ctx.warn("thick_bars", "Bars above 25 mm need 1.1 times the anchorage length and should not be lapped.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Other bars in place of the planned ones (GB/T 50010)",
        version="1.0.0",
        summary="Number of bars of another size or grade that replaces the planned bars with the same strength, and on request with cracks that are no wider, to GB/T 50010, 4.2.8 and 7.1.2.",
        keywords=(
            "bar substitution",
            "rebar replacement",
            "equal strength",
            "equal crack width",
            "钢筋代换",
            "等强代换",
            "等面积代换",
            "等裂缝代换",
            "钢筋等强度",
            "GB 50010",
        ),
        inputs=(
            positive("old_count", "Number of planned bars. For a slab the number for each metre.", "1", "n_1"),
            positive("old_diameter", "Diameter of the planned bars.", "mm", "d_1"),
            Param("old_steel", "Grade of the planned bars.", kind="choice", choices=("HPB300", "HRB400", "HRB500")),
            positive("new_diameter", "Diameter of the new bars.", "mm", "d_2"),
            Param("new_steel", "Grade of the new bars.", kind="choice", choices=("HPB300", "HRB400", "HRB500")),
            positive("new_count", "Number of new bars, to check a choice.", "1", "n_2", False),
            positive("width", "Width of the beam, 1000 mm for a slab.", "mm", "b", False),
            positive("height", "Height of the beam.", "mm", "h", False),
            positive("effective_depth", "Effective depth, the same for both sets of bars.", "mm", "h_0", False),
            positive("service_moment", "Moment under the quasi-permanent combination of loads.", "kN*m", "M_q", False),
            positive("side_cover", "Cover of the main bars at the tension face.", "mm", "c_s", False),
            Param(
                "concrete",
                "Strength grade of the concrete, for cracks and least steel.",
                kind="choice",
                choices=("C20", "C25", "C30", "C35", "C40", "C45", "C50", "C55", "C60", "C65", "C70", "C75", "C80"),
                required=False,
            ),
            positive(
                "crack_limit",
                "Crack width that is allowed. Left out: no wider than with the planned bars.",
                "mm",
                "w_lim",
                False,
            ),
        ),
        outputs=(
            Output("needed_count", "Number of new bars that is needed.", "1", "n_r"),
            Output("count_by_strength", "Number for the same strength.", "1", "n_s"),
            Output("count_by_crack", "Number for the cracks.", "1", "n_w"),
            Output("strength_ratio", "Strength of the new bars over that of the planned ones.", "1", "k_f"),
            Output("new_area", "Area of the new bars.", "mm**2", "A_2"),
            Output("old_area", "Area of the planned bars.", "mm**2", "A_1"),
            Output("old_force", "Force of the planned bars at their design strength.", "kN", "T_1"),
            Output("old_crack", "Crack width with the planned bars.", "mm", "w_1"),
            Output("new_crack", "Crack width with the new bars.", "mm", "w_2"),
            Output("least_steel", "Least steel of the beam with the new grade.", "mm**2", "A_min"),
        ),
        formulas=(
            "n_r = max(n_s, n_w), whole bars",
            "n_s = A_1·f_y1/(π·d_2²/4·f_y2), rounded up",
            "A_1 = n_1·π·d_1²/4, A_2 = n·π·d_2²/4, n = n_2 or n_r",
            "T_1 = A_1·f_y1, k_f = A_2·f_y2/T_1",
            "w = 1.9·ψ·σ_s/E_s·(1.9·c_s + 0.08·d/(ν·ρ_te)), ν = 1.0, plain bars 0.7",
            "σ_s = M_q/(0.87·h_0·A), ρ_te = A/(0.5·b·h) ≥ 0.01, ψ = 1.1 − 0.65·f_tk/(ρ_te·σ_s) from 0.2 to 1.0",
            "n_w: the least number with w_2 ≤ max(w_1, w_lim)",
            "A_min = max(0.20 %, 0.45·f_t/f_y2)·b·h",
        ),
        assumptions=("The new bars lie where the planned bars would be, so the lever arm stays the same.",),
        limitations=(
            SCOPE,
            "Check that the bars fit side by side (R-2004), and check cover, anchorage and laps for the new diameter.",
            "The cracks are for a rectangular beam in bending. Other sections follow R-2401.",
            "In an earthquake do not make beam bars much stronger than planned. The beam would then break in shear, or the column would yield first. Check R-2801 and R-4301 again.",
            "The designer of the structure must agree to the change.",
        ),
        sources=(
            gb50010("4.2.8", "What new bars must meet."),
            gb50010("7.1.2, 7.1.4", "Crack width."),
            gb50010("8.5.1", "Least steel."),
        ),
        related=(
            "mechanical/R-6601",
            "mechanical/R-2401",
            "mechanical/R-2004",
            "mechanical/C-1411",
        ),
        formula=_formula,
    )
)

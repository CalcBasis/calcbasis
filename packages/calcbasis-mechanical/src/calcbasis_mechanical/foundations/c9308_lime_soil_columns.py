"""mechanical/C-9308 — Lime-soil and soil compaction columns: spacing, number and water (JGJ 79)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import jgj79, positive

CALC_ID = "mechanical/C-9308"
SCOPE = "Follows JGJ 79-2012. The standard asks for tests on site; the formulas are for a first design."


def _formula(v, ctx):
    d, before, most = v["diameter"], v["dry_density"], v["max_dry_density"]
    aim = v["compaction_factor"] * most
    if aim <= before * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the soil already has the dry density of {aim:.4g} t/m³.",
            hint="No compaction is needed. Compare dry_density with compaction_factor times max_dry_density.",
        )
    largest = 0.95 * d * math.sqrt(aim / (aim - before))
    s = v["spacing"] if v["spacing"] is not None else largest
    if s <= d:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the columns overlap.",
            hint="spacing counts from centre to centre in m, diameter in m.",
        )
    reached = before / (1.0 - (0.95 * d / s) ** 2)
    served = 1.05 * s
    each = math.pi * served**2 / 4.0
    result = {
        "largest_spacing": largest,
        "used_spacing": s,
        "reached_factor": reached / most,
        "reached_density": reached,
        "area_per_column": each,
        "spacing_ratio": s / d,
    }
    if s > largest * (1.0 + 1e-9):
        ctx.warn(
            "too_far_apart",
            f"The soil between the columns reaches only {reached / most:.3g} of the largest dry density. Take {largest:.4g} m or less.",
        )
    if not 2.0 * (1.0 - 1e-9) <= s / d <= 3.0 * (1.0 + 1e-9):
        ctx.warn("spacing_range", f"The spacing is {s / d:.3g} times the diameter; the standard recommends 2.0 to 3.0.")
    if not 0.3 * (1.0 - 1e-9) <= d <= 0.6 * (1.0 + 1e-9):
        ctx.warn("diameter_range", "The standard recommends holes of 300 to 600 mm.")
    depth = v["depth"]
    if depth is not None:
        if not 3.0 * (1.0 - 1e-9) <= depth <= 15.0 * (1.0 + 1e-9):
            ctx.warn("depth_range", "The method suits layers of 3 to 15 m.")
        result["fill_volume"] = math.pi * d**2 / 4.0 * depth
    plan = (v["length"], v["width"])
    if (plan[0] is None) != (plan[1] is None):
        raise CalcError("missing_input", f"{CALC_ID}: the plan needs length and width.", hint="Give both or none.")
    if plan[0] is not None:
        if depth is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the margin around the building needs depth.",
                hint="Give the thickness of the treated layer.",
            )
        margin = max(depth / 2.0, 2.0)
        area = (plan[0] + 2.0 * margin) * (plan[1] + 2.0 * margin)
        count = math.ceil(area / each - 1e-9)
        result |= {
            "margin": margin,
            "treated_area": area,
            "column_count": float(count),
            "total_fill": count * result["fill_volume"],
        }
        water, best = v["water_content"], v["optimum_water_content"]
        if (water is None) != (best is None):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the water to add needs water_content and optimum_water_content.",
                hint="Give both or none.",
            )
        if water is not None:
            if water > 24.0 * (1.0 + 1e-9):
                ctx.warn(
                    "wet_soil",
                    "Above a water content of 24 % the standard asks for tests that show if the method works.",
                )
            if best > water:
                result["added_water"] = area * depth * before * (best - water) / 100.0 * v["loss_factor"]
            if water >= 12.0:
                ctx.warn("no_wetting_needed", "The standard asks for more water only below a water content of 12 %.")
    elif v["water_content"] is not None or v["optimum_water_content"] is not None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the water to add needs the treated area.",
            hint="Give length, width and depth too.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Lime-soil and soil compaction columns: spacing, number and water (JGJ 79)",
        version="1.0.0",
        summary="Spacing of compaction columns of lime-soil or soil from the dry density that the soil between them must reach, the area to treat, the number of columns, the fill, and the water to add to dry soil, to JGJ 79-2012, 7.5.",
        keywords=(
            "黄土里打灰土桩",
            "灰土桩间距",
            "灰土桩要隔多远",
            "lime soil column",
            "soil compaction column",
            "loess",
            "compaction",
            "column spacing",
            "dry density",
            "ground improvement",
            "wetting",
            "灰土挤密桩",
            "土挤密桩",
            "桩间距",
            "挤密系数",
            "最大干密度",
            "增湿",
            "加水量",
            "湿陷性黄土",
            "JGJ 79",
        ),
        inputs=(
            positive("diameter", "Diameter of the holes.", "m", "d"),
            positive("dry_density", "Mean dry density of the soil before the treatment.", "t/m**3", "ρ_d"),
            positive(
                "max_dry_density", "Largest dry density of the soil from the compaction test.", "t/m**3", "ρ_dmax"
            ),
            Param(
                "compaction_factor",
                "Mean compaction factor of the soil between the columns.",
                unit="1",
                symbol="η_c",
                hard_min=0.93,
                hard_max=1.0,
                default=0.93,
                default_reason="the least value of 7.5.2; a larger one gives a smaller spacing",
            ),
            positive(
                "spacing",
                "Spacing that you plan, from centre to centre in a pattern of equal triangles.",
                "m",
                "s_p",
                False,
            ),
            positive("depth", "Thickness of the treated layer.", "m", "H", False),
            positive("length", "Length of the building at its base.", "m", "L", False),
            positive("width", "Width of the building at its base.", "m", "B", False),
            Param(
                "water_content",
                "Water content of the soil before the treatment.",
                unit="percent",
                symbol="w",
                hard_min=0.0,
                hard_max=100.0,
                required=False,
            ),
            Param(
                "optimum_water_content",
                "Optimum water content from the compaction test.",
                unit="percent",
                symbol="w_op",
                hard_min=0.0,
                hard_max=100.0,
                required=False,
            ),
            Param(
                "loss_factor",
                "Factor for lost water.",
                unit="1",
                symbol="k",
                hard_min=1.05,
                hard_max=1.1,
                default=1.1,
                default_reason="the upper end of the range in 7.5.3",
            ),
        ),
        outputs=(
            Output("largest_spacing", "Largest spacing for the wanted compaction.", "m", "s"),
            Output("used_spacing", "Spacing in the other results.", "m", "s_u"),
            Output("reached_factor", "Compaction factor at that spacing.", "1", "η_r"),
            Output("reached_density", "Dry density between the columns at that spacing.", "t/m**3", "ρ_d1"),
            Output("spacing_ratio", "Spacing over the diameter.", "1", "r_s"),
            Output("area_per_column", "Area that one column serves.", "m**2", "A_e"),
            Output("margin", "Width to treat beyond the building on each side.", "m", "b_m"),
            Output("treated_area", "Area to treat.", "m**2", "A"),
            Output("column_count", "Number of columns.", "1", "n"),
            Output("fill_volume", "Volume of the fill in one column, after compaction.", "m**3", "V_1"),
            Output("total_fill", "Volume of all the fill, after compaction.", "m**3", "V_t"),
            Output("added_water", "Water to add.", "t", "Q"),
        ),
        formulas=(
            "s = 0.95·d·√(η_c·ρ_dmax/(η_c·ρ_dmax − ρ_d))",
            "ρ_d1 = ρ_d/(1 − (0.95·d/s_u)²), η_r = ρ_d1/ρ_dmax",
            "A_e = π·(1.05·s_u)²/4, n = A/A_e, rounded up",
            "b_m = max(H/2, 2 m), A = (L + 2·b_m)·(B + 2·b_m)",
            "V_1 = π·d²·H/4, V_t = n·V_1",
            "Q = A·H·ρ_d·(w_op − w)·k",
        ),
        assumptions=(
            "The holes push the soil aside and nothing heaves, so the soil between the columns takes all of it.",
            "The whole area below the building is treated, not only the strips below the footings.",
        ),
        limitations=(
            SCOPE,
            "For drilled holes that remove the soil the formula does not hold.",
            "Below single footings the standard has other margins (7.5.2, item 1).",
            "Capacity: at most twice that of the untreated soil and 250 kPa for lime-soil; for soil columns at most 1.4 times and 180 kPa. See C-9302.",
            "The method is for soil above the ground water.",
        ),
        sources=(jgj79("7.5.1 to 7.5.3", "Area, spacing, number of columns, and water to add."),),
        related=(
            "mechanical/C-9302",
            "mechanical/C-9201",
            "mechanical/C-9202",
        ),
        formula=_formula,
    )
)

"""mechanical/C-9504 — Temperature differences and thermal stress in mass concrete (GB 50496)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50496, positive
from ._mass import EXPANSION, SCOPE

CALC_ID = "mechanical/C-9504"


def _mean(row):
    return (4.0 * row["core"] + row["top"] + row["bottom"]) / 6.0


def _formula(v, ctx):
    rows = v["steps"]
    for before, row in zip(rows, rows[1:], strict=False):
        if row["age"] <= before["age"]:
            raise CalcError(
                "invalid_value", f"{CALC_ID}: the ages of the steps must grow.", hint="Sort the rows by age."
            )
    for row in rows:
        if row["modulus"] <= 0.0 or not 0.0 < row["relaxation"] <= 1.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: a step needs a modulus above zero and a relaxation factor between 0 and 1.",
                hint="Take the modulus from C-9502 and the relaxation factor from Table B.6.1.",
            )
    needed = (v["length"], v["thickness"], v["ground_stiffness"])
    if len(rows) > 1 and None in needed:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the stress from the ground needs length, thickness and ground_stiffness.",
            hint="Give all three. With a single step only the stress from the core is worked out.",
        )
    differences = [r["core"] - r["top"] for r in rows]
    inner = 0.0
    last = 0.0
    for row, difference in zip(rows, differences, strict=True):
        inner += (difference - last) * row["modulus"] * row["relaxation"]
        last = difference
    result = {
        "self_stress": EXPANSION / 2.0 * inner,
        "surface_difference": differences[-1],
        "largest_difference": max(differences),
        "mean_cooling": _mean(rows[-1]) + rows[-1]["shrinkage"] - v["stable_temperature"],
    }
    if result["largest_difference"] > 25.0:
        ctx.warn(
            "surface_difference",
            f"Core and surface differ by {result['largest_difference']:.3g} K. The standard recommends at most 25 K (3.0.4).",
        )
    if len(rows) > 1:
        length, thickness, ground = needed
        outer = printed = fastest = 0.0
        for before, row in zip(rows, rows[1:], strict=False):
            cooling = _mean(before) - _mean(row)
            shrinking = row["shrinkage"] - before["shrinkage"]
            reach = math.sqrt(ground / (thickness * 1000.0 * row["modulus"])) * length * 500.0
            restraint = 1.0 - (1.0 / math.cosh(reach) if reach < 700.0 else 0.0)
            weight = row["modulus"] * row["relaxation"] * restraint
            outer += (cooling + shrinking) * weight
            printed += (cooling - shrinking) * weight
            fastest = max(fastest, (before["core"] - row["core"]) / (row["age"] - before["age"]))
        scale = EXPANSION / (1.0 - v["poisson"])
        result.update(
            external_stress=scale * outer,
            printed_external_stress=scale * printed,
            restraint_factor=restraint,
            cooling_rate=fastest,
        )
        if fastest > 2.0 * (1.0 + 1e-9):
            ctx.warn(
                "cooling_rate",
                f"The core cools by up to {fastest:.3g} K a day. The standard recommends at most 2.0 K a day (3.0.4).",
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Temperature differences and thermal stress in mass concrete (GB 50496)",
        version="1.0.0",
        summary="Difference between core and surface, mean cooling, and the tensile stresses that the block and the ground below it cause in cooling mass concrete, from temperatures over time, to GB 50496-2018, Appendix B.5 and B.6.",
        keywords=(
            "mass concrete",
            "thermal stress",
            "core surface temperature difference",
            "restraint stress",
            "cooling rate",
            "relaxation",
            "thermal cracking",
            "大体积混凝土",
            "里表温差",
            "综合降温差",
            "温度应力",
            "自约束拉应力",
            "外约束拉应力",
            "松弛系数",
            "降温速率",
            "GB 50496",
        ),
        inputs=(
            Param(
                "steps",
                "Temperatures over time, one row for each age, from the first age to the age of the check.",
                kind="table",
                min_rows=1,
                max_rows=100,
                fields=(
                    Param("age", "Age of the concrete.", unit="day", symbol="t_i", hard_min=0.0),
                    Param("core", "Highest temperature inside the concrete.", unit="degC", symbol="T_mi"),
                    Param("top", "Temperature of the layer at the top.", unit="degC", symbol="T_bi"),
                    Param("bottom", "Temperature of the layer at the bottom.", unit="degC", symbol="T_di"),
                    Param(
                        "shrinkage",
                        "Shrinkage as a temperature at this age (C-9502).",
                        unit="delta_degC",
                        symbol="T_yi",
                        hard_min=0.0,
                    ),
                    Param("modulus", "Elastic modulus at this age (C-9502).", unit="MPa", symbol="E_i", hard_min=0.0),
                    Param(
                        "relaxation",
                        "Relaxation factor for stress that starts at this age and lasts to the age of the check, from Table B.6.1.",
                        unit="1",
                        symbol="H_i",
                        hard_min=0.0,
                    ),
                ),
            ),
            Param(
                "stable_temperature",
                "Temperature that the concrete reaches in the end, such as the mean of the day or the year.",
                unit="degC",
                symbol="T_w",
            ),
            positive("length", "Length of the block.", "m", "L", False),
            positive(
                "thickness",
                "Thickness of the block with the thickness that stands for the insulation (C-9506).",
                "m",
                "H",
                False,
            ),
            positive(
                "ground_stiffness",
                "Stiffness of the ground against sliding, from Table B.6.4.",
                "N/mm**3",
                "C_x",
                False,
            ),
            Param(
                "poisson",
                "Poisson's ratio of the concrete.",
                unit="1",
                symbol="μ",
                default=0.15,
                default_reason="the value of the standard",
                hard_min=0.0,
                hard_max=0.4,
            ),
        ),
        outputs=(
            Output("self_stress", "Tensile stress at the surface from the hot core.", "MPa", "σ_z"),
            Output("external_stress", "Tensile stress because the ground holds the shortening block.", "MPa", "σ_x"),
            Output(
                "printed_external_stress",
                "The same with the sign of the shrinkage as printed in the standard, for comparison.",
                "MPa",
                "σ_xp",
            ),
            Output("surface_difference", "Core less top at the last age.", "delta_degC", "ΔT_1"),
            Output("largest_difference", "Largest value of core less top.", "delta_degC", "ΔT_m"),
            Output(
                "mean_cooling",
                "Mean cooling that is still to come at the last age, with the shrinkage.",
                "delta_degC",
                "ΔT_2",
            ),
            Output("restraint_factor", "Restraint factor of the ground at the last age.", "1", "R_n"),
            Output("cooling_rate", "Fastest cooling of the core between two rows.", "delta_degC/day", "v_c"),
        ),
        formulas=(
            "ΔT_1 = T_m − T_b, ΔT_2 = (4·T_m + T_b + T_d)/6 + T_y − T_w",
            "σ_z = α/2·Σ(ΔT_1i·E_i·H_i), ΔT_1i = ΔT_1(t_i) − ΔT_1(t_j), j = i − 1",
            "σ_x = α/(1 − μ)·Σ(ΔT_2i·E_i·H_i·R_i)",
            "T_a = (4·T_m + T_b + T_d)/6",
            "ΔT_2i = T_a(t_j) − T_a(t_i) + T_y(t_i) − T_y(t_j)",
            "R_i = 1 − 1/cosh(√(C_x/(H·E_i))·L/2)",
            "α = 1.0·10⁻⁵ per K",
        ),
        assumptions=(
            "Before the first row core and surface have the same temperature. The first row counts in full for σ_z.",
            "One row with the largest difference gives the estimate B.6.3 for the time before the work starts.",
            "Equation B.6.4-2 subtracts the growing shrinkage from the cooling. Both shorten the concrete, so σ_x adds them here, which is on the safe side. σ_xp follows the print.",
        ),
        limitations=(
            SCOPE,
            "The temperatures come from measurements or from a calculation of the heat flow (B.4).",
            "Table B.6.1 with the relaxation factors is not copied here. Read the factor for each row.",
            "Usual values of C_x: 0.01 to 0.03 N/mm³ for soft clay, 0.03 to 0.06 for sandy clay, 0.06 to 0.10 for hard clay, 0.6 to 1.0 for weathered rock or weak plain concrete, 1.0 to 1.5 for reinforced concrete (Table B.6.4).",
            "Compare the stresses with the strength of the young concrete in C-9505.",
        ),
        sources=(
            gb50496(
                "3.0.4, B.5, B.6",
                "Temperature differences, stresses from the core and from the ground, and the limits of 25 K and 2.0 K a day.",
            ),
        ),
        related=(
            "mechanical/C-9501",
            "mechanical/C-9502",
            "mechanical/C-9505",
            "mechanical/C-9506",
        ),
        formula=_formula,
    )
)

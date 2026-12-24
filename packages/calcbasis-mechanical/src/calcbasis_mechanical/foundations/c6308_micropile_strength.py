"""mechanical/C-6308 — Micropile strength, cased and uncased length (FHWA)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import fhwa_micropiles, not_negative, positive, zero

CALC_ID = "mechanical/C-6308"

_LIMIT = 600.0  # MPa, strain of the grout
SCOPE = "Follows a manual of the FHWA. The AASHTO specifications decide for a bridge in the United States."


def _formula(v, ctx):
    outer, wall, bar, fc = v["casing_diameter"], v["casing_wall"], v["bar_area"], v["grout_strength"]
    if (outer is None) != (wall is None) or (outer is None) != (v["casing_strength"] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a casing needs casing_diameter, casing_wall and casing_strength.",
            hint="Leave all three out for a micropile without casing.",
        )
    if outer is None and (v["bond_diameter"] is None or v["moment"] > 0.0):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give the casing, or bond_diameter for a micropile without casing.",
            hint="Only the casing can take a moment here.",
        )
    loads = []
    result = {}
    push = v["direction"] == "compression"
    if outer is not None:
        inner, reach = outer - 2.0 * wall, outer - 2.0 * v["corrosion"]
        if inner <= 0.0 or reach <= inner:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the casing has no wall left.",
                hint="Check casing_diameter, casing_wall and corrosion, all in mm.",
            )
        steel = math.pi * (reach**2 - inner**2) / 4.0
        grout = math.pi * inner**2 / 4.0 - bar
        if grout <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the bar fills the casing.",
                hint="bar_area is in mm² unless you give another unit.",
            )
        yields = [v["casing_strength"], v["bar_strength"]] if bar > 0.0 else [v["casing_strength"]]
        if push:
            fy = min([*yields, _LIMIT])
            cased = (0.4 * fc * grout + 0.47 * fy * (bar + steel)) / 1000.0
        else:
            fy = min(yields)
            cased = 0.55 * fy * (bar + (0.0 if v["ground"] == "aggressive" else steel)) / 1000.0
        modulus = math.pi * (reach**4 - inner**4) / (32.0 * reach)
        bending = 0.55 * v["casing_strength"] * modulus / 1e6
        result = {"cased_load": cased, "casing_area": steel, "allowable_moment": bending, "grout_area": grout}
        if cased <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: nothing takes tension.",
                hint="In aggressive ground the threads of the casing do not count in tension. Add a bar.",
            )
        loads.append(cased)
        if v["load"] is not None:
            result["cased_use"] = 100.0 * (v["load"] / cased + v["moment"] / bending)
    if v["bond_diameter"] is not None:
        hole = math.pi * v["bond_diameter"] ** 2 / 4.0 - bar
        if hole <= 0.0 or bar <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the uncased length needs a bar that fits into the hole.",
                hint="Check bar_area and bond_diameter.",
            )
        if push:
            free = (0.4 * fc * hole + 0.47 * min(v["bar_strength"], _LIMIT) * bar) / 1000.0
        else:
            free = 0.55 * v["bar_strength"] * bar / 1000.0
        result["uncased_load"] = free
        loads.append(free)
        if v["load"] is not None:
            result["uncased_use"] = 100.0 * v["load"] / free
    result = {"allowable_load": min(loads), **result}
    if v["load"] is not None:
        result["utilization"] = use = max(result.get("cased_use", 0.0), result.get("uncased_use", 0.0))
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn("overloaded", f"The load is {use:.4g} % of the resistance.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Micropile strength, cased and uncased length (FHWA)",
        version="1.0.0",
        summary="Allowable axial load of the cased and the uncased length of a micropile, with bending in the casing, by the working stresses of the FHWA micropile manual.",
        keywords=(
            "steel in a micropile strong enough",
            "micropile",
            "mini pile",
            "casing",
            "grout",
            "reinforcing bar",
            "structural capacity",
            "allowable stress",
            "微型桩",
            "树根桩",
            "套管",
            "注浆体",
            "桩身强度",
            "容许应力",
            "钢管桩",
        ),
        inputs=(
            Param(
                "direction",
                "Direction of the axial load.",
                kind="choice",
                choices=("compression", "tension"),
                default="compression",
                default_reason="the usual case",
            ),
            positive("casing_diameter", "Outer diameter of the casing.", "mm", "D_o", False),
            positive("casing_wall", "Wall thickness of the casing.", "mm", "t_c", False),
            positive("casing_strength", "Yield strength of the casing.", "MPa", "F_yc", False),
            zero(
                "corrosion",
                "Thickness that corrosion takes from the outside of the casing.",
                "mm",
                "t_s",
                "no loss; the manual asks for a loss when the casing carries load for long in the ground",
            ),
            not_negative("bar_area", "Area of the reinforcing bars.", "mm**2", "A_b"),
            positive(
                "bar_strength",
                "Yield strength of the bars.",
                "MPa",
                "F_yb",
                default=420.0,
                default_reason="ordinary bars (Grade 60)",
            ),
            positive("grout_strength", "Cylinder strength of the grout at 28 days.", "MPa", "f_c"),
            positive(
                "bond_diameter",
                "Diameter of the drill hole below the casing, for the uncased length.",
                "mm",
                "D_b",
                False,
            ),
            Param(
                "ground",
                "Tension: does the ground attack steel?",
                kind="choice",
                choices=("aggressive", "harmless"),
                default="aggressive",
                default_reason="the casing then does not count in tension",
            ),
            positive("load", "Axial load, unfactored.", "kN", "P", False),
            zero("moment", "Largest moment in the casing, unfactored.", "kN*m", "M", "no moment"),
        ),
        outputs=(
            Output("allowable_load", "Allowable axial load without a moment.", "kN", "P_a"),
            Output("utilization", "Largest use of the two lengths.", "percent", "η"),
            Output("cased_load", "Allowable load of the cased length.", "kN", "P_c"),
            Output("uncased_load", "Allowable load of the uncased length.", "kN", "P_u"),
            Output("cased_use", "Use of the cased length, load and moment together.", "percent", "η_c"),
            Output("uncased_use", "Use of the uncased length.", "percent", "η_u"),
            Output("allowable_moment", "Allowable moment of the casing.", "kN*m", "M_a"),
            Output("casing_area", "Area of the casing after corrosion.", "mm**2", "A_c"),
            Output("grout_area", "Area of the grout inside the casing.", "mm**2", "A_g"),
        ),
        formulas=(
            "compression: P_c = 0.40·f_c·A_g + 0.47·F_y·(A_b + A_c)",
            "tension: P_c = 0.55·F_y·(A_b + A_c)",
            "F_y = min(F_yc, F_yb), in compression at most 600 MPa",
            "P_u = 0.40·f_c·(π·D_b²/4 − A_b) + 0.47·F_yb·A_b; tension: 0.55·F_yb·A_b",
            "M_a = 0.55·F_yc·W, W for the outer diameter D_o − 2·t_s",
            "η_c = P/P_c + M/M_a, η_u = P/P_u",
        ),
        assumptions=(
            "Grout, bar and casing share the strain, so the lowest yield strength counts for all steel.",
            "The grout does not count in bending or in tension.",
            "In aggressive ground the casing does not count in tension.",
        ),
        limitations=(
            SCOPE,
            "Buckling is not checked. It matters in air, water or very soft soil.",
            "The joints of the casing are weaker than the pipe, above all in tension and bending. Check them with the data of the supplier.",
            "The straight line for load and moment is the simple form that the manual allows. It leaves out the growth of the moment from the load.",
        ),
        sources=(
            fhwa_micropiles(
                "5.6 and 5.7, equations 5-1 to 5-8",
                "Allowable loads, limits of the yield strength and the straight line for load and moment.",
            ),
        ),
        related=(
            "mechanical/C-6309",
            "mechanical/C-6806",
            "mechanical/C-6808",
            "mechanical/C-6401",
        ),
        formula=_formula,
    )
)

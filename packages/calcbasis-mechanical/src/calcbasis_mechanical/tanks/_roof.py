"""Loads and plate thickness of self-supporting roofs (API 650, 5.10.5 and 5.10.6)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Output, Param

from ._common import CORROSION, GRAVITY, api650, optional_zero, positive

MIN_ROOF = 5.0
MAX_CORRODED = 13.0


def source(section: str, what: str):
    return api650(
        f"{section}, 5.2.1 and Appendix R",
        f"{what}, the area at the roof-to-shell joint, the smallest live load of 1.0 kPa, the unbalanced snow load and the "
        "load combinations (e)(1) and (e)(2).",
    )


LOADS = (
    optional_zero(
        "added_dead_load",
        "Weight on the roof besides its plates, such as insulation, over the plan area.",
        "kPa",
        "D_a",
        "only the weight of the roof plates",
    ),
    Param(
        "live_load",
        "Roof live load over the plan area.",
        unit="kPa",
        symbol="L_r",
        default=1.0,
        default_reason="the smallest live load of API 650, 5.2.1 f",
        hard_min=0.0,
    ),
    optional_zero("snow_load", "Balanced design snow load over the plan area.", "kPa", "S_b", "no snow"),
    Param(
        "unbalanced_snow_load",
        "Unbalanced design snow load. Left out, it follows from the balanced one by API 650, 5.2.1 h.",
        unit="kPa",
        symbol="S_u",
        required=False,
        hard_min=0.0,
    ),
    Param(
        "external_pressure",
        "Design external pressure (vacuum in the tank).",
        unit="kPa",
        symbol="P_e",
        default=0.25,
        default_reason="the smallest external pressure of API 650, 5.2.1 b",
        hard_min=0.0,
        soft_max=0.25,
        range_reason="API 650 sends more than 0.25 kPa to its Appendix V, which is not checked here",
    ),
    CORROSION,
    positive(
        "nominal_thickness",
        "Nominal thickness of the roof plate to check. Left out, the needed thickness is taken.",
        "mm",
        "t_n",
        required=False,
    ),
    positive(
        "allowable_stress",
        "Smallest allowable tensile stress of the parts at the roof-to-shell joint, for the area needed there.",
        "MPa",
        "F_a",
        required=False,
    ),
    Param(
        "density",
        "Density of the roof plate.",
        unit="kg/m**3",
        symbol="ρ",
        default=7850.0,
        default_reason="usual value for carbon steel",
        hard_min=0.0,
    ),
)
OUTPUTS = (
    Output("required_thickness", "Smallest nominal thickness of the roof plate.", "mm", "t_req"),
    Output("thickness_balanced", "Thickness for live load or balanced snow, with corrosion allowance.", "mm", "t_T"),
    Output("thickness_unbalanced", "Thickness for unbalanced snow, with corrosion allowance.", "mm", "t_U"),
    Output("load_balanced", "Load T with live load or balanced snow.", "kPa", "T"),
    Output("load_unbalanced", "Load U with unbalanced snow.", "kPa", "U"),
    Output("plate_load", "Weight of the roof plates over the plan area.", "kPa", "D_p"),
    Output("joint_area", "Area needed at the roof-to-shell joint.", "mm**2", "A_req"),
    Output("utilization", "Needed over given nominal thickness.", "percent", "η"),
)


def solve(
    calc_id: str, v: dict, ctx, factors: tuple[float, float], spread: float, snow_ratio: float, edge: float
) -> dict:
    """``factors``: mm of plate per √(load/2.2 kPa); ``spread``: roof area over plan area; ``edge``: slope at the shell."""
    unbalanced = v["unbalanced_snow_load"]
    if unbalanced is None:
        unbalanced = snow_ratio * v["snow_load"]
    live = max(v["live_load"], v["snow_load"])
    per_mm = v["density"] * GRAVITY * spread * 1e-6
    allowance, suction = v["corrosion_allowance"], v["external_pressure"]

    def loads(thickness: float) -> tuple[float, float]:
        dead = v["added_dead_load"] + per_mm * thickness
        return tuple(max(dead + x + 0.4 * suction, dead + suction + 0.4 * x) for x in (live, unbalanced))

    def needed(thickness: float) -> tuple[float, float]:
        return tuple(k * math.sqrt(q / 2.2) + allowance for k, q in zip(factors, loads(thickness), strict=True))

    given = v["nominal_thickness"]
    if given is None:
        # The plate carries its own weight, so the needed thickness is the fixed point of t = needed(t).
        thickness = MIN_ROOF
        for _ in range(500):
            new = max(*needed(thickness), MIN_ROOF)
            done = abs(new - thickness) < 1e-12 * new
            thickness = new
            if done or thickness > 1000.0:
                break
    else:
        thickness = given
    t_balanced, t_unbalanced = needed(thickness)
    required = max(t_balanced, t_unbalanced, MIN_ROOF)
    if (given or required) - allowance > MAX_CORRODED * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{calc_id}: the roof plate is {(given or required) - allowance:.4g} mm thick without corrosion allowance; "
            "API 650 stops at 13 mm for a self-supporting roof.",
            hint="Use a steeper or more curved roof, stiffen the plates, or support the roof by rafters and columns.",
        )
    load_t, load_u = loads(thickness)
    result = {
        "required_thickness": required,
        "thickness_balanced": t_balanced,
        "thickness_unbalanced": t_unbalanced,
        "load_balanced": load_t,
        "load_unbalanced": load_u,
        "plate_load": per_mm * thickness,
    }
    if given is not None:
        result["utilization"] = 100.0 * required / given
        if required > given * (1.0 + 1e-9):
            ctx.warn("too_thin", f"The roof plate needs {required:.4g} mm, more than the given {given:g} mm.")
    if v["allowable_stress"] is not None:
        # kPa · m² / MPa = 1000 mm²
        result["joint_area"] = (
            1000.0 * max(load_t, load_u) * v["diameter"] ** 2 / (8.0 * v["allowable_stress"] * math.tan(edge))
        )
    return result

"""mechanical/M-3113 — load on each rolling element of a radially loaded bearing."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive, whole
from ._strength import bisect, optional

CALC_ID = "mechanical/M-3113"
HAMROCK = Source(
    title="Hamrock, B. J.; Anderson, W. J.: Rolling-Element Bearings (NASA RP-1105)",
    publisher="NASA, 1983",
    license_status="public_domain",
    section="8.2 Radially loaded ball and roller bearings, equations 52 to 60",
    url="https://ntrs.nasa.gov/api/citations/19830018943/downloads/19830018943.pdf",
    note="δ_ψ = δ·cos ψ − P_d/2, F_r = K·Σ δ_ψ^m·cos ψ with m = 3/2 for balls and m = 1 for rollers; Stribeck's number 4.37 for "
    "ball bearings and 4 for roller bearings without clearance. Here the sum over the elements is solved, not the "
    "approximation of the integral.",
)
POWER = {"ball": 1.5, "roller": 1.0}


def _formula(v, ctx):
    power = POWER[v["bearing_type"]]
    count = whole(CALC_ID, v["element_count"], "the number of rolling elements", 3)
    if count > 1000:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: more than 1000 rolling elements in one row.",
            hint="Check element_count.",
        )
    force, clearance = v["radial_load"] * 1e3, v["clearance"] / 1e3
    stiffness = v["contact_stiffness"]
    start = 0.0 if v["position"] == "element_below_load" else 0.5
    cosines = [math.cos(2.0 * math.pi * (k + start) / count) for k in range(count)]
    free = stiffness is None
    if free:
        if clearance != 0.0:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: contact_stiffness is needed for a bearing with clearance or preload.",
                hint="Give contact_stiffness, or set clearance to 0 to get the load distribution alone.",
            )
        stiffness = 1.0

    def loads(shift: float) -> list[float]:
        return [stiffness * max(shift * c - clearance / 2.0, 0.0) ** power for c in cosines]

    def carried(shift: float) -> float:
        return sum(q * c for q, c in zip(loads(shift), cosines, strict=True))

    high = max(clearance, 0.0) + (force / stiffness) ** (1.0 / power)
    while carried(high) < force:
        high *= 2.0
    shift = bisect(lambda x: carried(x) - force, 0.0, high)
    each = loads(shift)
    largest = max(each)
    edge = clearance / 2.0 / shift
    out = {
        "largest_element_load": largest / 1e3,
        "stribeck_number": largest * count / force,
        "loaded_elements": float(sum(q > 1e-9 * largest for q in each)),
        "zone_angle": 2.0 * math.degrees(math.acos(max(-1.0, min(1.0, edge)))),
        "second_element_load": sorted(each, reverse=True)[1] / 1e3,
    }
    if not free:
        out["shaft_shift"] = shift * 1e3
        out["largest_deflection"] = (shift * max(cosines) - clearance / 2.0) * 1e3
        out["mean_stiffness"] = force / shift / 1e3
    if out["zone_angle"] < 90.0:
        ctx.warn("narrow_load_zone", "The load zone is below 90°; the clearance is large for this load.")
    if clearance < 0.0 and min(each) > 0.0:
        ctx.warn("all_elements_loaded", "The preload keeps all rolling elements loaded.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Load distribution in a rolling bearing",
        version="1.0.1",
        summary="Load of the most loaded ball or roller, number of loaded elements, load zone and radial shift of a bearing under radial "
        "load with clearance or preload.",
        keywords=(
            "bearing load distribution",
            "load zone",
            "stribeck number",
            "maximum ball load",
            "bearing clearance load zone",
            "轴承载荷分布",
            "承载区",
            "最大滚动体载荷",
            "斯特里贝克",
            "径向游隙影响",
        ),
        inputs=(
            Param("bearing_type", "Balls or rollers.", kind="choice", choices=("ball", "roller")),
            positive("radial_load", "Radial load of the row.", "kN", "F_r"),
            positive("element_count", "Number of rolling elements in the row.", None, "n"),
            Param(
                "clearance",
                "Diametral clearance in operation; negative for preload.",
                unit="um",
                symbol="P_d",
                default=0.0,
                default_reason="no clearance",
            ),
            optional(
                "contact_stiffness",
                "Load-deflection constant K of one element between both races: load in N over deflection in mm to the power 1.5 "
                "(balls) or 1 (rollers).",
                None,
                "K",
            ),
            Param(
                "position",
                "Element straight below the load, or the load between two elements.",
                kind="choice",
                choices=("element_below_load", "load_between_elements"),
                default="element_below_load",
                default_reason="gives the largest element load",
            ),
        ),
        outputs=(
            Output("largest_element_load", "Load of the most loaded element.", "kN", "Q_max"),
            Output("stribeck_number", "Largest load times number over radial load.", "1", "Z_S"),
            Output("loaded_elements", "Number of loaded elements.", "1", "n_L"),
            Output("zone_angle", "Angle of the load zone.", "deg", "ψ_L"),
            Output("second_element_load", "Load of the next element.", "kN", "Q_2"),
            Output("shaft_shift", "Shift of the inner ring from the middle.", "um", "δ"),
            Output("largest_deflection", "Deflection at the most loaded element.", "um", "δ_max"),
            Output("mean_stiffness", "Load over shift.", "kN/mm", "c_r"),
        ),
        formulas=(
            "δ_j = δ·cos ψ_j − P_d/2, Q_j = K·δ_j^m for δ_j > 0, else 0",
            "F_r = Σ Q_j·cos ψ_j, solved for δ",
            "m = 3/2 (ball), m = 1 (roller)",
            "ψ_j = 2·π·j/n, or 2·π·(j + ½)/n",
            "Z_S = Q_max·n/F_r, ψ_L = 2·arccos(P_d/(2·δ)), c_r = F_r/δ",
        ),
        assumptions=(
            "The rings stay round and rigid and do not tilt.",
            "Slow speed: centrifugal forces of the elements are small.",
        ),
        limitations=(
            "Rings in thin housings bend and change the load zone.",
            "Axial load and contact angle are not included.",
            "The contact stiffness has to come from a contact calculation or from the maker.",
        ),
        sources=(HAMROCK,),
        related=("mechanical/M-1401", "mechanical/M-1402", "mechanical/M-3101"),
        formula=_formula,
    )
)

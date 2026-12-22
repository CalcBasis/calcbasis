"""mechanical/T-4005 — frangible roof joint of a tank."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import DIAMETER, OTHER_EDITIONS, api650, positive

CALC_ID = "mechanical/T-4005"


def _flag(name: str, text: str, reason: str) -> Param:
    return Param(name, text, kind="choice", choices=("yes", "no"), default="no", default_reason=reason)


def _formula(v, ctx):
    d, tangent = v["diameter"], v["roof_slope"]
    limit = 1000.0 * v["shell_weight"] / (2.0 * math.pi * v["yield_strength"] * tangent)
    general = {
        "roof_attached": v["roof_attached"] == "yes",
        "weld_too_large": v["weld_size"] > 5.0 * (1.0 + 1e-9),
        "area_too_large": v["joint_area"] >= limit,
    }
    texts = {
        "roof_attached": "The roof plates may not be fixed to the rafters.",
        "weld_too_large": "The weld between roof and top angle may be 5 mm at most, on the top side only.",
        "area_too_large": f"The joint has {v['joint_area']:.4g} mm²; it has to stay below {limit:.4g} mm².",
        "roof_too_steep": "The roof is too steep for this path.",
        "tank_too_low": "A tank of 9 m to 15 m diameter has to be at least 9 m high, or needs an elastic analysis.",
        "details_missing": "Below 15 m diameter the bottom has to be butt-welded and pipes must allow 100 mm of uplift.",
        "analysis_missing": "Below 9 m diameter an elastic analysis has to show that the bottom joint is stronger.",
    }
    steep = tangent > 2.0 / 12.0 * (1.0 + 1e-9)
    details = v["flexible_details"] == "no"
    paths = {}
    if v["anchored"] == "yes":
        paths[4] = general | {"roof_too_steep": steep}
    elif d >= 15.0:
        paths[1] = general | {"roof_too_steep": steep}
    else:
        if d >= 9.0:
            paths[2] = general | {
                "roof_too_steep": tangent > 0.75 / 12.0 * (1.0 + 1e-9),
                "tank_too_low": v["shell_height"] < 9.0,
                "details_missing": details,
            }
        paths[3] = general | {
            "roof_too_steep": steep,
            "analysis_missing": v["elastic_analysis"] == "no",
            "details_missing": details,
        }
    met = [number for number, checks in paths.items() if not any(checks.values())]
    if not met:
        # Report the path with the fewest open points.
        closest = min(paths.values(), key=lambda checks: sum(checks.values()))
        for code, failed in closest.items():
            if failed:
                ctx.warn(code, texts[code])
    elif met[0] == 4:
        ctx.warn("anchors_for_failure", "Design the anchors and their counterweight for 3 times the failure pressure.")
    return {
        "frangible": float(met[0]) if met else 0.0,
        "area_limit": limit,
        "utilization": 100.0 * v["joint_area"] / limit,
        "slope_angle": math.degrees(math.atan(tangent)),
        "lift_pressure": 4.0 * v["shell_weight"] / (math.pi * d**2),
    }


register(
    Calculation(
        id=CALC_ID,
        name="API 650 frangible roof joint",
        version="1.0.0",
        summary=(
            "Whether the roof-to-shell joint of a storage tank counts as frangible, so that it tears before the bottom joint when "
            "the tank is over-pressured, and the largest joint area allowed for it."
        ),
        keywords=(
            "frangible roof",
            "weak roof-to-shell joint",
            "frangible joint area limit",
            "emergency venting tank roof",
            "弱顶结构",
            "易碎顶",
            "罐顶弱连接",
            "弱顶储罐",
        ),
        inputs=(
            DIAMETER,
            positive("shell_height", "Height of the shell.", "m", "H_s"),
            positive(
                "roof_slope",
                "Slope of the roof at the top angle as rise over run, for example 0.0625 for 1:16.",
                None,
                "s",
            ),
            positive(
                "joint_area",
                "Area of all parts at the roof-to-shell joint, with nominal thicknesses, from mechanical/T-4003.",
                "mm**2",
                "A",
            ),
            positive(
                "shell_weight", "Weight of the shell and of the framing it carries, without roof plates.", "kN", "D_LS"
            ),
            positive("yield_strength", "Smallest yield strength of the parts at the joint.", "MPa", "F_y"),
            positive("weld_size", "Leg of the fillet weld between roof plate and top angle.", "mm", "z_w"),
            _flag("roof_attached", "Roof plates are fixed to the rafters.", "the usual loose roof plates"),
            _flag("anchored", "The tank has mechanical anchors.", "a self-anchored tank"),
            _flag(
                "flexible_details",
                "The bottom is butt-welded and nozzles and pipes allow 100 mm of uplift.",
                "not confirmed",
            ),
            _flag(
                "elastic_analysis",
                "An elastic analysis shows the bottom joint 1.5 times (empty) and 2.5 times (full) as strong as the top joint.",
                "not confirmed",
            ),
        ),
        outputs=(
            Output("frangible", "0 = not frangible, 1 to 4 = frangible by rule a, b, c or d of 5.10.2.6.", "1", "k"),
            Output("area_limit", "Largest area of the joint.", "mm**2", "A_max"),
            Output("utilization", "Existing over largest area.", "percent", "η"),
            Output("slope_angle", "Slope of the roof as an angle.", "deg", "θ"),
            Output("lift_pressure", "Pressure that lifts the empty shell.", "kPa", "P_L"),
        ),
        formulas=(
            "A_max = D_LS/(2·π·F_y·tan θ), tan θ = s, η = A/A_max, A < A_max",
            "Every rule: loose roof plates, one top fillet weld of at most 5 mm, A < A_max",
            "Rule a: no anchors, D ≥ 15 m, s ≤ 2/12",
            "Rule b: no anchors, 9 m ≤ D < 15 m, H_s ≥ 9 m, s ≤ 0.75/12, butt-welded bottom, details for 100 mm of uplift",
            "Rule c: no anchors, D < 15 m, s ≤ 2/12, elastic analysis, butt-welded bottom, details for 100 mm of uplift",
            "Rule d: with anchors, s ≤ 2/12, anchors for 3 times the failure pressure",
            "P_L = 4·D_LS/(π·D²)",
        ),
        assumptions=(
            "The joint is one of details a to e of Figure F-2.",
            "Nominal thicknesses: the roof has to be frangible in the new state.",
        ),
        limitations=(
            OTHER_EDITIONS,
            "A frangible roof only relieves a fire outside the tank, not a fire inside, a chemical reaction or overfilling.",
            "Rule d is read so that anchored tanks of any diameter need every point of rule a except the diameter.",
        ),
        sources=(api650("5.10.2.6 and Figure F-2", "The four ways to a frangible roof and the limit of the area."),),
        related=("mechanical/T-4003", "mechanical/T-4006", "mechanical/T-5103"),
        formula=_formula,
    )
)

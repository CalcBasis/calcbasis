"""mechanical/R-2514 — Sideways buckling of a slender beam (EN 1992-1-1)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._abroad import (
    SCOPE_EN,
    en1992,
)
from ._beam import (
    statics,
)

CALC_ID = "mechanical/R-2514"


def _formula(v, ctx):
    lasting = v["situation"] == "persistent"
    factor, deepest = (50.0, 2.5) if lasting else (70.0, 3.5)
    height, width, held = v["height"], v["flange_width"], v["restraint_distance"] * 1000.0
    if v["restraint_distance"] > v["length"] * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: restraint_distance is above the length of the beam.",
            hint="It is the distance between points where the beam cannot twist.",
        )
    slim = height / width
    limit = factor / slim ** (1.0 / 3.0)
    ratio = held / width
    bow = v["length"] * 1000.0 / 300.0
    result = {
        "slenderness": ratio,
        "slenderness_limit": limit,
        "depth_ratio": slim,
        "depth_ratio_limit": deepest,
        "longest_distance": limit * width / 1000.0,
        "least_width": max((held * height ** (1.0 / 3.0) / factor) ** 0.75, height / deepest),
        "bow": bow,
        "utilization": 100.0 * max(ratio / limit, slim / deepest),
    }
    if v["line_load"] is not None:
        result["end_torsion"] = v["line_load"] * v["length"] / 2.0 * (2.0 / 3.0) * bow / 1000.0
    if ratio > limit * (1.0 + 1e-9) or slim > deepest * (1.0 + 1e-9):
        ctx.warn(
            "second_order",
            "The beam is too slender to leave out second order effects. Check the sideways buckling, or hold the beam at more points.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Sideways buckling of a slender beam (EN 1992-1-1)",
        version="1.0.0",
        summary="Whether second order effects from the sideways buckling of a slender concrete beam may be left out, the least width of its top flange for that, and the sideways bow to assume, to EN 1992-1-1, 5.9.",
        keywords=(
            "lateral instability",
            "lateral buckling",
            "slender beam",
            "precast beam",
            "erection",
            "transport",
            "imperfection",
            "EN 1992-1-1",
            "Eurocode 2",
            "欧标",
            "细长梁",
            "侧向失稳",
            "侧向屈曲",
            "吊装",
        ),
        inputs=(
            Param(
                "situation",
                "persistent: the beam in the finished building. transient: the beam while it is moved or set up.",
                kind="choice",
                choices=("persistent", "transient"),
            ),
            positive("length", "Whole length of the beam.", "m", "l"),
            positive("restraint_distance", "Distance between points where the beam cannot twist.", "m", "l_0t"),
            positive("height", "Whole height of the beam in the middle part of this distance.", "mm", "h"),
            positive("flange_width", "Width of the flange in compression.", "mm", "b"),
            positive(
                "line_load", "Design load along the beam, for the torsion from the sideways bow.", "kN/m", "q", False
            ),
        ),
        outputs=(
            Output("slenderness", "Distance between the restraints over the width.", "1", "λ_b"),
            Output("slenderness_limit", "Its limit.", "1", "λ_lim"),
            Output("depth_ratio", "Height over width.", "1", "k_h"),
            Output("depth_ratio_limit", "Its limit.", "1", "k_lim"),
            Output("utilization", "The worse of the two ratios over its limit.", "percent", "η"),
            Output("longest_distance", "Longest distance between the restraints for this section.", "m", "l_max"),
            Output("least_width", "Least width of the flange for this height and distance.", "mm", "b_min"),
            Output("bow", "Sideways bow to assume for a beam that is not braced.", "mm", "e_i"),
            Output("end_torsion", "Torsion at each end from the load on the bowed beam.", "kN*m", "T_e"),
        ),
        formulas=(
            "λ_b = l_0t/b, k_h = h/b",
            "persistent: λ_lim = 50/(h/b)^(1/3), k_lim = 2.5",
            "transient: λ_lim = 70/(h/b)^(1/3), k_lim = 3.5",
            "l_max = λ_lim·b",
            "b_min = max{[l_0t·h^(1/3)/K]^(3/4), h/k_lim}, K = 50 or 70",
            "e_i = l/300",
            "T_e = (q·l/2)·(2/3)·e_i",
        ),
        assumptions=(
            "The bow is a parabola with its ends in line, so its mean is two thirds of its middle value.",
            "The load follows the bow and acts straight down, and both ends hold the beam against twist.",
        ),
        limitations=(
            SCOPE_EN,
            "When a limit is broken the page does not check the buckling itself. That needs a second order calculation.",
            "The torsion counts the bow only. The beam bends further out under load, and the load may sit off the middle by itself.",
            "Lifting on slings is a different case, because the slings do not stop the beam from tilting.",
        ),
        sources=(
            en1992("5.9, Expressions (5.40a) and (5.40b)", "Limits and the bow."),
            statics,
        ),
        related=(
            "mechanical/R-8301",
            "mechanical/R-2505",
            "mechanical/R-2503",
        ),
        formula=_formula,
    )
)

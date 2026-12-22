"""mechanical/T-6006 — anchorage ratio of a tank without anchors in an earthquake."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import DIAMETER, GRAVITY_INPUT, OTHER_EDITIONS, api650, optional_zero, positive
from ._seismic import LEVEL, RINGWALL_MOMENT, VERTICAL

CALC_ID = "mechanical/T-6006"


def _formula(v, ctx):
    d, level = v["diameter"], v["liquid_level"]
    vertical = v["vertical_acceleration"]
    gravity = v["specific_gravity"] * (1.0 - 0.4 * vertical)
    weight = (v["shell_weight"] + v["roof_weight"]) / (math.pi * d)
    plate, strength = v["annular_thickness"], v["annular_yield"]
    by_plate = 99.0 * plate * math.sqrt(strength * level * gravity)
    limit = 201.1 * level * d * gravity
    width = 0.01723 * plate * math.sqrt(strength / (level * gravity))
    if by_plate > limit:
        width = 0.035 * d
    hold = min(by_plate, limit)
    if v["annular_width"] is not None:
        hold = min(hold, 5742.0 * level * gravity * v["annular_width"])
    uplift = v["internal_pressure"] * d / 4.0
    resistance = weight * (1.0 - 0.4 * vertical) + hold / 1000.0 - 0.4 * uplift
    result = {
        "shell_load": weight,
        "liquid_load": hold / 1000.0,
        "pressure_uplift": uplift,
        "ring_width": min(max(0.45, width), 0.035 * d),
    }
    if resistance <= 0.0:
        ctx.warn(
            "no_resistance", "The internal pressure lifts the shell without an earthquake. The tank needs anchors."
        )
        return result | {"state": 3.0}
    ratio = v["ringwall_moment"] / (d**2 * resistance)
    if ratio > 1.54:
        ctx.warn(
            "anchors_needed",
            "The tank is not stable. Use a thicker annular plate, if it is not yet at its limit, or anchors.",
        )
    if v["shell_thickness"] is not None and plate > v["shell_thickness"]:
        ctx.warn(
            "plate_above_shell",
            "The annular plate may not count for more than the corroded thickness of the bottom shell course.",
        )
    return result | {
        "anchorage_ratio": ratio,
        "utilization": 100.0 * ratio / 1.54,
        "state": 1.0 if ratio <= 0.785 else 2.0 if ratio <= 1.54 else 3.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Seismic anchorage ratio of an unanchored tank",
        version="1.0.0",
        summary=(
            "Whether a storage tank stays stable in an earthquake without anchors, from the overturning moment, the weight of the "
            "shell and the liquid that the annular plate holds down, with the width of that plate."
        ),
        keywords=(
            "anchorage ratio J",
            "self-anchored tank earthquake",
            "tank uplift earthquake",
            "annular plate seismic",
            "锚固比",
            "自锚固储罐",
            "储罐地震提离",
            "地震 边缘板宽度",
        ),
        inputs=(
            RINGWALL_MOMENT,
            DIAMETER,
            LEVEL,
            GRAVITY_INPUT,
            positive("shell_weight", "Weight of the shell and what is fixed to it.", "kN", "W_s"),
            optional_zero(
                "roof_weight",
                "Part of the roof weight, with 10 % of the snow load, that rests on the shell.",
                "kN",
                "W_rs",
                "not counted, on the safe side",
            ),
            positive("annular_thickness", "Corroded thickness of the bottom plate under the shell.", "mm", "t_a"),
            positive("annular_yield", "Yield strength of this plate.", "MPa", "F_y"),
            positive(
                "annular_width",
                "Width of this plate inside the shell, if it is smaller than the ring width found here.",
                "m",
                "L_s",
                required=False,
            ),
            positive(
                "shell_thickness",
                "Corroded thickness of the bottom shell course, for a check.",
                "mm",
                "t_s",
                required=False,
            ),
            VERTICAL,
            optional_zero(
                "internal_pressure", "Design pressure above the liquid.", "kPa", "P_i", "tank without internal pressure"
            ),
        ),
        outputs=(
            Output("anchorage_ratio", "Anchorage ratio.", "1", "J"),
            Output("state", "1 = no uplift, 2 = uplift but stable, 3 = not stable without anchors.", "1", "k"),
            Output("utilization", "Anchorage ratio over its limit of 1.54.", "percent", "η"),
            Output("shell_load", "Weight of shell and roof along the shell.", "kN/m", "w_t"),
            Output("liquid_load", "Liquid that holds the shell down.", "kN/m", "w_a"),
            Output("pressure_uplift", "Uplift by the internal pressure.", "kN/m", "w_int"),
            Output("ring_width", "Width inside the shell of a plate that is thicker than the bottom.", "m", "L"),
        ),
        formulas=(
            "G_e = G·(1 − 0.4·A_v), w_t = (W_s + W_rs)/(π·D), w_int = P_i·D/4",
            "w_a = min(99·t_a·√(F_y·H·G_e), 201.1·H·D·G_e) in N/m, t_a in mm, F_y in MPa, H and D in m",
            "w_a ≤ 5742·H·G_e·L_s for a narrower plate",
            "J = M_rw/(D²·(w_t·(1 − 0.4·A_v) + w_a − 0.4·w_int))",
            "k = 1 for J ≤ 0.785, 2 for J ≤ 1.54, 3 above, η = J/1.54",
            "L = 0.01723·t_a·√(F_y/(H·G_e)), or 0.035·D if the limit of w_a counts; at least 0.45 m, at most 0.035·D",
        ),
        assumptions=(
            "The shell lifts on one side and takes along a strip of the bottom plate with the liquid on it.",
            "The foundation is firm under the whole edge.",
        ),
        limitations=(
            OTHER_EDITIONS,
            "A self-anchored tank also has to pass the shell compression check, see mechanical/T-6007, and its pipes must follow the uplift.",
        ),
        sources=(
            api650(
                "Appendix E, E.6.2.1.1",
                "Anchorage ratio, its limits and the annular plate in SI units; Annex EC, example 5.",
            ),
        ),
        related=("mechanical/T-6004", "mechanical/T-6007", "mechanical/T-6008", "mechanical/T-6011"),
        formula=_formula,
    )
)

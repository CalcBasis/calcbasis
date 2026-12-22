"""mechanical/T-6008 — anchors of a tank in an earthquake."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import DIAMETER, OTHER_EDITIONS, api650, optional_zero, positive
from ._seismic import RINGWALL_MOMENT, VERTICAL

CALC_ID = "mechanical/T-6008"


def _formula(v, ctx):
    d, count, strength = v["diameter"], v["anchors"], v["anchor_yield"]
    uplift = (
        1.273 * v["ringwall_moment"] / d**2
        - v["shell_load"] * (1.0 - 0.4 * v["vertical_acceleration"])
        + v["internal_pressure"] * d / 4.0
    )
    load = max(uplift, 0.0) * math.pi * d / count
    area = 1000.0 * load / (0.8 * strength)
    spacing = math.pi * d / count
    result = {
        "uplift": uplift,
        "anchor_load": load,
        "required_area": area,
        "anchor_spacing": spacing,
        "fewest_anchors": float(max(6, math.ceil(math.pi * d / 3.0 * (1.0 - 1e-12)))),
        "allowable_stress": 0.8 * strength,
    }
    if uplift <= 0.0:
        ctx.warn("no_uplift", "The weight holds the shell down. The anchors get no load in the earthquake.")
    if count < result["fewest_anchors"]:
        ctx.warn("too_few_anchors", "API 650 asks for at least six anchors and for no more than 3 m between them.")
    if v["anchor_area"] is not None:
        result["attachment_load"] = min(strength * v["anchor_area"] / 1000.0, 3.0 * load)
        result["utilization"] = 100.0 * area / v["anchor_area"]
        if area > v["anchor_area"] * (1.0 + 1e-9):
            ctx.warn("anchor_too_small", f"Each anchor needs {area:.4g} mm² at the root, more than given.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Seismic load of tank anchors",
        version="1.0.0",
        summary=(
            "Uplift along the shell of an anchored storage tank in an earthquake, load and root area of each anchor and the load for "
            "chair and embedment, by Appendix E of API 650."
        ),
        keywords=(
            "tank anchor bolt earthquake",
            "seismic anchor load tank",
            "anchor attachment design load",
            "mechanically anchored tank",
            "储罐地震锚栓",
            "地震 锚栓拉力",
            "储罐地脚螺栓 抗震",
        ),
        inputs=(
            RINGWALL_MOMENT,
            DIAMETER,
            positive("shell_load", "Weight of shell and roof along the shell, from mechanical/T-6006.", "kN/m", "w_t"),
            positive("anchors", "Number of anchors, equally spaced.", None, "n_A", hard_max=1000.0),
            positive("anchor_yield", "Yield strength of the anchors.", "MPa", "F_y"),
            positive("anchor_area", "Corroded root area of one anchor, for a check.", "mm**2", "A_b", required=False),
            VERTICAL,
            optional_zero(
                "internal_pressure",
                "Internal pressure that acts with the earthquake.",
                "kPa",
                "P_i",
                "tank without internal pressure",
            ),
        ),
        outputs=(
            Output("uplift", "Uplift along the shell; negative where the weight is larger.", "kN/m", "w_AB"),
            Output("anchor_load", "Design load of one anchor.", "kN", "P_AB"),
            Output("required_area", "Smallest root area of one anchor.", "mm**2", "A_req"),
            Output("attachment_load", "Design load of chair, embedment and weld to the shell.", "kN", "P_A"),
            Output("utilization", "Needed over given root area.", "percent", "η"),
            Output("anchor_spacing", "Distance between the anchors along the shell.", "m", "s"),
            Output("fewest_anchors", "Smallest number of anchors.", "1", "n_min"),
            Output("allowable_stress", "Allowable tension of the anchor.", "MPa", "σ_all"),
        ),
        formulas=(
            "w_AB = 1.273·M_rw/D² − w_t·(1 − 0.4·A_v) + P_i·D/4",
            "P_AB = w_AB·π·D/n_A, s = π·D/n_A, n_min = max(6, π·D/3 m rounded up)",
            "σ_all = 0.8·F_y, A_req = P_AB/σ_all, η = A_req/A_b",
            "P_A = min(F_y·A_b, 3·P_AB)",
        ),
        assumptions=(
            "The shell stays round and the anchors share the uplift like bolts of a circular flange.",
            "The liquid does not count against the uplift, as the standard asks.",
        ),
        limitations=(
            OTHER_EDITIONS,
            "Other load cases, such as wind and pressure, are in mechanical/T-5103.",
            "Bolts need a corroded shank of at least 25 mm. Hooked bolts are not allowed where the tank is designed for earthquakes.",
            "The local stress in the shell at the anchor may not exceed 170 MPa; it needs its own check.",
        ),
        sources=(api650("Appendix E, E.6.2.1.2 and E.7.1.2", "Anchor uplift, loads, allowable stress and spacing."),),
        related=("mechanical/T-6004", "mechanical/T-6006", "mechanical/T-5103"),
        formula=_formula,
    )
)

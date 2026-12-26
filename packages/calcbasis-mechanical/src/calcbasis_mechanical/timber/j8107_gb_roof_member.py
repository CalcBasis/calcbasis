"""mechanical/J-8107 — rafter, batten or roof board (GB 50005)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GB_SCOPE, gb50005, missing

CALC_ID = "mechanical/J-8107"


def _formula(v, ctx):
    span, width, depth = v["span"], v["width"], v["depth"]
    if v["dead_load"] + v["live_load"] + v["worker_load"] == 0.0:
        raise missing(CALC_ID, "there is no load.", "Give the loads on the member.")
    angle = math.radians(v["roof_angle"])
    across, down = math.cos(angle), math.sin(angle) if v["member"] == "batten" else 0.0
    strong = width * depth**2 / 6.0 * v["bending_strength"] / 1e6
    weak = depth * width**2 / 6.0 * v["bending_strength"] / 1e6
    covered = (v["dead_load"] + v["live_load"]) * span**2 / 8.0
    worker = v["dead_load"] * span**2 / 8.0 + v["worker_load"] * span / 4.0
    use = across / strong + down / weak
    first = covered * use
    second = worker * use / 1.2 if v["worker_load"] > 0.0 else 0.0
    largest = max(covered, worker if v["worker_load"] > 0.0 else 0.0)
    sag = 0.0
    if v["service_load"] > 0.0:
        if v["modulus"] is None:
            raise missing(CALC_ID, "the deflection needs modulus.", "Give the modulus of elasticity.")
        whole = 5.0 * v["service_load"] * (1000.0 * span) ** 4 / (384.0 * v["modulus"])
        sag = math.hypot(whole * across * 12.0 / (width * depth**3), whole * down * 12.0 / (depth * width**3))
    limit = 1000.0 * span / v["limit_ratio"]
    if max(first, second) > 1.0 + 1e-9:
        ctx.warn("overloaded", "The member is not strong enough.")
    if sag > limit * (1.0 + 1e-9):
        ctx.warn("too_soft", "The deflection is above its limit.")
    return {
        "utilization": max(first, second),
        "roof_utilization": first,
        "worker_utilization": second,
        "normal_moment": largest * across,
        "slope_moment": largest * down,
        "deflection": sag,
        "deflection_utilization": sag / limit,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Rafter, batten or roof board (GB 50005)",
        version="1.0.0",
        summary="Bending and deflection of the small members under a roof covering, under dead and live or snow load and under dead load with a worker on the roof.",
        keywords=(
            "rafter",
            "batten",
            "roof board",
            "roof sheathing",
            "construction load",
            "椽条",
            "挂瓦条",
            "屋面板",
            "施工荷载",
            "受弯",
            "GB 50005",
            "timber",
            "木结构",
        ),
        inputs=(
            Param(
                "member",
                "rafter: spans down the slope. batten: spans along the eaves and bends in both directions. board: spans along the eaves, held in its plane.",
                kind="choice",
                choices=("rafter", "batten", "board"),
            ),
            Param("roof_angle", "Slope of the roof.", unit="deg", symbol="α", hard_min=0.0, hard_max=75.0),
            Param("span", "Span along the member.", unit="m", symbol="l", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "width",
                "Width of the section, along the roof surface.",
                unit="mm",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "depth",
                "Depth of the section, at right angles to the roof.",
                unit="mm",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bending_strength",
                "Design bending strength, with its adjustments.",
                unit="MPa",
                symbol="f_m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "dead_load",
                "Design dead load, vertical, per length of the member.",
                unit="kN/m",
                symbol="q_G",
                hard_min=0.0,
            ),
            Param(
                "live_load",
                "Design live or snow load, vertical, per length of the member, the larger one.",
                unit="kN/m",
                symbol="q_Q",
                hard_min=0.0,
            ),
            Param(
                "worker_load",
                "Design load of a worker with tools in the middle of the span.",
                unit="kN",
                symbol="P_c",
                required=False,
                default=0.0,
                default_reason="no check for construction",
                hard_min=0.0,
            ),
            Param(
                "service_load",
                "Characteristic dead with live or snow load per length. Brings the deflection.",
                unit="kN/m",
                symbol="q_k",
                required=False,
                default=0.0,
                default_reason="no deflection wanted",
                hard_min=0.0,
            ),
            Param(
                "modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "limit_ratio",
                "Span over the largest deflection.",
                symbol="l/w",
                required=False,
                default=150.0,
                default_reason="rafters in Table 4.3.15",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "U"),
            Output("roof_utilization", "Utilization with dead and live or snow load.", "1", "U_1"),
            Output(
                "worker_utilization", "Utilization with dead load and worker, with 1.2 times the strength.", "1", "U_2"
            ),
            Output("normal_moment", "Largest moment at right angles to the roof.", "kN*m", "M_x"),
            Output("slope_moment", "The moment that goes with it in the plane of the roof.", "kN*m", "M_y"),
            Output(
                "deflection",
                "Deflection at right angles to the roof, for a batten in both directions together.",
                "mm",
                "w",
            ),
            Output("deflection_utilization", "Deflection over its limit.", "1", "U_w"),
        ),
        formulas=(
            "M = q·cos α·l²/8 + P_c·cos α·l/4",
            "batten: M_y with sin α in place of cos α",
            "U = M_x/(W_x·f_m) + M_y/(W_y·f_m)",
            "with a worker f_m rises by 1.2",
            "w = 5·q_k·cos α·l⁴/(384·E·I) ≤ l/150",
        ),
        assumptions=(
            "The member is a simple beam. One that runs over three rafters is a little stronger.",
            "Loads are vertical and given per length along the member, so snow per plan area is multiplied by cos α first.",
        ),
        limitations=(
            GB_SCOPE,
            "GB 50009 or GB 55001 gives the load of a worker. Without a limit for battens and boards in Table 4.3.15 that of rafters is the default.",
            "Wind suction needs a check of the nails.",
        ),
        sources=(
            gb50005("7.4.2, 5.2.7, Tables 4.3.9-1 and 4.3.15", "Load cases of the roof members and the factor 1.2."),
        ),
        related=(
            "mechanical/J-6105",
            "mechanical/J-6101",
            "mechanical/J-6104",
        ),
        formula=_formula,
    )
)

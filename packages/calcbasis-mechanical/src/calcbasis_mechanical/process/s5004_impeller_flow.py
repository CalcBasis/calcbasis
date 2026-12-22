"""mechanical/S-5004 — pumping rate of an agitator."""

from __future__ import annotations

import math

from calcbasis import Calculation, Check, Output, register

from ._common import GRENVILLE, MECHANICS, SCALE_UP_GUIDE, positive

CALC_ID = "mechanical/S-5004"


def _formula(v, ctx):
    n, d = v["speed"] / 60.0, v["impeller_diameter"] / 1000.0
    flow = v["flow_number"] * n * d**3
    out = {"pumping_rate": 3600.0 * flow, "tip_speed": math.pi * n * d}
    if v["tank_diameter"] is not None:
        out["bulk_velocity"] = 4.0 * flow / (math.pi * (v["tank_diameter"] / 1000.0) ** 2)
    if v["liquid_volume"] is not None:
        out["turnover_time"] = v["liquid_volume"] / flow
        out["turnovers"] = 60.0 / out["turnover_time"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pumping rate and turnover time of an agitator",
        version="1.0.0",
        summary=(
            "Flow that an impeller moves, from its flow number, speed and diameter, with the mean velocity in the "
            "tank, the tip speed and the time in which the contents pass the impeller once."
        ),
        keywords=(
            "impeller pumping rate",
            "flow number",
            "pumping number",
            "turnover time tank",
            "agitator tip speed",
            "bulk velocity mixing",
            "排量准数",
            "搅拌循环量",
            "叶端线速度",
            "循环时间",
            "翻罐次数",
        ),
        inputs=(
            positive(
                "flow_number",
                "Flow number of the impeller. In turbulent flow about 0.63 to 0.72 for a disc (Rushton) turbine, 0.79 "
                "for a pitched blade turbine and 0.55 for a hydrofoil.",
                "1",
                "N_Q",
            ),
            positive("impeller_diameter", "Diameter of the impeller.", "mm", "D"),
            positive("speed", "Speed of the impeller.", "rpm", "N"),
            positive(
                "tank_diameter", "Inside diameter of the tank, for the mean velocity.", "mm", "T_k", required=False
            ),
            positive("liquid_volume", "Liquid in the tank, for the turnover time.", "m**3", "V", required=False),
        ),
        checks=(
            Check(
                "impeller_fits",
                "hard",
                "The impeller must be smaller than the tank",
                lambda v: v["tank_diameter"] is None or v["impeller_diameter"] < v["tank_diameter"],
                hint="Check whether the two diameters were swapped.",
            ),
        ),
        outputs=(
            Output("pumping_rate", "Flow through the impeller.", "m**3/h", "Q"),
            Output("tip_speed", "Speed of the blade tips.", "m/s", "u_t"),
            Output("bulk_velocity", "Pumping rate over the cross-section of the tank.", "m/s", "v_b"),
            Output("turnover_time", "Time in which the contents pass the impeller once.", "s", "t_c"),
            Output("turnovers", "Turnovers per minute.", "1/min", "n_c"),
        ),
        formulas=(
            "Q = N_Q·N·D³",
            "u_t = π·N·D",
            "v_b = 4·Q/(π·T_k²)",
            "t_c = V/Q, n_c = 1/t_c",
        ),
        assumptions=(("Turbulent flow in a baffled tank, so that the flow number is constant."),),
        limitations=(
            ("The liquid the jet drags along is not counted; the total circulation is larger."),
            ("One turnover does not mean mixed: blending takes several."),
        ),
        sources=(
            GRENVILLE,
            SCALE_UP_GUIDE,
            MECHANICS,
        ),
        related=(
            "mechanical/S-5001",
            "mechanical/S-5011",
            "mechanical/S-5006",
        ),
        formula=_formula,
    )
)

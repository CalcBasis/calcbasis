"""mechanical/F-3003 — speed, flow and stroke time of a hydraulic cylinder."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import BORE, CFI_FORMULAS, NPTEL_CYLINDERS, ROD, ROD_FITS, areas, exactly_one

CALC_ID = "mechanical/F-3003"


def _formula(v, ctx):
    a1, a2, _ = areas(v["bore_diameter"], v["rod_diameter"])
    out = {"piston_area": a1, "annulus_area": a2}
    which = exactly_one(
        CALC_ID,
        v,
        ("flow", "speed"),
        "Give the flow to get the speeds, or the wanted speed to get the flow it needs in each direction.",
    )
    if which == "flow":
        extend, retract = v["flow"] / (6.0 * a1), v["flow"] / (6.0 * a2)
        out["extend_speed"], out["retract_speed"] = extend, retract
    else:
        extend = retract = v["speed"]
        out["extend_flow"], out["retract_flow"] = 6.0 * a1 * extend, 6.0 * a2 * retract
    if v["stroke"] is not None:
        out["extend_time"] = v["stroke"] / (1000.0 * extend)
        out["retract_time"] = v["stroke"] / (1000.0 * retract)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Hydraulic cylinder speed, required flow and stroke time",
        version="1.0.0",
        summary=(
            "Extending speed Q/A_1 and retracting speed Q/A_2 of a hydraulic cylinder for a given flow, or the flow "
            "each direction needs for a wanted speed, and the time for the stroke."
        ),
        keywords=(
            "hydraulic cylinder speed",
            "extension speed",
            "retraction speed",
            "cylinder flow",
            "cycle time",
            "stroke time",
            "液压缸速度",
            "油缸速度",
            "所需流量",
            "行程时间",
        ),
        inputs=(
            BORE,
            ROD,
            Param(
                "flow",
                "Flow into the cylinder, when the speed is wanted.",
                unit="L/min",
                symbol="Q",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "speed",
                "Wanted speed of the rod, when the flow is wanted.",
                unit="m/s",
                symbol="v",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "stroke",
                "Stroke, for the time.",
                unit="mm",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("extend_speed", "Extending speed.", "m/s", "v_1"),
            Output("retract_speed", "Retracting speed.", "m/s", "v_2"),
            Output("extend_flow", "Flow needed to extend at the wanted speed.", "L/min", "Q_1"),
            Output("retract_flow", "Flow needed to retract at the wanted speed.", "L/min", "Q_2"),
            Output("extend_time", "Time to extend over the stroke.", "s", "t_1"),
            Output("retract_time", "Time to retract over the stroke.", "s", "t_2"),
            Output("piston_area", "Piston area.", "cm**2", "A_1", intermediate=True),
            Output("annulus_area", "Annulus area.", "cm**2", "A_2", intermediate=True),
        ),
        formulas=(
            "v_1 = Q/A_1, v_2 = Q/A_2",
            "Q_1 = v·A_1, Q_2 = v·A_2",
            "t_1 = L/v_1, t_2 = L/v_2",
        ),
        assumptions=("All of the flow enters the cylinder: leakage past the piston seal is neglected.",),
        limitations=("Constant speed; acceleration, deceleration and cushioning make the real stroke longer.",),
        checks=(ROD_FITS,),
        sources=(NPTEL_CYLINDERS, CFI_FORMULAS),
        related=("mechanical/F-3001", "mechanical/F-3002", "mechanical/F-3004"),
        formula=_formula,
    )
)

"""mechanical/M-6006 — elastic creep and real speed ratio of a friction belt."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive

CALC_ID = "mechanical/M-6006"

CREEP = Source(
    title="Elastic creep of a belt",
    license_status="own_derivation",
    note="In steady running the same mass of belt passes every point per second, so the belt speed is proportional to "
    "1 + ε. The belt has the speed of the driver on the tight side and of the driven pulley on the slack side: "
    "v_2/v_1 = (1 + T_2/EA)/(1 + T_1/EA).",
)


def _formula(v, ctx):
    tight, slack, stiffness = v["tight_side_tension"], v["slack_side_tension"], v["belt_stiffness"]
    if slack > tight:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the slack side tension ({slack:g} N) is above the tight side tension ({tight:g} N).",
            hint="Swap the two tensions.",
        )
    creep = (tight - slack) / (stiffness + tight)
    thickness = v["belt_thickness"]
    driver, driven = v["driver_diameter"] + thickness, v["driven_diameter"] + thickness
    speed_in = math.pi * driver * v["driver_speed"] / 60000.0
    speed_out = speed_in * (1.0 - creep)
    output = 60000.0 * speed_out / (math.pi * driven)
    if tight / stiffness > 0.05:
        ctx.warn(
            "large_strain",
            f"The belt stretches by {100.0 * tight / stiffness:.3g} % on the tight side. Check the belt stiffness; most "
            "belts are no longer linear there.",
        )
    return {
        "driven_speed": output,
        "creep": 100.0 * creep,
        "real_ratio": v["driver_speed"] / output,
        "ratio_without_creep": driven / driver,
        "belt_speed_tight": speed_in,
        "belt_speed_slack": speed_out,
        "creep_loss": (tight - slack) * (speed_in - speed_out),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Belt creep and real speed ratio",
        version="1.0.0",
        summary=(
            "Speed of the driven pulley of a flat belt or V-belt under load: elastic creep from the stretch of the belt, "
            "the real speed ratio and the power lost by creep."
        ),
        keywords=(
            "belt creep",
            "elastic creep",
            "belt slip",
            "real speed ratio",
            "driven pulley speed",
            "speed loss",
            "弹性滑动",
            "滑动率",
            "实际传动比",
            "从动轮转速",
            "带传动",
        ),
        inputs=(
            positive("driver_speed", "Speed of the driving pulley.", "rpm", "n_1"),
            positive("driver_diameter", "Diameter of the driving pulley.", "mm", "d_1"),
            positive("driven_diameter", "Diameter of the driven pulley.", "mm", "d_2"),
            Param("tight_side_tension", "Tension on the tight side.", unit="N", symbol="T_1", hard_min=0.0),
            Param("slack_side_tension", "Tension on the slack side.", unit="N", symbol="T_2", hard_min=0.0),
            positive(
                "belt_stiffness",
                "Tensile stiffness E·A of the belt: force for a stretch of 100 %, from the belt maker. A force at 1 % "
                "stretch has to be multiplied by 100.",
                "N",
                "EA",
            ),
            Param(
                "belt_thickness",
                "Thickness of a flat belt, whose neutral line runs half a thickness above the pulley. Zero when the "
                "diameters are pitch diameters.",
                unit="mm",
                symbol="t",
                default=0.0,
                default_reason="diameters measured at the neutral line of the belt",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("driven_speed", "Speed of the driven pulley under load.", "rpm", "n_2"),
            Output("creep", "Creep: loss of speed from the stretch of the belt.", "percent", "s"),
            Output("real_ratio", "Speed ratio under load.", "1", "i"),
            Output("ratio_without_creep", "Speed ratio without load.", "1", "i_0"),
            Output("belt_speed_tight", "Belt speed on the tight side.", "m/s", "v_1"),
            Output("belt_speed_slack", "Belt speed on the slack side.", "m/s", "v_2"),
            Output("creep_loss", "Power lost by creep.", "W", "P_s"),
        ),
        formulas=(
            "v_1 = π·(d_1 + t)·n_1/60",
            "s = (T_1 − T_2)/(EA + T_1)",
            "v_2 = v_1·(1 − s)",
            "n_2 = 60·v_2/[π·(d_2 + t)]",
            "i = n_1/n_2, i_0 = (d_2 + t)/(d_1 + t)",
            "P_s = (T_1 − T_2)·(v_1 − v_2)",
        ),
        assumptions=(
            "The belt follows Hooke's law and does not slip as a whole.",
            "The belt moves with the driver on the tight side and with the driven pulley on the slack side.",
        ),
        limitations=(
            "Gross slip of a belt that is too loose is not covered; check it with mechanical/M-6005.",
            "V-belts also sink deeper into the groove under load, which changes the ratio a little more.",
            "Losses from bending, wedging and bearing friction are not included.",
        ),
        sources=(CREEP,),
        related=("mechanical/M-6003", "mechanical/M-6005"),
        formula=_formula,
    )
)

"""mechanical/N-4114 — smoke exhaust of a garage."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GB_50067

CALC_ID = "mechanical/N-4114"


def _formula(v, ctx):
    high = v["clear_height"]
    flow = 40500.0 if high > 9.0 else 30000.0 + 1500.0 * max(high - 3.0, 0.0)
    makeup = v["makeup_share"] * flow
    if v["ramp"] == "no" and v["makeup_share"] < 0.5:
        ctx.warn(
            "too_little_air",
            "Without a car exit to the outdoors the make-up air has to be at least half of the "
            "exhaust (clause 8.2.10).",
        )
    return {
        "zone_flow": flow,
        "zones": math.ceil(v["floor_area"] / 2000.0 - 1e-9),
        "makeup_flow": makeup,
        "duct_area": flow / 3600.0 / (20.0 if v["duct"] == "metal" else 15.0),
        "inlet_area": flow / 3600.0 / 10.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Smoke exhaust and make-up air of a garage (GB 50067)",
        version="1.0.0",
        summary=(
            "Least flow of the smoke exhaust fan of each smoke zone in a garage or motor repair shop after clause "
            "8.2.5 of GB 50067-2014, the number of zones, the make-up air and the size of ducts and inlets."
        ),
        keywords=(
            "garage smoke exhaust",
            "car park smoke control",
            "underground parking smoke zone",
            "smoke make-up air garage",
            "汽车库排烟量",
            "地下车库排烟",
            "修车库排烟",
            "车库补风量",
            "防烟分区 2000平方米",
        ),
        inputs=(
            Param(
                "clear_height",
                "Clear height of the garage.",
                unit="m",
                symbol="H_n",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "floor_area",
                "Floor area of the garage or fire compartment.",
                unit="m**2",
                symbol="A_f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "ramp",
                "Whether the fire compartment has a car exit that leads directly outdoors.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="make-up air needed",
            ),
            Param(
                "duct",
                "Kind of the exhaust duct: metal or smooth non-metal.",
                kind="choice",
                choices=("metal", "other"),
                default="metal",
                default_reason="usual",
            ),
            Param(
                "makeup_share",
                "Make-up air over exhaust.",
                symbol="x_m",
                hard_min=0.0,
                hard_max=1.0,
                default=0.5,
                default_reason="least value of the code",
            ),
        ),
        outputs=(
            Output("zone_flow", "Least flow of the exhaust fan of one zone.", "m**3/h", "V_z"),
            Output("zones", "Least number of smoke zones.", "1", "n_z"),
            Output("makeup_flow", "Make-up air of one zone.", "m**3/h", "V_m"),
            Output("duct_area", "Least section of the exhaust duct.", "m**2", "A_d"),
            Output("inlet_area", "Least area of the exhaust inlets of one zone.", "m**2", "A_i"),
        ),
        formulas=(
            "V_z = 30000 + 1500·(H_n − 3) for 3 m < H_n ≤ 9 m; 30000 up to 3 m; 40500 above 9 m",
            "n_z = A_f/2000, rounded up",
            "V_m = x_m·V_z",
            "A_d = V_z/(3600·v_d), v_d = 20 m/s in metal, 15 m/s in smooth other ducts",
            "A_i = V_z/(3600·10)",
        ),
        assumptions=(
            (
                "The equation repeats the values of the code, which lie on a straight line from 3 to 9 m and are "
                "interpolated between its heights."
            ),
        ),
        limitations=(
            "No point of a zone may be more than 30 m from an exhaust inlet.",
            (
                "Open garages and garages on the first basement below 1000 m² need no smoke exhaust. Whether others "
                "need it follows from GB 55037-2022, which replaced clause 8.2.1."
            ),
            "The daily ventilation is a separate calculation: see mechanical/N-3203.",
        ),
        sources=(GB_50067,),
        related=(
            "mechanical/N-3203",
            "mechanical/N-4107",
            "mechanical/N-4108",
        ),
        formula=_formula,
    )
)

"""mechanical/F-3012 — several pistons on one rod."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import BORE, MECHANICS, ROD, ROD_FITS, areas, efficiency, pressure
from ._oil import positive

CALC_ID = "mechanical/F-3012"


def _formula(v, ctx):
    piston, ring, _ = areas(v["bore_diameter"], v["rod_diameter"])
    n = int(round(v["piston_count"]))
    push, pull = piston + (n - 1) * ring, n * ring
    eta, p = v["cylinder_efficiency"], v["pressure"]
    out = {
        "extend_force": p * push * eta / 100.0,
        "retract_force": p * pull * eta / 100.0,
        "extend_area": push,
        "retract_area": pull,
        "force_gain": push / piston,
        "single_cylinder_bore": 20.0 * math.sqrt(push / math.pi),
    }
    if v["flow"] is not None:
        out["extend_speed"] = v["flow"] / (6.0 * push)
        out["retract_speed"] = v["flow"] / (6.0 * pull)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Tandem cylinder: force and speed of several pistons on one rod",
        version="1.0.0",
        summary=(
            "Pushing and pulling force and speed of a tandem cylinder, whose pistons sit one behind the other on "
            "one rod, and the bore a single cylinder would need for the same force. For oil and for compressed "
            "air."
        ),
        keywords=(
            "tandem cylinder",
            "force multiplying cylinder",
            "pistons on one rod",
            "multi-force cylinder",
            "small bore high force",
            "串联气缸",
            "增力缸",
            "倍力气缸",
            "串联式油缸",
            "多活塞气缸",
        ),
        inputs=(
            BORE,
            ROD,
            Param(
                "piston_count",
                "Pistons on the rod.",
                symbol="n",
                required=False,
                default=2,
                default_reason="usual tandem cylinder",
                hard_min=1.0,
                hard_max=6.0,
                whole=True,
            ),
            pressure("pressure", "Gauge pressure in all chambers.", "p"),
            efficiency(
                "cylinder_efficiency",
                "Efficiency for the friction of the seals.",
                "η",
                required=False,
                default=1.0,
                default_reason="friction left out",
            ),
            positive("flow", "Flow of oil into the cylinder.", "L/min", "Q", required=False),
        ),
        checks=(ROD_FITS,),
        outputs=(
            Output("extend_force", "Pushing force.", "kN", "F_1"),
            Output("retract_force", "Pulling force.", "kN", "F_2"),
            Output("extend_speed", "Extending speed at the flow.", "m/s", "v_1"),
            Output("retract_speed", "Retracting speed at the flow.", "m/s", "v_2"),
            Output("force_gain", "Pushing force over that of one piston.", "1", "i_F"),
            Output("single_cylinder_bore", "Bore of a single cylinder with the same pushing force.", "mm", "D_1"),
            Output("extend_area", "Area that pushes.", "cm**2", "A_1", intermediate=True),
            Output("retract_area", "Area that pulls.", "cm**2", "A_2", intermediate=True),
        ),
        formulas=(
            "A_1 = π/4·[D² + (n − 1)·(D² − d²)]",
            "A_2 = n·π/4·(D² − d²)",
            "F_1 = p·A_1·η, F_2 = p·A_2·η",
            "v_1 = Q/A_1, v_2 = Q/A_2",
            "i_F = A_1/(π·D²/4), D_1 = √(4·A_1/π)",
        ),
        assumptions=(
            ("All pistons have the same bore and the same rod, and all chambers get the pressure."),
            ("The chambers on the other side of the pistons are vented or without pressure."),
        ),
        limitations=(
            ("The cylinder is about as many times longer as it has pistons."),
            ("The rod carries the force of all pistons: check it for strength and buckling with the full force."),
        ),
        sources=(MECHANICS,),
        related=(
            "mechanical/F-3002",
            "mechanical/F-9101",
            "mechanical/F-3010",
            "mechanical/F-3202",
        ),
        formula=_formula,
    )
)

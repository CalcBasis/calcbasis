"""mechanical/Y-7103 — clamping force of a die casting or injection mould."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import FORCE_AREA, GRAVITY, MIT_MOLD, need

CALC_ID = "mechanical/Y-7103"


def _formula(v, ctx):
    if v["slide_area"] > 0.0:
        need(CALC_ID, v, ("lock_angle",), "a slide")
    wedge = math.tan(math.radians(v["lock_angle"])) if v["lock_angle"] is not None else 0.0
    # MPa·cm² = 0.1 kN
    slides = 0.1 * v["pressure"] * v["slide_area"] * wedge
    opening = 0.1 * v["pressure"] * (v["cavities"] * v["cavity_area"] + v["runner_area"]) + slides
    clamping = v["reserve"] * opening
    use = clamping / v["machine_force"] if v["machine_force"] else 0.0
    if use > 1.0:
        ctx.warn("machine_too_small", "The machine cannot give this clamping force.")
    return {
        "opening_force": opening,
        "clamping_force": clamping,
        "clamping_tons": clamping / GRAVITY,
        "slide_force": slides,
        "machine_use": use,
        "allowed_pressure": v["pressure"] * v["machine_force"] / opening if v["machine_force"] else 0.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Clamping force of a die casting or injection mould",
        version="1.0.0",
        summary="Force that opens the mould from cavity pressure and projected area, with the wedge force of slides, the clamping force with reserve and the use of the machine.",
        keywords=(
            "clamping force",
            "clamp tonnage",
            "injection moulding",
            "die casting",
            "projected area",
            "锁模力",
            "胀型力",
            "合模力",
            "注塑机吨位",
            "压铸机吨位",
        ),
        inputs=(
            Param(
                "cavity_area",
                "Projected area of one part.",
                unit="cm**2",
                symbol="A_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "cavities",
                "Number of cavities.",
                symbol="n",
                required=False,
                default=1,
                default_reason="one cavity",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "runner_area",
                "Projected area of runners, biscuit and overflows.",
                unit="cm**2",
                symbol="A_r",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
            ),
            Param("pressure", "Pressure in the cavity.", unit="MPa", symbol="p", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "slide_area",
                "Area of the slides on which the pressure acts sideways.",
                unit="cm**2",
                symbol="A_s",
                required=False,
                default=0.0,
                default_reason="no slides",
                hard_min=0.0,
            ),
            Param(
                "lock_angle",
                "Angle of the wedges that hold the slides, from the opening direction.",
                unit="deg",
                symbol="α",
                required=False,
                hard_max=45.0,
                hard_min=1.0,
            ),
            Param("reserve", "Clamping force over opening force.", symbol="k", hard_max=3.0, hard_min=1.0),
            Param(
                "machine_force",
                "Clamping force of the machine.",
                unit="kN",
                symbol="F_m",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("opening_force", "Force that opens the mould.", "kN", "F_o"),
            Output("clamping_force", "Clamping force needed.", "kN", "F_c"),
            Output("clamping_tons", "The same in metric tons.", "tonne_force", "T"),
            Output("slide_force", "Part of the opening force from the slides.", "kN", "F_s"),
            Output("machine_use", "Needed over given clamping force; zero without a machine.", "1", "u"),
            Output("allowed_pressure", "Pressure at which the machine opens; zero without a machine.", "MPa", "p_o"),
        ),
        formulas=(
            "F_o = p·(n·A_c + A_r) + p·A_s·tan α",
            "F_c = k·F_o",
        ),
        assumptions=(
            "The same pressure acts on the whole projected area.",
            "The wedges of the slides are free of friction, which is on the safe side.",
        ),
        limitations=(
            "The pressure in an injection mould falls along the flow; use a mean value for the part.",
            "In die casting use the full pressure after intensification.",
            "If the area lies off the centre, the tie bars carry unequal loads and more force is needed.",
        ),
        sources=(
            FORCE_AREA,
            MIT_MOLD,
        ),
        related=(
            "mechanical/Y-7101",
            "mechanical/Y-7204",
            "mechanical/Y-7210",
        ),
        formula=_formula,
    )
)

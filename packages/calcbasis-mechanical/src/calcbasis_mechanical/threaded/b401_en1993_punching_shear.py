"""mechanical/B-401 — punching shear resistance of a plate under a bolt head or nut, EN 1993-1-8."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._en1993 import EN_1993_1_8_2005

CALC_ID = "mechanical/B-401"


def _formula(v, ctx):
    t, f_u, gamma = v["plate_thickness"], v["plate_ultimate_strength"], v["partial_factor"]
    dm = v["mean_head_diameter"]
    if dm is None:
        s = v["width_across_flats"]
        if s is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: give mean_head_diameter, or width_across_flats of the bolt head or nut.",
                hint="d_m is the mean of the across-flats and across-corners dimensions of the head or nut.",
            )
        dm = (s + 2.0 * s / math.sqrt(3.0)) / 2.0
    b = 0.6 * math.pi * dm * t * f_u / gamma / 1000.0
    out = {"mean_diameter": dm, "punching_resistance": b}
    f = v["tension_force"]
    if f is not None:
        out["utilization"] = f / b
        if f > b:
            ctx.warn("punching_exceeded", "The bolt tension exceeds the punching shear resistance of the plate.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Punching shear resistance under a bolt head or nut (EN 1993-1-8)",
        version="1.0.0",
        summary=(
            "Works out the design punching shear resistance B_p,Rd = 0.6 π d_m t_p f_u / γM2 of the plate under "
            "the bolt head or nut of a bolt in tension (EN 1993-1-8 table 3.4), from the mean head diameter or "
            "from the width across flats. With a bolt tension it gives the utilization. Check the smaller of "
            "the head and nut side, with the thickness of the plate under it."
        ),
        keywords=(
            "punching shear",
            "B_p,Rd",
            "EN 1993-1-8",
            "Eurocode 3",
            "bolt in tension",
            "冲切",
            "螺栓受拉",
            "欧标",
        ),
        inputs=(
            Param(
                "plate_thickness",
                "Thickness t_p of the plate under the head or nut.",
                unit="mm",
                symbol="t_p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "plate_ultimate_strength",
                "Ultimate tensile strength f_u of the plate.",
                unit="MPa",
                symbol="f_u",
                hard_min=200.0,
                hard_max=1000.0,
            ),
            Param(
                "mean_head_diameter",
                "Mean of the across-flats and across-corners dimension of the head or nut, whichever is smaller. "
                "Optional if width_across_flats is given.",
                unit="mm",
                symbol="d_m",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "width_across_flats",
                "Width across flats s of the head or nut; across corners is taken as 2s/√3. Used when "
                "mean_head_diameter is not given.",
                unit="mm",
                symbol="s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "partial_factor",
                "Partial factor γM2.",
                symbol="γ_M2",
                default=1.25,
                default_reason="Recommended value of EN 1993-1-8; national annexes may change it.",
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param(
                "tension_force",
                "Design tension in the bolt F_t,Ed. Optional.",
                unit="kN",
                symbol="F_t,Ed",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("mean_diameter", "Mean head or nut diameter used.", "mm", "d_m", intermediate=True),
            Output("punching_resistance", "Design punching shear resistance B_p,Rd.", "kN", "B_p,Rd"),
            Output("utilization", "F_t,Ed over B_p,Rd.", "1", "η"),
        ),
        formulas=(
            "d_m = (s + e)/2, e = 2s/√3",
            "B_p,Rd = 0.6 π d_m t_p f_u / γM2",
        ),
        assumptions=("Bolt in tension through a flat plate; washers not counted in d_m.",),
        limitations=(
            "Plate thickness is the thinner plate on the governing side. Not for countersunk bolts.",
            "Written from EN 1993-1-8:2005; the 2024 edition renumbers the clause.",
        ),
        sources=(EN_1993_1_8_2005,),
        related=("mechanical/B-19", "mechanical/B-11", "mechanical/B-400"),
        formula=_formula,
    )
)

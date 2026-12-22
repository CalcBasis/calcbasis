"""mechanical/F-9102 — bore of a pneumatic cylinder for a load."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import MECHANICS, SMC_SELECTION
from ._oil import positive
from ._pneumatic import AIR_PRESSURE

CALC_ID = "mechanical/F-9102"


def _formula(v, ctx):
    force, p, limit = v["load"], v["supply_pressure"], v["load_ratio"]
    rod = v["rod_diameter"] if v["work"] == "pull" else 0.0
    area = force / (limit * p / 10.0)
    out = {
        "required_bore": math.sqrt(4.0 * area / math.pi + rod**2),
        "required_output": force / limit,
    }
    chosen = v["chosen_bore"]
    if chosen is not None:
        if chosen <= rod:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the chosen bore must be larger than the rod. No result is returned.",
                hint="Check that bore and rod were not swapped.",
            )
        output = p / 10.0 * math.pi * (chosen**2 - rod**2) / 4.0
        out["chosen_output"] = output
        out["chosen_load_ratio"] = force / output
        if force / output > limit * (1.0 + 1e-9):
            ctx.warn(
                "load_ratio_too_high",
                f"The chosen bore works at a load ratio of {force / output:.2f}, above the {limit:g} wanted.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pneumatic cylinder bore for a load",
        version="1.0.0",
        summary=(
            "Smallest bore of a pneumatic cylinder for a load, an air pressure and a load ratio that leaves enough "
            "force for the speed, pushing or pulling, and the load ratio of the bore you choose from the catalogue."
        ),
        keywords=(
            "pneumatic cylinder size",
            "air cylinder bore",
            "cylinder selection",
            "load ratio",
            "air cylinder sizing",
            "气缸选型",
            "气缸缸径",
            "负载率",
            "气缸选径",
            "缸径计算",
        ),
        inputs=(
            positive("load", "Force the cylinder has to give, with friction and weight.", "N", "F"),
            AIR_PRESSURE,
            Param(
                "load_ratio",
                "Load over theoretical output. SMC advises at most 0.7 for a load that is only held or pressed, 0.5 "
                "for a moving load, and 1 for a load on a horizontal guide.",
                symbol="η_L",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param("work", "push or pull.", kind="choice", choices=("push", "pull")),
            Param(
                "rod_diameter",
                "Diameter of the piston rod; it only counts when pulling.",
                unit="mm",
                symbol="d",
                required=False,
                default=0.0,
                default_reason="rod neglected",
                hard_min=0.0,
            ),
            positive("chosen_bore", "Bore you choose from the catalogue, to check it.", "mm", "D_c", required=False),
        ),
        outputs=(
            Output("required_bore", "Smallest bore.", "mm", "D"),
            Output("required_output", "Theoretical force the cylinder must have.", "N", "F_th"),
            Output("chosen_output", "Theoretical force of the chosen bore.", "N", "F_c"),
            Output("chosen_load_ratio", "Load ratio of the chosen bore.", "1", "η_c"),
        ),
        formulas=(
            "F_th = F/η_L",
            "D = √(4·F_th/(π·p) + d²), d = 0 when pushing",
            "F_c = p·π·(D_c² − d²)/4",
            "η_c = F/F_c",
        ),
        assumptions=("The pressure is the one at the cylinder while it works, not that of the network.",),
        limitations=(
            "Check long pushing strokes for buckling with mechanical/F-3202, and the cushion at the end of the stroke.",
            "The friction of the seals is part of the load ratio.",
        ),
        sources=(MECHANICS, SMC_SELECTION),
        related=("mechanical/F-9101", "mechanical/F-9103", "mechanical/F-9205"),
        formula=_formula,
    )
)

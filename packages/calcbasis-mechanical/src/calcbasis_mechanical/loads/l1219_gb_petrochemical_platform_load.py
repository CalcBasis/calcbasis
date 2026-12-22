"""mechanical/L-1219 — live load of petrochemical floors and platforms with its reduction, GB 51006-2014 6.2 and 7.2."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._gb51006 import gb51006

CALC_ID = "mechanical/L-1219"

MINIMUM = {"storage": 5.0, "laboratory": 3.0, "stairs": 3.5, "production": 2.0}


def _formula(v, ctx):
    load, use = v["live_load"], v["use"]
    test_or_operation = v["condition"] == "operation"
    if use == "structure_platform":
        factor = 1.0 if v["member"] == "slab_or_secondary_beam" else 0.5
        reduced = factor * load
    else:
        if test_or_operation and load < MINIMUM[use]:
            ctx.warn("minimum_load", f"The live load is raised to {MINIMUM[use]:g} kN/m² (6.2.1).")
            load = MINIMUM[use]
        if v["member"] == "slab_or_secondary_beam" or v["loaded_area"] <= 50.0:
            reduced = load
        elif use == "storage" and not test_or_operation:
            reduced = 0.85 * load
        elif test_or_operation or load <= 10.0:
            reduced = 0.7 * load
        else:
            reduced = max(0.5 * load, 7.0)
        factor = reduced / load
        if factor < 1.0 and (test_or_operation or use == "storage"):
            ctx.warn(
                "smallest_factor",
                "The code gives this factor as the lower limit; use the real loads if they are higher.",
            )
    return {
        "design_live_load": reduced,
        "reduction_factor": factor,
        "unreduced_live_load": load,
        "total_load": reduced * v["loaded_area"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Live load of petrochemical floors and platforms with reduction (GB 51006)",
        version="1.0.0",
        summary="Uniform live load for the members of petrochemical buildings and structures to GB 51006-2014: least value in operation and the reduction for main beams, columns and foundations.",
        keywords=(
            "GB 51006",
            "industrial platform live load",
            "operating platform",
            "live load reduction for main beams",
            "maintenance platform",
            "petrochemical floor load",
            "石化平台活荷载",
            "操作平台活荷载",
            "检修平台",
            "活荷载折减",
        ),
        inputs=(
            Param(
                "live_load",
                "Characteristic uniform live load for the condition, for example from Table 7.2.1 or the maintenance plan.",
                unit="kN/m^2",
                symbol="q_k",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
            ),
            Param(
                "use",
                "Platform of a structure (pipe rack, equipment frame) or kind of building floor.",
                kind="choice",
                choices=("structure_platform", "production", "storage", "laboratory", "stairs"),
            ),
            Param(
                "condition",
                "Operation or water test, or maintenance shutdown.",
                kind="choice",
                choices=("operation", "maintenance"),
                default="operation",
                default_reason="Normal operation.",
            ),
            Param(
                "member",
                "Member that is designed.",
                kind="choice",
                choices=("slab_or_secondary_beam", "main_member"),
                default="main_member",
                default_reason="Equipment beams, frame beams, columns and foundations.",
            ),
            Param(
                "loaded_area",
                "Floor area carried by the member.",
                unit="m^2",
                symbol="A",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("design_live_load", "Live load for the member.", "kN/m^2", "q_d"),
            Output("reduction_factor", "Reduction factor.", "1", "η"),
            Output("unreduced_live_load", "Live load before the reduction.", "kN/m^2", "q_0"),
            Output("total_load", "Live load on the loaded area.", "kN", "Q"),
        ),
        formulas=(
            "q_d = η q_0, Q = q_d A",
            "Platforms of structures: η = 0.5 for main members, 1.0 for slabs and secondary beams",
            "Buildings with A > 50 m², operation: η = 0.7",
            "Buildings with A > 50 m², maintenance: η = 0.7 for q ≤ 10 kN/m², else q_d = max(0.5 q, 7 kN/m²); storage 0.85",
            "Least q_0 in operation: storage 5.0, laboratory 3.0, stairs 3.5, other 2.0 kN/m²",
        ),
        assumptions=("Main members are equipment beams, frame beams, columns and foundations.",),
        limitations=(
            "For platforms of structures the least values of Table 7.2.1 are not checked; take them from the code.",
            "Tall slender frames such as flare towers and stair towers may leave the platform live load out for the foundation and the anchor bolts (7.2.3).",
            "Heavy parts laid down during maintenance need their own check of the slab and the beams.",
            "The Chinese text says that this reduction in operation follows the real case with 0.7 as the lower limit.",
        ),
        sources=(
            gb51006(
                "6.2.1, 6.2.3, 7.2.2",
                "Least floor loads and reduction factors of buildings and of platforms of structures.",
            ),
        ),
        related=(
            "mechanical/L-1207",
            "mechanical/L-1212",
        ),
        formula=_formula,
    )
)

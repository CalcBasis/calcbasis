"""mechanical/Z-5106 — shaft loads of a light belt conveyor at rest and running."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import LIGHT_BELT_SHAFT, scope_error

CALC_ID = "mechanical/Z-5106"


def _formula(v, ctx):
    if v["pull_factor"] < 1.0:
        raise scope_error(
            CALC_ID, "C1 below 1 leaves no pull on the slack side.", "Take C1 from the table of the maker."
        )
    first = v["pull_factor"] * v["effective_pull"]
    second = first - v["effective_pull"]
    rest = v["fitting_elongation"] * v["relaxed_modulus"] * v["belt_width"]
    drive, bend = (2.0 * abs(math.sin(math.radians(v[k]) / 2.0)) for k in ("drive_wrap", "other_wrap"))
    # law of cosines without loss of digits: (F1 - F2)² + F1·F2·(2·sin(β/2))²
    out = {
        "greatest_pull": first,
        "least_pull": second,
        "drive_shaft_load": math.hypot(first - second, math.sqrt(first * second) * drive),
        "slack_shaft_load": second * bend,
        "tight_shaft_load": first * bend,
        "rest_drive_load": rest * drive,
        "rest_other_load": rest * bend,
        "initial_drive_load": v["tensioning_factor"] * rest * drive,
        "initial_other_load": v["tensioning_factor"] * rest * bend,
    }
    out["design_load"] = max(x for k, x in out.items() if k.endswith("_load"))
    if rest <= second:
        ctx.warn(
            "fitted_too_loose",
            "The pull at rest is not above the slack side pull: the elongation at fitting is too low.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Shaft loads of a light belt conveyor at rest and running",
        version="1.0.0",
        summary="Load on drive drum, end drums and snub rollers of a light belt conveyor from belt pull and wrap, running and at rest, and the higher load just after the belt has been tensioned.",
        keywords=(
            "shaft load",
            "drum load",
            "end drum",
            "snub roller",
            "tensioning load",
            "轴载荷",
            "滚筒载荷",
            "改向滚筒",
            "压带辊",
            "轴压力",
        ),
        inputs=(
            Param(
                "effective_pull",
                "Effective pull, for example from mechanical/Z-5101.",
                unit="N",
                symbol="F_U",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pull_factor",
                "Factor C1 of the maker.",
                symbol="C_1",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=20.0,
            ),
            Param(
                "fitting_elongation",
                "Elongation at fitting in percent, for example from mechanical/Z-5105.",
                symbol="ε",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=20.0,
            ),
            Param(
                "relaxed_modulus",
                "Relaxed belt pull per width at 1 % elongation.",
                unit="N/mm",
                symbol="k_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("belt_width", "Width of the belt.", unit="mm", symbol="b_0", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "drive_wrap",
                "Wrap at the drive drum.",
                unit="deg",
                symbol="β",
                required=False,
                default=180.0,
                default_reason="half turn",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=300.0,
            ),
            Param(
                "other_wrap",
                "Wrap at the other drum or roller looked at.",
                unit="deg",
                symbol="β_o",
                required=False,
                default=180.0,
                default_reason="end drum",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=300.0,
            ),
            Param(
                "tensioning_factor",
                "Load when tensioning over the relaxed load.",
                symbol="k_T",
                required=False,
                default=1.5,
                default_reason="reference value of the guide",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
        ),
        outputs=(
            Output("greatest_pull", "Greatest belt pull when running.", "N", "F_1"),
            Output("least_pull", "Least belt pull when running.", "N", "F_2"),
            Output("drive_shaft_load", "Load on the drive drum, running.", "N", "F_WA"),
            Output("slack_shaft_load", "Load on the other drum if it stands at the slack side, running.", "N", "F_W2"),
            Output("tight_shaft_load", "The same if it stands at the tight side.", "N", "F_W1"),
            Output("rest_drive_load", "Load on the drive drum at rest.", "N", "F_WA0"),
            Output("rest_other_load", "Load on the other drum at rest.", "N", "F_W0"),
            Output("initial_drive_load", "Load on the drive drum just after tensioning.", "N", "F_WAi"),
            Output("initial_other_load", "Load on the other drum just after tensioning.", "N", "F_Wi"),
            Output("design_load", "Greatest of all these loads.", "N", "F_Wmax"),
        ),
        formulas=(
            "F_1 = C_1·F_U, F_2 = F_1 − F_U",
            "F_WA = √(F_1² + F_2² − 2·F_1·F_2·cos β)",
            "F_W = 2·F·sin(β_o/2), F = ε·k_1·b_0 at rest",
            "F_Wi = k_T·F_W0",
        ),
        assumptions=(
            "The weight of the drum and the goods over it are left out.",
            "The pull is even over the width.",
        ),
        limitations=(
            "The factor for tensioning is a reference value for synthetic fabrics. Ask the maker for aramid and other stiff belts.",
        ),
        sources=(LIGHT_BELT_SHAFT,),
        related=(
            "mechanical/Z-5101",
            "mechanical/Z-5105",
            "mechanical/Z-5303",
            "mechanical/M-2101",
        ),
        formula=_formula,
    )
)

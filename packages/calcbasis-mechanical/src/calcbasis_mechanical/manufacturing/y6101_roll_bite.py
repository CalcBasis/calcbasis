"""mechanical/Y-6101 — rolling: draft, bite and contact length."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import BASRA_ROLL, BITE, many, need, scope_error

CALC_ID = "mechanical/Y-6101"


def _formula(v, ctx):
    entry, leave, radius, mu = v["entry_thickness"], v["exit_thickness"], v["roll_radius"], v["friction"]
    draft = entry - leave
    if draft <= 0.0:
        raise scope_error(CALC_ID, "the piece does not get thinner.", "Give the thickness before and after the pass.")
    if draft >= 2.0 * radius:
        raise scope_error(CALC_ID, "the draft is larger than the rolls allow.", "Check thickness and roll radius.")
    cosine = 1.0 - draft / (2.0 * radius)
    most = 2.0 * radius * mu**2 / (math.sqrt(1.0 + mu**2) * (1.0 + math.sqrt(1.0 + mu**2)))
    if draft > most * (1.0 + 1e-9):
        ctx.warn("no_bite", "The rolls do not draw the piece in: use less draft, larger or rougher rolls.")
    out = {
        "draft": draft,
        "reduction": 100.0 * draft / entry,
        "strain": math.log(entry / leave),
        "bite_angle": math.degrees(math.acos(cosine)),
        "needed_friction": math.sqrt(1.0 - cosine**2) / cosine if cosine > 0.0 else None,
        "max_draft": most,
        "rule_draft": mu**2 * radius,
        "contact_length": math.sqrt(radius * draft),
    }
    if out["needed_friction"] is None:
        del out["needed_friction"]
    if v["target_thickness"] is not None:
        if v["target_thickness"] >= entry:
            raise scope_error(CALC_ID, "the final thickness is not below the first one.", "Check the thicknesses.")
        if mu == 0.0:
            raise scope_error(CALC_ID, "without friction no pass is possible.", "Enter the friction of the rolls.")
        out["passes"] = many(CALC_ID, (entry - v["target_thickness"]) / most, "passes")
    if (v["roll_speed"] is None) != (v["exit_speed"] is None):
        need(CALC_ID, v, ("roll_speed", "exit_speed"), "the forward slip")
    if v["roll_speed"] is not None:
        out["forward_slip"] = 100.0 * (v["exit_speed"] / v["roll_speed"] - 1.0)
        if out["forward_slip"] < 0.0:
            ctx.warn("skidding", "The piece leaves more slowly than the rolls turn: the rolls skid.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Rolling: draft, bite and contact length",
        version="1.0.0",
        summary="Reduction and strain of one pass, the bite angle, the friction the rolls need to draw the piece in, the greatest draft, the length of contact and the forward slip.",
        keywords=(
            "rolling",
            "bite angle",
            "maximum draft",
            "contact length",
            "轧制",
            "咬入条件",
            "压下量",
            "接触弧长",
        ),
        inputs=(
            Param(
                "entry_thickness",
                "Thickness before the pass.",
                unit="mm",
                symbol="t_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "exit_thickness",
                "Thickness after the pass.",
                unit="mm",
                symbol="t_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "roll_radius", "Radius of the work rolls.", unit="mm", symbol="R", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "friction", "Coefficient of friction between rolls and piece.", symbol="μ", hard_min=0.0, hard_max=1.0
            ),
            Param(
                "target_thickness",
                "Final thickness after several passes.",
                unit="mm",
                symbol="t_n",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "roll_speed",
                "Surface speed of the rolls.",
                unit="m/min",
                symbol="v_r",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "exit_speed",
                "Speed of the piece behind the rolls.",
                unit="m/min",
                symbol="v_1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("draft", "Draft of the pass.", "mm", "Δh"),
            Output("reduction", "Reduction of the pass.", "percent", "r"),
            Output("strain", "True strain of the pass.", "1", "ε"),
            Output("bite_angle", "Angle of the bite.", "deg", "α"),
            Output("needed_friction", "Friction needed for the bite.", "1", "μ_min"),
            Output("max_draft", "Greatest draft with the friction given.", "mm", "Δh_max"),
            Output("rule_draft", "The same by the usual rule μ²·R.", "mm", "Δh_r"),
            Output("contact_length", "Length of the contact.", "mm", "L"),
            Output("passes", "Fewest passes to the final thickness.", "1", "n"),
            Output("forward_slip", "Forward slip.", "percent", "s_f"),
        ),
        formulas=(
            "Δh = t_0 − t_1, r = Δh/t_0, ε = ln(t_0/t_1)",
            "cos α = 1 − Δh/(2·R), μ_min = tan α",
            "Δh_max = 2·R·(1 − 1/√(1 + μ²)) ≈ μ²·R",
            "L = √(R·Δh)",
            "s_f = (v_1 − v_r)/v_r",
        ),
        assumptions=(
            "Two driven rolls of the same size, rigid, with the piece entering freely.",
            "Every pass uses the same friction.",
        ),
        limitations=(
            "The number of passes only counts the bite. Force, torque and temperature usually ask for more.",
            "Once the piece fills the gap, about twice the bite angle can be rolled.",
            "The rolls flatten in cold rolling of thin strip, which makes the contact longer.",
        ),
        sources=(
            BASRA_ROLL,
            BITE,
        ),
        related=(
            "mechanical/Y-6102",
            "mechanical/Y-6002",
        ),
        formula=_formula,
    )
)

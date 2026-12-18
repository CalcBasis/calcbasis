"""mechanical/G-4306 — amplification of sway effects, EN 1993-1-1 clause 5.2.2(5)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-4306"

EN_1993 = Source(
    title="EN 1993-1-1, Eurocode 3: Design of steel structures — General rules and rules for buildings",
    publisher="CEN",
    license_status="method_cited",
    section="5.2.2(5), (6) (2005 edition)",
    note="For single-storey frames designed by elastic analysis, and multi-storey frames with similar storeys, "
    "second-order sway effects may be found by multiplying the horizontal loads and other sway effects by "
    "1/(1 − 1/α_cr), provided α_cr ≥ 3.0. Method cited; text not reproduced. "
    "Checked against the text of EN 1993-1-1:2005 (BS EN copy with the corrigenda) on 2026-12-18.",
)


def amplification(alpha_cr):
    """1/(1 − 1/α_cr)."""
    return 1.0 / (1.0 - 1.0 / alpha_cr)


def _formula(v, ctx):
    alpha = v["alpha_cr"]
    if alpha < 3.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: α_cr = {alpha:.2f} is below 3.0, where the simple "
            "amplification is not allowed. No result is returned.",
            hint="Use a full second-order analysis, or stiffen the frame.",
        )
    factor = amplification(alpha)
    if alpha >= 10.0:
        ctx.warn(
            "amplification_not_required",
            f"α_cr = {alpha:.1f} is 10 or more: for elastic analysis second-order effects may be neglected.",
        )
    out = {"amplification": factor}
    if v["sway_effect"] is not None:
        out["amplified_effect"] = factor * v["sway_effect"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Amplified sway effects 1/(1 − 1/α_cr) (EN 1993-1-1 5.2.2)",
        version="1.0.0",
        summary=(
            "Simple way to include second-order sway effects in a first-order elastic analysis, by EN 1993-1-1 "
            "clause 5.2.2: the horizontal loads, including the equivalent imperfection forces, and the other "
            "sway effects are multiplied by 1/(1 − 1/α_cr). Allowed for α_cr of 3 or more."
        ),
        keywords=(
            "EN 1993-1-1",
            "Eurocode 3",
            "sway amplification",
            "amplified sway moments",
            "second-order effects",
            "alpha_cr",
            "5.2.2",
            "P-Delta",
            "欧标",
            "侧移弯矩放大",
            "二阶效应",
            "放大系数",
            "弹性临界荷载系数",
        ),
        inputs=(
            Param(
                "alpha_cr",
                "Elastic critical load factor for sway (G-4305).",
                unit="1",
                symbol="α_cr",
                hard_min=1.0,
                hard_min_exclusive=True,
            ),
            Param(
                "sway_effect",
                "A first-order sway effect to amplify: horizontal load, sway moment or sway force. Optional; "
                "the result keeps the number in the unit kN·m.",
                unit="kN*m",
                symbol="M_H",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("amplification", "Amplification factor for sway effects.", "1", "k_amp"),
            Output("amplified_effect", "Amplified sway effect, when one is given.", "kN*m", "M_H,II"),
        ),
        formulas=("k_amp = 1/(1 − 1/α_cr),   α_cr ≥ 3.0",),
        assumptions=(
            "Single-storey frame, or multi-storey frame whose storeys have similar distributions of vertical "
            "load, horizontal load and stiffness.",
            "Only the sway part of the effects is amplified; effects of vertical load on the no-sway frame are not.",
        ),
        limitations=(
            "Below α_cr = 3.0 a more accurate second-order analysis is required.",
            "Member imperfections and P-δ effects are covered by the member checks of clause 6.3.",
        ),
        sources=(EN_1993,),
        related=("mechanical/G-4305", "mechanical/G-4307", "mechanical/G-4302"),
        formula=_formula,
    )
)

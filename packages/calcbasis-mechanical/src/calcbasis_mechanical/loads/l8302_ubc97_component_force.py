"""mechanical/L-8302 — seismic force on components, Uniform Building Code 1997, section 1632."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._ubc1997 import CA, COMPARISON, warn_ubc

CALC_ID = "mechanical/L-8302"


def _formula(v, ctx):
    warn_ubc(ctx)
    base = v["ca"] * v["importance"] * v["weight"]
    simple, low = 4.0 * base, 0.7 * base
    out = {"simple_force": simple, "least_force": low}
    if v["rp"] is None and v["anchorage"] == "shallow":
        rp = 1.5
    else:
        rp = v["rp"] if v["anchorage"] == "other" or v["rp"] is None else min(v["rp"], 1.5)
    if v["ap"] is None or rp is None or v["height"] is None or v["roof_height"] is None:
        if any(x is not None for x in (v["ap"], v["rp"], v["height"], v["roof_height"])):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the second expression needs ap, rp, height and roof_height.",
                hint="Leave all four out to use F_p = 4.0 C_a I_p W_p.",
            )
        ctx.warn("simple_expression", "Only the simple expression 4.0 C_a I_p W_p is used; it is the upper bound.")
        force = simple
    else:
        if v["height"] > v["roof_height"]:
            raise CalcError("invalid_value", f"{CALC_ID}: the attachment is above the roof.", hint="Use the roof height for components on the roof.")  # fmt: skip
        detailed = v["ap"] / rp * (1.0 + 3.0 * v["height"] / v["roof_height"]) * base
        out["detailed_force"] = detailed
        out["response_factor"] = rp
        force = min(max(detailed, low), simple)
    out["component_force"] = force
    out["force_ratio"] = force / v["weight"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Seismic force on components and equipment (UBC 1997)",
        version="1.0.0",
        summary="Design lateral force on equipment and nonstructural components and their anchorage to section 1632 of the 1997 Uniform Building Code, with its upper and lower bounds.",
        keywords=(
            "UBC 1997 Fp",
            "UBC-97 nonstructural component force",
            "equipment anchorage UBC",
            "ap Rp Table 16-O",
            "4.0 Ca Ip Wp",
            "UBC 1997 设备地震力",
            "UBC97 非结构构件",
            "美国旧规范 设备锚固",
        ),
        inputs=(
            CA,
            Param(
                "importance",
                "Importance factor I_p of the component from Table 16-K.",
                symbol="I_p",
                default=1.0,
                default_reason="Standard occupancy.",
                hard_min=1.0,
                hard_max=1.5,
            ),
            Param(
                "weight",
                "Operating weight of the component.",
                unit="kN",
                symbol="W_p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "ap",
                "Amplification factor a_p from Table 16-O, 1.0 to 2.5.",
                symbol="a_p",
                required=False,
                hard_min=1.0,
                hard_max=2.5,
            ),
            Param(
                "rp",
                "Response modification factor R_p from Table 16-O.",
                symbol="R_p",
                required=False,
                hard_min=1.0,
                hard_max=6.0,
            ),
            Param(
                "height",
                "Height of the attachment above grade.",
                unit="m",
                symbol="h_x",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "roof_height",
                "Height of the roof above grade.",
                unit="m",
                symbol="h_r",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "anchorage",
                "Shallow: shallow expansion anchors, chemical anchors or shallow cast-in anchors, which limit R_p to 1.5.",
                kind="choice",
                choices=("other", "shallow"),
                default="other",
                default_reason="The factor of the table applies.",
            ),
        ),
        outputs=(
            Output("component_force", "Design lateral force at strength level.", "kN", "F_p"),
            Output("force_ratio", "Force divided by the weight.", "1", "F_p/W_p"),
            Output("detailed_force", "Force of the second expression, before the bounds.", "kN", "F_1", True),
            Output("simple_force", "Upper bound, 4.0 C_a I_p W_p.", "kN", "F_max", True),
            Output("least_force", "Lower bound, 0.7 C_a I_p W_p.", "kN", "F_min", True),
            Output("response_factor", "Response modification factor used.", "1", "R_1", True),
        ),
        formulas=(
            "F_p = 4.0 C_a I_p W_p",
            "F_p = (a_p C_a I_p / R_p) (1 + 3 h_x/h_r) W_p",
            "0.7 C_a I_p W_p ≤ F_p ≤ 4.0 C_a I_p W_p",
        ),
        assumptions=("The force acts at the centre of mass in any horizontal direction.",),
        limitations=(
            "The tables of a_p, R_p and I_p are not included; give the values yourself.",
            "Relative displacement between supports is a separate check.",
        ),
        sources=(COMPARISON,),
        related=("mechanical/L-8301", "mechanical/L-6301", "mechanical/L-6308"),
        formula=_formula,
    )
)

"""mechanical/G-7149 — coped C-section at a truss heel or pitch break, AISI S240-20 E4.6.2."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aisi_s100 import s240

CALC_ID = "mechanical/G-7149"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    h = v["web_depth"]
    along, down = v["cope_length"] / h, v["cope_depth"] / h
    if h / v["thickness"] > 200.0 or not 0.1 < along < 1.0 or not 0.1 < down < 0.4:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: h/t = {h / v['thickness']:.0f}, c/h = {along:.2f}, d_c/h = {down:.2f}. "
            "The rule covers h/t up to 200, c/h from 0.1 to 1 and d_c/h from 0.1 to 0.4. No result is returned.",
            hint="Change the cope, or use tests.",
        )
    stiff = v["stiffener_inertia"] >= 6.7
    if stiff:
        r, base, name = 0.976 - 0.556 * along - 0.532 * down, v["shear_strength"], "shear_strength"
    else:
        r, base, name = 1.036 - 0.668 * along - 0.0505 * down, v["crippling_strength"], "crippling_strength"
    r = min(r, 1.0)
    out = {"reduction": r, "cope_length_ratio": along, "cope_depth_ratio": down, "stiff": 1.0 if stiff else 0.0}
    if base is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: {name} is needed for this stiffener. No result is returned.",
            hint="With a stiffener of 6.7 cm^4 or more shear governs, below that web crippling.",
        )
    out["heel_strength"] = r * base
    if v["reaction"] is not None:
        out["utilisation"] = v["reaction"] / out["heel_strength"]
        if out["utilisation"] > 1.0:
            ctx.warn("overstressed", "The reaction is greater than the available strength of the heel.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Coped C-section chord at the heel of a cold-formed steel truss (AISI S240)",
        version="1.0.0",
        summary=(
            "Available strength of a truss heel or pitch break where one flange of the C-section chord is coped: reduced shear "
            "strength with a stiff bearing stiffener, reduced web crippling strength with a lighter one."
        ),
        keywords=(
            "coped heel connection truss cold-formed",
            "coped flange C-section shear reduction",
            "AISI S240 E4.6.2 cope",
            "truss heel bearing stiffener web crippling",
            "冷弯薄壁型钢 桁架 支座 切角 抗剪 折减",
            "轻钢屋架 端节点 翼缘切除 承载力",
        ),
        inputs=(
            Param("web_depth", "Flat depth of the web of the coped section.", unit="mm", symbol="h", **_POS),
            Param("thickness", "Thickness of the coped section.", unit="mm", symbol="t", **_POS),
            Param("cope_length", "Length of the cope along the member.", unit="mm", symbol="c", **_POS),
            Param("cope_depth", "Depth of the cope.", unit="mm", symbol="d_c", **_POS),
            Param(
                "stiffener_inertia",
                "Second moment of area of the bearing stiffener about an axis parallel to the web of the chord.",
                unit="cm^4",
                symbol="I_min",
                **_POS,
            ),
            Param(
                "shear_strength",
                "Available shear strength of the section without cope. Needed from 6.7 cm^4.",
                unit="kN",
                symbol="V_a0",
                required=False,
                **_POS,
            ),
            Param(
                "crippling_strength",
                "Available web crippling strength of the section without cope. Needed below 6.7 cm^4.",
                unit="kN",
                symbol="P_a0",
                required=False,
                **_POS,
            ),
            Param("reaction", "Reaction at the heel.", unit="kN", symbol="R_u", required=False, hard_min=0.0),
        ),
        outputs=(
            Output("heel_strength", "Available strength of the coped heel.", "kN", "R_a"),
            Output("utilisation", "Reaction over available strength.", "1", "R_u/R_a"),
            Output("reduction", "Reduction factor for the cope.", "1", "R", intermediate=True),
            Output("cope_length_ratio", "Length of the cope over the web depth.", "1", "c/h", intermediate=True),
            Output("cope_depth_ratio", "Depth of the cope over the web depth.", "1", "d_c/h", intermediate=True),
            Output("stiff", "1 if shear governs, 0 if web crippling governs.", "1", "k_s", intermediate=True),
        ),
        formulas=(
            "I_min ≥ 6.7 cm⁴: R_a = R·V_a0, R = 0.976 − 0.556·c/h − 0.532·d_c/h ≤ 1",
            "I_min < 6.7 cm⁴: R_a = R·P_a0, R = 1.036 − 0.668·c/h − 0.0505·d_c/h ≤ 1",
        ),
        assumptions=(
            "One flange is coped and a bearing stiffener stands at the heel.",
            "The strengths entered already hold the factor of the design basis.",
        ),
        limitations=(
            "h/t ≤ 200, 0.1 < c/h < 1.0 and 0.1 < d_c/h < 0.4.",
            "Bending at the cope, the stiffener and its screws need their own checks.",
        ),
        sources=(s240("E4.6.2"),),
        related=("mechanical/G-7116", "mechanical/G-7126", "mechanical/G-7147", "mechanical/G-7150"),
        formula=_formula,
    )
)

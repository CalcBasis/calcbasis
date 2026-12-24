"""mechanical/R-1012 — Tensile and flexural strength of steel fibre concrete (JGJ/T 221)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ..foundations._gb import _LIBRARY, _MOHURD, _read, positive
from ._beam import (
    CONCRETE,
    CONCRETE_GRADE,
    cube,
    gb50010,
)

CALC_ID = "mechanical/R-1012"
jgj221 = _read(
    "JGJ/T 221-2010, Technical specification for application of fiber reinforced concrete",
    _MOHURD,
    2010,
    _LIBRARY + "7899691d00.html",
)
# Appendix E: factors for tension and for bending, up to CF45 and from CF50
SHAPES = {
    "wire_hooked": ((0.76, 1.13), (1.03, 1.25)),
    "sheet_straight": ((0.42, 0.68), (0.46, 0.75)),
    "sheet_shaped": ((0.55, 0.79), (0.63, 0.93)),
    "milled": ((0.70, 0.92), (0.84, 1.10)),
    "melt": ((0.52, 0.73), (0.62, 0.91)),
}


def _formula(v, ctx):
    strong = cube(v["concrete"]) >= 50.0
    tension, bending = SHAPES[v["fibre"]][1 if strong else 0]
    if v["tension_factor"] is not None:
        tension = v["tension_factor"]
    if v["bending_factor"] is not None:
        bending = v["bending_factor"]
    slender = v["fibre_length"] / v["fibre_diameter"]
    share = v["fibre_share"] / 100.0
    if share < 0.0035 * (1.0 - 1e-9):
        ctx.warn(
            "few_fibres", "The smallest share is 0.35 %, or 0.25 % for shaped fibres of at least 1000 MPa (5.3.3)."
        )
    if share > 0.02 * (1.0 + 1e-9):
        ctx.warn("many_fibres", "No use in Table 5.3.3 has more than 2 % of steel fibres. Such a mix is hard to place.")
    plain = CONCRETE[v["concrete"]][2]
    content = share * slender
    strength = plain * (1.0 + tension * content)
    result = {
        "tensile_strength": strength,
        "tensile_gain": 1.0 + tension * content,
        "splitting_strength": strength / 0.85,
        "fibre_content": content,
        "aspect_ratio": slender,
        "plain_tensile": plain,
        "tension_factor_used": tension,
        "bending_factor_used": bending,
        "flexural_gain": 1.0 + bending * content,
    }
    if v["plain_flexural"] is not None:
        result["flexural_strength"] = v["plain_flexural"] * (1.0 + bending * content)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Tensile and flexural strength of steel fibre concrete (JGJ/T 221)",
        version="1.0.0",
        summary="Characteristic tensile strength and flexural strength of concrete with steel fibres from the plain concrete, the share of fibres and their length and diameter, to JGJ/T 221, 4.2.4 and 4.2.5.",
        keywords=(
            "steel fibre concrete",
            "fiber reinforced concrete",
            "SFRC",
            "tensile strength",
            "flexural strength",
            "aspect ratio",
            "钢纤维混凝土",
            "抗拉强度",
            "弯拉强度",
            "长径比",
            "体积率",
            "JGJ/T 221",
        ),
        inputs=(
            CONCRETE_GRADE,
            Param(
                "fibre",
                "wire_hooked: cut wire with hooks. sheet_straight, sheet_shaped: cut from sheet, straight or shaped. milled: milled fibres with hooked ends. melt: melt-extracted, low-alloy steel.",
                kind="choice",
                choices=("wire_hooked", "sheet_straight", "sheet_shaped", "milled", "melt"),
            ),
            Param(
                "fibre_share",
                "Fibres as a share of the volume.",
                unit="percent",
                symbol="ρ_f",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
            positive("fibre_length", "Length of the fibres.", "mm", "l_f"),
            positive(
                "fibre_diameter", "Diameter of the fibres, or the diameter of a circle with the same area.", "mm", "d_f"
            ),
            positive(
                "plain_flexural",
                "Characteristic flexural strength of the same concrete without fibres (JTG D40).",
                "MPa",
                "f_tm",
                False,
            ),
            positive(
                "tension_factor", "Factor for tension from tests. Left out: the value of Appendix E.", "1", "α_t", False
            ),
            positive(
                "bending_factor",
                "Factor for bending from tests. Left out: the value of Appendix E.",
                "1",
                "α_tm",
                False,
            ),
        ),
        outputs=(
            Output("tensile_strength", "Characteristic tensile strength with fibres.", "MPa", "f_ftk"),
            Output(
                "flexural_strength",
                "Characteristic flexural strength with fibres. Only with plain_flexural.",
                "MPa",
                "f_ftm",
            ),
            Output("tensile_gain", "Tensile strength over that without fibres.", "1", "k_t"),
            Output("flexural_gain", "Flexural strength over that without fibres.", "1", "k_m"),
            Output("splitting_strength", "Splitting strength that belongs to the tensile strength.", "MPa", "f_fts"),
            Output("fibre_content", "Share of fibres times their length over diameter.", "1", "λ_f"),
            Output("aspect_ratio", "Length over diameter.", "1", "r_f"),
            Output("plain_tensile", "Characteristic tensile strength without fibres.", "MPa", "f_tk"),
            Output("tension_factor_used", "Factor for tension in this result.", "1", "a_t"),
            Output("bending_factor_used", "Factor for bending in this result.", "1", "a_m"),
        ),
        formulas=(
            "λ_f = ρ_f·r_f, r_f = l_f/d_f",
            "f_ftk = f_tk·k_t, k_t = 1 + a_t·λ_f",
            "f_ftm = f_tm·k_m, k_m = 1 + a_m·λ_f",
            "f_fts = f_ftk/0.85",
            "a_t = α_t and a_m = α_tm, or the values of Appendix E for the kind of fibre and the grade",
        ),
        assumptions=("The fibres are spread evenly and lie in all directions.",),
        limitations=(
            "Follows JGJ/T 221-2010. No newer edition was found in December 2026; check before use.",
            "The factors of Appendix E are only for a first design. Tests should give the real ones.",
            "The formulas give the strength up to the first crack. They say nothing about the force after it.",
            "Appendix E ends at CF80. Its first column starts at CF20.",
        ),
        sources=(
            jgj221("4.2.4", "Tensile strength."),
            jgj221("4.2.5", "Flexural strength."),
            jgj221("Appendix E", "Factors for the kind of fibre."),
            gb50010("4.1.3", "Tensile strength without fibres."),
        ),
        related=(
            "mechanical/R-1002",
            "mechanical/R-1301",
        ),
        formula=_formula,
    )
)

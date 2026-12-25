"""mechanical/C-1402 — Design strength of concrete and reinforcement (Eurocode 2, ACI, IS 456, Hong Kong)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._codes import (
    ALPHA_CC,
    PSI,
    SCOPE_CODES,
    YIELD_STRENGTH,
    aci318,
    block,
    check_range,
    code_param,
    en1992,
    en_mean_tension,
    hk_concrete,
    is456,
    strength_param,
)

CALC_ID = "mechanical/C-1402"


def _formula(v, ctx):
    code, f, fy = v["code"], v["concrete_strength"], v["yield_strength"]
    check_range(code, f, fy, CALC_ID)
    rules = block(code, f, fy, v["long_term_factor"])
    result = {
        "concrete_stress": rules.stress,
        "steel_strength": rules.steel,
        "steel_modulus": rules.modulus,
        "crushing_strain": 1000.0 * rules.strain,
        "limit_depth": rules.limit,
    }
    if code == "en1992":
        mean = en_mean_tension(f)
        result.update(
            block_depth_factor=rules.depth,
            tensile_strength=mean,
            design_tension=0.7 * mean / 1.5,
            concrete_modulus=22000.0 * ((f + 8.0) / 10.0) ** 0.3,
        )
    elif code == "aci318_95":
        root = math.sqrt(f / PSI)
        result.update(
            block_depth_factor=rules.depth,
            tensile_strength=7.5 * root * PSI,
            concrete_modulus=57000.0 * root * PSI,
        )
        ctx.warn(
            "resistance_factor",
            "ACI 318-95 puts the safety into factors for the whole section: 0.90 in bending, 0.85 in shear and 0.70 in bearing. They are not in these strengths.",
        )
    elif code == "is456":
        result.update(
            concrete_stress=0.67 * f / 1.5, tensile_strength=0.7 * math.sqrt(f), concrete_modulus=5000.0 * math.sqrt(f)
        )
    else:
        result.update(
            concrete_stress=0.67 * f / 1.5,
            block_depth_factor=rules.depth,
            concrete_modulus=1000.0 * (3.46 * math.sqrt(f) + 3.21),
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Design strength of concrete and reinforcement (Eurocode 2, ACI, IS 456, Hong Kong)",
        version="1.0.0",
        summary="Design stress and elastic modulus of the concrete, its tensile strength, the design strength of the bars and the limits for bending, to four codes.",
        keywords=(
            "concrete design strength",
            "fcd",
            "fctm",
            "fyd",
            "elastic modulus of concrete",
            "stress block",
            "Eurocode 2",
            "ACI 318",
            "IS 456",
            "Hong Kong code",
            "混凝土设计强度",
            "钢筋设计强度",
            "欧标",
            "美标",
            "印度标准",
            "香港守则",
        ),
        inputs=(
            code_param(),
            strength_param(),
            YIELD_STRENGTH,
            ALPHA_CC,
        ),
        outputs=(
            Output("concrete_stress", "Largest design stress of the concrete in bending.", "MPa", "f_c"),
            Output(
                "block_depth_factor",
                "Depth of the rectangular stress block over the depth of the neutral axis. Not for IS 456, which uses a curved stress line.",
                "1",
                "λ",
            ),
            Output(
                "tensile_strength",
                "Tensile strength: the mean in direct tension for EN 1992, the strength in bending for ACI and IS 456.",
                "MPa",
                "f_t",
            ),
            Output("design_tension", "Design tensile strength of EN 1992.", "MPa", "f_ctd"),
            Output("concrete_modulus", "Elastic modulus of the concrete for short loads.", "MPa", "E_c"),
            Output("steel_strength", "Design strength of the bars.", "MPa", "f_yd"),
            Output("steel_modulus", "Elastic modulus of the bars.", "MPa", "E_s"),
            Output(
                "crushing_strain", "Strain of the concrete at which the section fails, in thousandths.", "1", "ε_cu"
            ),
            Output(
                "limit_depth",
                "Largest depth of the neutral axis over the effective depth without compression steel.",
                "1",
                "ξ_lim",
            ),
        ),
        formulas=(
            "EN 1992: f_c = η·α_cc·f_ck/1.5, f_yd = f_yk/1.15, E_c = 22000·((f_ck + 8)/10)^0.3",
            "EN 1992: f_t = 0.30·f_ck^(2/3) up to C50, else 2.12·ln(1 + (f_ck + 8)/10)",
            "ACI: f_c = 0.85·f_ck, f_yd = f_yk, f_t = 7.5·√f_ck and E_c = 57000·√f_ck in psi",
            "IS 456: f_c = 0.67·f_ck/1.5, f_yd = 0.87·f_yk, E_c = 5000·√f_ck, f_t = 0.7·√f_ck",
            "Hong Kong: f_c = 0.67·f_ck/1.5, f_yd = 0.87·f_yk, E_c = 3460·√f_ck + 3210",
            "ξ_lim: EN 1992 0.448, ACI 0.75 of the balanced depth, IS 456 0.0035/(0.0055 + f_yd/E_s), Hong Kong 0.5, 0.4 or 0.33",
        ),
        assumptions=(
            "Normal-weight concrete at 28 days, with the partial factors for normal design situations.",
            "The limit of EN 1992 is the one for bending moments without redistribution (5.5).",
        ),
        limitations=(
            SCOPE_CODES,
            "National Annexes change some values of EN 1992.",
            "The cube strength is about 1.25 times the cylinder strength for the usual grades. Do not mix them.",
        ),
        sources=(
            en1992("Table 3.1, 2.4.2.4, 3.1.6, 3.1.7, 3.2.7 and 5.5", "Strengths and strain limits."),
            aci318("8.4.3, 8.5, 9.3.2, 9.5.2.3, 10.2.7 and 10.3.3", "Stress block and moduli."),
            is456("6.2.2, 6.2.3.1, 36.4.2 and 38.1", "Strengths and limits."),
            hk_concrete("2.4.3.2, 3.1.5, 3.2 and 6.1.2.4", "Strengths and stress block."),
        ),
        related=(
            "mechanical/C-1401",
            "mechanical/C-1404",
            "mechanical/C-1405",
        ),
        formula=_formula,
    )
)

"""mechanical/R-1011 — Lightweight aggregate concrete: design values and shear (EN 1992-1-1)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._abroad import (
    SAFETY,
    SCOPE_EN,
    en1992,
    en_modulus,
)
from ._beam import (
    need_together,
)

CALC_ID = "mechanical/R-1011"

CLASSES = (12, 16, 20, 25, 30, 35, 40, 45, 50, 55, 60, 70, 80)
# strain at the peak and at the end of the design curve (per mille, the second times η_1) and its exponent, Table 11.3.1
CURVE = {55: (2.2, 3.1, 1.75), 60: (2.3, 2.9, 1.6), 70: (2.4, 2.7, 1.45), 80: (2.5, 2.6, 1.4)}


def _formula(v, ctx):
    fck = int(v["concrete_class"][2:])
    upper = 1000.0 * float(v["density_class"])
    dry = upper if v["dry_density"] is None else v["dry_density"]
    if not upper - 200.0 <= dry <= upper:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: dry_density does not fit density class {v['density_class']}.",
            hint=f"This class goes from {upper - 199.0:g} to {upper:g} kg/m3.",
        )
    pull, stiff = 0.40 + 0.60 * upper / 2200.0, (dry / 2200.0) ** 2
    mean = fck + {12: 5.0, 16: 6.0}.get(fck, 8.0)
    normal = 0.30 * fck ** (2.0 / 3.0) if fck <= 50 else 2.12 * math.log(1.0 + (fck + 8.0) / 10.0)
    modulus = en_modulus(fck) * stiff
    peak, last, power = CURVE.get(fck, (2.0, 3.5, 2.0))
    gamma, alpha = v["concrete_factor"], v["long_term_factor"]
    design = alpha * fck / gamma
    sand = 1.1 if v["fine_aggregate"] == "sand" else 1.0
    result = {
        "design_strength": design,
        "mean_strength": mean,
        "mean_tension": pull * normal,
        "design_tension": v["tension_factor"] * 0.7 * pull * normal / gamma,
        "modulus": modulus / 1000.0,
        "tension_ratio": pull,
        "modulus_ratio": stiff,
        "peak_strain": sand * mean / modulus * 1000.0,
        "design_strain": peak,
        "last_strain": last * pull,
        "curve_power": power,
        "creep_factor": stiff * (1.3 if fck <= 16 else 1.0),
        "shrinkage_factor": 1.5 if fck <= 16 else 1.2,
        "weight": (upper + 150.0) * 9.81 / 1000.0,
    }
    b, d, bars = v["width"], v["effective_depth"], v["steel_area"]
    if need_together(CALC_ID, "The shear strength needs all three.", width=b, effective_depth=d, steel_area=bars):
        size = min(1.0 + math.sqrt(200.0 / d), 2.0)
        ratio = min(bars / (b * d), 0.02)
        least = pull * 0.028 * size**1.5 * math.sqrt(fck)
        stress = max(0.15 / gamma * pull * size * (100.0 * ratio * fck) ** (1.0 / 3.0), least)
        crush = 0.5 * 0.5 * (1.0 - fck / 250.0) * design
        result |= {
            "shear_strength": stress * b * d / 1000.0,
            "crushing_shear": crush * b * d / 1000.0,
            "least_shear": least * b * d / 1000.0,
        }
        if v["shear"] is not None:
            result["utilization"] = 100.0 * v["shear"] / min(result["shear_strength"], result["crushing_shear"])
            if result["utilization"] > 100.0 * (1.0 + 1e-9):
                ctx.warn("shear_too_high", "The shear force is above the strength without links.")
    elif v["shear"] is not None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: shear needs width, effective_depth and steel_area.",
            hint="Give the section too.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Lightweight aggregate concrete: design values and shear (EN 1992-1-1)",
        version="1.0.0",
        summary="Strength, modulus, strains and creep factors of lightweight aggregate concrete from its class and density, and the shear strength of a member without links, to EN 1992-1-1, section 11.",
        keywords=(
            "lightweight concrete",
            "lightweight aggregate concrete",
            "LWAC",
            "density class",
            "modulus of elasticity",
            "tensile strength",
            "EN 1992-1-1",
            "轻骨料混凝土",
            "轻质混凝土",
            "密度等级",
            "弹性模量",
            "欧标轻骨料",
        ),
        inputs=(
            Param(
                "concrete_class",
                "Strength class. The number is the characteristic cylinder strength in MPa.",
                kind="choice",
                choices=tuple(f"LC{x}" for x in CLASSES),
            ),
            Param(
                "density_class",
                "Density class to EN 206. 1.8 means an oven-dry density of 1601 to 1800 kg/m3.",
                kind="choice",
                choices=("1.0", "1.2", "1.4", "1.6", "1.8", "2.0"),
            ),
            positive(
                "dry_density",
                "Measured oven-dry density, for the modulus. Without it the upper limit of the class counts.",
                "kg/m**3",
                "ρ_d",
                False,
            ),
            Param(
                "fine_aggregate",
                "sand: normal sand as the fine part. light: all aggregate is light.",
                kind="choice",
                choices=("sand", "light"),
                default="sand",
                default_reason="usual mix",
            ),
            SAFETY,
            Param(
                "long_term_factor",
                "Factor of the design compressive strength. Your National Annex may differ.",
                unit="1",
                symbol="α_lcc",
                default=0.85,
                default_reason="recommended, 11.3.5",
                hard_min=0.8,
                hard_max=1.0,
            ),
            Param(
                "tension_factor",
                "Factor of the design tensile strength. Your National Annex may differ.",
                unit="1",
                symbol="α_lct",
                default=0.85,
                default_reason="recommended, 11.3.5",
                hard_min=0.8,
                hard_max=1.0,
            ),
            positive("width", "Smallest width of the section in the pulled zone.", "mm", "b_w", False),
            positive("effective_depth", "Effective depth.", "mm", "d", False),
            not_negative(
                "steel_area", "Bars in the pulled zone that are anchored past the section.", "mm**2", "A_sl", False
            ),
            not_negative("shear", "Design shear force.", "kN", "V_Ed", False),
        ),
        outputs=(
            Output("design_strength", "Design compressive strength.", "MPa", "f_lcd"),
            Output("mean_strength", "Mean compressive strength.", "MPa", "f_lcm"),
            Output("mean_tension", "Mean tensile strength.", "MPa", "f_lctm"),
            Output("design_tension", "Design tensile strength.", "MPa", "f_lctd"),
            Output("modulus", "Modulus of elasticity.", "GPa", "E_lcm"),
            Output("tension_ratio", "Tensile strength over that of normal concrete.", "1", "η_1"),
            Output("modulus_ratio", "Modulus over that of normal concrete.", "1", "η_E"),
            Output("peak_strain", "Strain at the highest stress, for an analysis.", "mm/m", "ε_lc1"),
            Output("design_strain", "Strain at the start of the flat part of the design curve.", "mm/m", "ε_lc2"),
            Output("last_strain", "Largest strain of the design curve.", "mm/m", "ε_lcu2"),
            Output("curve_power", "Exponent of the design curve.", "1", "n"),
            Output("creep_factor", "Creep over that of normal concrete.", "1", "k_cr"),
            Output("shrinkage_factor", "Drying shrinkage over that of normal concrete.", "1", "η_3"),
            Output("weight", "Weight of reinforced lightweight concrete for the dead load.", "kN/m**3", "γ_l"),
            Output("shear_strength", "Shear strength without links.", "kN", "V_lRd,c"),
            Output("least_shear", "Least value of this strength.", "kN", "V_l,min"),
            Output("crushing_shear", "Limit of the shear force from the crushing of the web.", "kN", "V_l,max"),
            Output("utilization", "Shear force over the shear strength.", "percent", "η"),
        ),
        formulas=(
            "η_1 = 0.40 + 0.60·ρ/2200, ρ is the upper limit of the class",
            "η_E = (ρ_d/2200)²",
            "f_lctm = η_1·f_ctm, f_lctd = α_lct·0.7·f_lctm/γ_c, f_lcd = α_lcc·f_lck/γ_c",
            "E_lcm = η_E·22·[(f_lck + 8)/10]^0.3 in GPa",
            "ε_lc1 = k·f_lcm/E_lcm, k = 1.1 with sand, 1.0 without",
            "ε_lcu2 = 3.5·η_1 up to LC50, less above",
            "k_cr = η_E·η_2, η_2 = 1.3 and η_3 = 1.5 up to LC16, then 1.0 and 1.2",
            "V_lRd,c = 0.15/γ_c·η_1·k·(100·ρ_l·f_lck)^(1/3)·b_w·d ≥ η_1·0.028·k^1.5·√f_lck·b_w·d",
            "k = 1 + √(200/d) ≤ 2, ρ_l = A_sl/(b_w·d) ≤ 0.02",
            "V_l,max = 0.5·b_w·d·ν_1·f_lcd, ν_1 = 0.5·(1 − f_lck/250)",
        ),
        assumptions=(
            "The concrete is closed, with natural or made light aggregates.",
            "No axial force and no prestress in the shear check.",
        ),
        limitations=(
            SCOPE_EN,
            "Not for aerated concrete or concrete with open pores.",
            "The cover of the bars must be 5 mm larger than for normal concrete (11.4.2).",
            "The strength of light concrete depends on the aggregate. Ask the maker for tests if deflections matter.",
        ),
        sources=(
            en1992("11.3.1, Table 11.1", "Density and tensile strength."),
            en1992("11.3.2 to 11.3.6, Table 11.3.1", "Modulus, strains, creep and design strengths."),
            en1992("11.6.1 and 11.6.2", "Shear."),
        ),
        related=(
            "mechanical/R-1007",
            "mechanical/R-2504",
            "mechanical/R-1101",
        ),
        formula=_formula,
    )
)

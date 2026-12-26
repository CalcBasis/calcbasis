"""mechanical/J-4405 — brick column strengthened with steel angles and battens (GB 50702)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import STRENGTHENING_SCOPE, gb50702

CALC_ID = "mechanical/J-4405"


_CONDITION = {"sound": 0.9, "fair": 0.8, "repaired": 0.65, "cracked": 0.0}
_LOADING = {"static": 0.95, "indirect": 0.90, "direct": 0.85}


def _formula(v, ctx):
    steel, distance = v["steel_area"], v["chord_distance"]
    area = v["width"] * v["depth"]
    old = _CONDITION[v["condition"]] * v["masonry_modulus"]
    second, frame = area * v["depth"] ** 2 / 12.0, 0.5 * steel * distance**2
    masonry = v["force"] * old * area / (old * area + v["steel_modulus"] * steel)
    bending = v["moment"] * old * second / (old * second + 0.9 * v["steel_modulus"] * frame)
    force, moment = v["force"] - masonry, v["moment"] - bending
    stress = 1000.0 * force / steel + 2e6 * moment / (steel * distance)
    allowed = _LOADING[v["loading"]] * v["stability_factor"] * v["steel_strength"]
    if stress > allowed * (1.0 + 1e-9):
        ctx.warn("overloaded", "The stress in the angles is above the design value.")
    if steel < 4.0 * 684.0 * (1.0 - 1e-9):
        ctx.warn("small_angles", "The angles should measure at least 60 by 60 by 6 mm.")
    out = {
        "utilization": stress / allowed,
        "masonry_force": masonry,
        "masonry_moment": bending,
        "steel_force": force,
        "steel_moment": moment,
        "steel_stress": stress,
        "allowed_stress": allowed,
    }
    if masonry > 0.0:
        out["masonry_eccentricity"] = 1000.0 * bending / masonry
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Brick column strengthened with steel angles and battens (GB 50702)",
        version="1.0.0",
        summary="Shares of force and moment that the old masonry column and a new frame of steel angles carry, and a check of the steel.",
        keywords=(
            "steel jacket",
            "steel angles",
            "battens",
            "brick column",
            "load sharing",
            "外包型钢",
            "外包角钢",
            "砖柱加固",
            "缀板",
            "刚度比分配",
            "masonry strengthening",
            "retrofit",
            "GB 50702",
            "砌体加固",
            "加固",
        ),
        inputs=(
            Param(
                "force",
                "Design axial force after strengthening.",
                unit="kN",
                symbol="N",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "moment",
                "Design moment in the direction of the depth.",
                unit="kN*m",
                symbol="M",
                required=False,
                default=0.0,
                default_reason="central load",
                hard_min=0.0,
            ),
            Param(
                "width", "Width of the masonry column.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "depth",
                "Depth of the masonry column in the direction of the moment.",
                unit="mm",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "masonry_modulus",
                "Modulus of elasticity of the old masonry (mechanical/J-1006).",
                unit="MPa",
                symbol="E_m0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "condition",
                "sound: undamaged column. fair: nearly sound. repaired: signs of decay, cut off and repaired. cracked: vertical cracks or other serious damage, the steel carries all.",
                kind="choice",
                choices=("sound", "fair", "repaired", "cracked"),
            ),
            Param(
                "steel_area",
                "Area of all angles together.",
                unit="mm**2",
                symbol="A_a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "chord_distance",
                "Distance between the centroids of the angles on the two sides, in the direction of the moment.",
                unit="mm",
                symbol="a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "steel_modulus",
                "Modulus of elasticity of the steel.",
                unit="MPa",
                symbol="E_a",
                required=False,
                default=206000.0,
                default_reason="structural steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "steel_strength",
                "Design strength of the steel.",
                unit="MPa",
                symbol="f_a",
                required=False,
                default=215.0,
                default_reason="steel Q235 up to 16 mm",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "loading",
                "static: static loads. indirect: dynamic loads that act through other members. direct: dynamic loads or vibration on the column.",
                kind="choice",
                choices=("static", "indirect", "direct"),
                required=False,
                default="static",
                default_reason="usual building",
            ),
            Param(
                "stability_factor",
                "Stability factor to GB 50017: the smaller of the frame as a built-up column and one angle between two battens.",
                symbol="φ_a",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "U"),
            Output("masonry_force", "Axial force in the old column.", "kN", "N_m"),
            Output("masonry_moment", "Moment in the old column.", "kN*m", "M_m"),
            Output("steel_force", "Axial force in the steel frame.", "kN", "N_a"),
            Output("steel_moment", "Moment in the steel frame.", "kN*m", "M_a"),
            Output("steel_stress", "Stress in the angles at the more loaded side.", "MPa", "σ_a"),
            Output("allowed_stress", "Design strength with its reduction and the stability factor.", "MPa", "σ_R"),
            Output("masonry_eccentricity", "Eccentricity of the force in the old column.", "mm", "e_m"),
        ),
        formulas=(
            "N_m = N·k_m·E_m0·A_m0/(k_m·E_m0·A_m0 + E_a·A_a), N_a = N - N_m",
            "M_m = M·k_m·E_m0·I_m0/(k_m·E_m0·I_m0 + 0.9·E_a·I_a), M_a = M - M_m",
            "I_a = 0.5·A_a·a²",
            "k_m = 0.9 sound, 0.8 fair, 0.65 repaired, 0 cracked",
            "σ_a = N_a/A_a + 2·M_a/(A_a·a) ≤ σ_R = ψ·φ_a·f_a",
            "ψ = 0.95 static, 0.90 indirect, 0.85 direct",
        ),
        assumptions=(
            "Four angles at the corners, joined by welded battens.",
            "No bond between the angles and the masonry, and no gain from the confinement.",
        ),
        limitations=(
            STRENGTHENING_SCOPE,
            "The old column has a check of its own for its share: mechanical/J-2001 with N_m and e_m.",
            "The angles must run through all storeys and stand tight between the foundation and the member above.",
        ),
        sources=(
            gb50702(
                "7.2.1 to 7.2.3, 7.3.1", "Equations 7.2.1-1 to 7.2.1-4 and the reduction of the strength of the steel."
            ),
        ),
        related=(
            "mechanical/J-1006",
            "mechanical/J-2001",
            "mechanical/J-4401",
            "mechanical/J-4406",
        ),
        formula=_formula,
    )
)

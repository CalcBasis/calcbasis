"""mechanical/J-4010 — reinforced block wall in an earthquake: design shear and section limit (GB 50003)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GROUTED_STRENGTH, SCOPE, SEISMIC_REDUCTION, gb50003, shear_wall

CALC_ID = "mechanical/J-4010"


_INCREASE = {"1": 1.6, "2": 1.4, "3": 1.2, "4": 1.0}


def _formula(v, ctx):
    thick, deep, ratio = shear_wall(CALC_ID, v)
    increase = _INCREASE[v["wall_class"]] if v["zone"] == "strengthened" else 1.0
    shear = increase * v["shear_force"]
    most = (0.2 if ratio > 2.0 else 0.15) * v["strength"] * thick * deep / v["seismic_factor"] / 1000.0
    if shear > most * (1.0 + 1e-9):
        ctx.warn("overloaded", "The section is too small for this shear force. More bars do not help.")
    return {
        "design_shear": shear,
        "section_limit": most,
        "utilization": shear / most,
        "increase": increase,
        "shear_span_ratio": ratio,
        "least_thickness": thick * shear / most,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Reinforced block wall in an earthquake: design shear and section limit (GB 50003)",
        version="1.0.0",
        summary="Shear force for which a reinforced block shear wall is designed in an earthquake, and the largest shear force that its section may get.",
        keywords=(
            "reinforced block masonry",
            "配筋砌块砌体",
            "配筋砌块剪力墙",
            "seismic wall",
            "design shear force",
            "section limit",
            "shear span ratio",
            "抗震墙",
            "剪力设计值调整",
            "截面限制条件",
            "抗震等级",
            "剪跨比",
            "masonry",
            "GB 50003",
            "砌体结构",
        ),
        inputs=(
            Param(
                "shear_force",
                "Shear force of the combination with the earthquake.",
                unit="kN",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "moment", "Moment of the same combination at the same section.", unit="kN*m", symbol="M", hard_min=0.0
            ),
            Param(
                "wall_class",
                "Seismic class of the wall, 1 to 4 (GB 50003, Table 10.1.6).",
                kind="choice",
                choices=("1", "2", "3", "4"),
            ),
            Param(
                "zone",
                "strengthened: bottom zone, at least two storeys and a sixth of the height of the building. general: above it.",
                kind="choice",
                choices=("strengthened", "general"),
            ),
            Param(
                "wall_length",
                "Length h of the wall section, along the force of wind or earthquake.",
                unit="mm",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_thickness",
                "Thickness b of the wall.",
                unit="mm",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bar_distance",
                "Distance from the middle of the tension bars to the edge.",
                unit="mm",
                symbol="a_s",
                required=False,
                default=300.0,
                default_reason="bars in three cavities at the end",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            GROUTED_STRENGTH,
            SEISMIC_REDUCTION,
        ),
        outputs=(
            Output("design_shear", "Shear force for the design.", "kN", "V_w"),
            Output("section_limit", "Largest shear force for the section.", "kN", "V_m"),
            Output("utilization", "Utilization. Safe up to 1.", "1", "u"),
            Output("increase", "Factor on the shear force.", "1", "η_v"),
            Output("shear_span_ratio", "Shear span ratio.", "1", "λ"),
            Output("least_thickness", "Thickness at which the section limit is just met.", "mm", "b_min"),
        ),
        formulas=(
            "V_w = η_v·V, bottom zone: η_v = 1.6, 1.4, 1.2, 1.0 for classes 1 to 4; above it 1.0",
            "λ > 2: V_w ≤ V_m = 0.2·f_g·b·h_0/γ_RE",
            "λ ≤ 2: V_w ≤ V_m = 0.15·f_g·b·h_0/γ_RE",
            "λ = M/(V·h_0), h_0 = h - a_s",
        ),
        assumptions=(
            "Moment and shear force belong to the same load case. The ratio uses the shear force before the increase.",
        ),
        limitations=(
            SCOPE,
            "The bars are a separate check (mechanical/J-4011).",
        ),
        sources=(gb50003("10.1.5, 10.5.2, 10.5.3", "Equations 10.5.2-1 to 10.5.3-2."),),
        related=(
            "mechanical/J-1003",
            "mechanical/J-3304",
            "mechanical/J-4011",
            "mechanical/J-4013",
        ),
        formula=_formula,
    )
)

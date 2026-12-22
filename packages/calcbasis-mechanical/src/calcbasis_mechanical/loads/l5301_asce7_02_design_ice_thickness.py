"""mechanical/L-5301 — design ice thickness from freezing rain, ASCE 7-02 10.4."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._asce7_02 import asce7_02, warn_edition

CALC_ID = "mechanical/L-5301"

IMPORTANCE = {"I": 0.80, "II": 1.00, "III": 1.25, "IV": 1.25}  # Table 10-1


def height_factor(z):
    """Eq. 10-4 in SI: (z/10)^0.10 up to 275 m, 1.4 above."""
    return 1.4 if z > 275.0 else (z / 10.0) ** 0.1


def _formula(v, ctx):
    warn_edition(ctx)
    fz, ii = height_factor(v["height"]), IMPORTANCE[v["structure_category"]]
    topographic = v["topographic_factor"] ** 0.35
    return {
        "design_thickness": 2.0 * v["nominal_thickness"] * ii * fz * topographic,
        "height_factor": fz,
        "importance_factor": ii,
        "topographic_ice_factor": topographic,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Design ice thickness from freezing rain (ASCE 7-02)",
        version="1.0.0",
        summary="Design thickness of glaze ice from freezing rain on towers, cables, pipes and platforms to ASCE 7-02, from the mapped thickness with the factors for height, importance and terrain.",
        keywords=(
            "ASCE 7-02",
            "ice load",
            "freezing rain",
            "atmospheric icing",
            "design ice thickness",
            "glaze ice",
            "ice on towers",
            "ice height factor",
            "覆冰",
            "冻雨",
            "覆冰厚度",
            "美标覆冰",
        ),
        inputs=(
            Param(
                "nominal_thickness",
                "Nominal ice thickness at 10 m, 50-year mean recurrence interval, from the maps or a local study.",
                unit="mm",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("height", "Height above ground.", unit="m", symbol="z", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "structure_category",
                "Structure category of Table 1-1.",
                kind="choice",
                choices=tuple(IMPORTANCE),
                default="II",
                default_reason="Ordinary structure.",
            ),
            Param(
                "topographic_factor",
                "Topographic factor for wind (mechanical/L-2004).",
                symbol="K_zt",
                default=1.0,
                default_reason="Level terrain.",
                hard_min=1.0,
                hard_max=4.0,
            ),
        ),
        outputs=(
            Output("design_thickness", "Design ice thickness.", "mm", "t_d"),
            Output("height_factor", "Height factor.", "1", "f_z"),
            Output("importance_factor", "Importance factor on the thickness.", "1", "I_i"),
            Output("topographic_ice_factor", "Topographic factor on the thickness.", "1", "K_zt^0.35"),
        ),
        formulas=(
            "f_z = (z/10)^0.10 for z ≤ 275 m, 1.4 above",
            "t_d = 2.0 t I_i f_z K_zt^0.35",
        ),
        assumptions=("The ice comes from freezing rain; the thickness is that of an even layer all around.",),
        limitations=(
            "The maps of ice thickness and concurrent wind speed are not included.",
            "In-cloud icing, wet snow, mountains and gorges need a local study; transmission lines and communication towers have their own standards.",
            "The factor 2.0 belongs to the maps and load combinations of this edition; do not mix it with maps of other editions.",
            "This follows the 2002 edition; compare the rules of the edition your building code adopts.",
        ),
        sources=(
            asce7_02(
                "10.4.2 to 10.4.6, Table 10-1, Eq. 10-4 and 10-5",
                "Height, importance and topographic factors and the design ice thickness.",
            ),
        ),
        related=(
            "mechanical/L-5302",
            "mechanical/L-2004",
        ),
        formula=_formula,
    )
)

"""mechanical/J-5002 — adjustment factors for timber strength (GB 50005)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_SCOPE, gb50005, gb_size_factors, missing, scope_error

CALC_ID = "mechanical/J-5002"


_CONDITIONS = {  # Table 4.3.9-1: strength, modulus
    "outdoor": (0.9, 0.85),
    "hot": (0.8, 0.8),
    "permanent_only": (0.8, 0.8),
    "structure_not_building": (0.9, 1.0),
    "temporary": (1.2, 1.0),
}
_LIFE = {"5": 1.10, "25": 1.05, "50": 1.00, "100": 0.90}  # Table 4.3.9-2
_LEADING = {"floor": 1.0, "snow": 0.83, "wind": 0.91}  # Table 4.3.10


def _formula(v, ctx):
    product = v["product"]
    strength = modulus = _LIFE[v["design_life"]]
    for name, (on_strength, on_modulus) in _CONDITIONS.items():
        if v[name] == "yes":
            strength *= on_strength
            modulus *= on_modulus
    if product in ("dimension", "engineered"):
        if v["wet"] == "yes":
            raise scope_error(CALC_ID, "the rule for wet timber is for sawn timber and logs.", "Use dry timber.")
        if v["load_ratio"] is not None and v["load_ratio"] < 1.0:
            strength *= 0.83 + 0.17 * v["load_ratio"]
        strength *= _LEADING[v["leading_load"]]
    if product == "sawn" and v["width"] is not None and v["width"] >= 150.0:
        strength *= 1.1
    bending = compression = tension = bearing = strength
    if product == "log":
        bending, compression, modulus = 1.15 * bending, 1.15 * compression, 1.15 * modulus
    if product == "dimension":
        if v["width"] is None or v["depth"] is None:
            raise missing(CALC_ID, "dimension lumber needs width and depth.", "Give both sides of the section.")
        size = gb_size_factors(CALC_ID, v["width"], v["depth"])
        bending, compression, tension = bending * size[0], compression * size[1], tension * size[2]
    if v["joists"] == "yes":
        if product != "dimension":
            raise scope_error(CALC_ID, "the gain for joists is for dimension lumber.", "Leave joists at no.")
        bending *= 1.15
    if v["wet"] == "yes":
        bearing, modulus = 0.9 * bearing, 0.9 * modulus
        if v["larch"] == "yes":
            bending *= 0.9
    return {
        "factor_bending": bending,
        "factor_compression": compression,
        "factor_tension": tension,
        "factor_shear": strength,
        "factor_bearing": bearing,
        "factor_modulus": modulus,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Adjustment factors for timber strength (GB 50005)",
        version="1.0.0",
        summary="Factors on the design strengths and the modulus of timber for exposure, load, design life, moisture, size and shared load.",
        keywords=(
            "adjustment factor",
            "service condition",
            "design life",
            "wet timber",
            "log",
            "system effect",
            "调整系数",
            "使用条件",
            "露天环境",
            "设计使用年限",
            "湿材",
            "GB 50005",
            "timber",
            "wood",
            "木结构",
        ),
        inputs=(
            Param(
                "product",
                "sawn: sawn timber of the TC and TB grades. log: round timber that is not cut at the checked section. dimension: visually graded dimension lumber. engineered: glulam, imported sawn or structural timber.",
                kind="choice",
                choices=("sawn", "log", "dimension", "engineered"),
            ),
            Param(
                "outdoor",
                "yes: the timber stands in the open.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="indoors",
            ),
            Param(
                "hot",
                "yes: production heats the surface of the timber to 40 to 50 °C for long periods.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="normal temperature",
            ),
            Param(
                "permanent_only",
                "yes: this check is for permanent load alone. It is needed when that load causes more than 80 % of the force.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="permanent and variable load",
            ),
            Param(
                "structure_not_building",
                "yes: a timber structure that is not a building, such as a tower or a mast.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="a building",
            ),
            Param(
                "temporary",
                "yes: a short situation in construction or repair.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="normal use",
            ),
            Param(
                "design_life",
                "Design working life in years.",
                kind="choice",
                choices=("5", "25", "50", "100"),
                required=False,
                default="50",
                default_reason="an ordinary building",
            ),
            Param(
                "wet",
                "yes: sawn timber or logs with more than 25 % moisture.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="dry timber",
            ),
            Param(
                "larch",
                "yes: the timber is larch, which loses bending strength when wet.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="another species",
            ),
            Param(
                "width",
                "Shorter side of a rectangular section. Needed for dimension lumber; for sawn timber it brings 10 % from 150 mm on.",
                unit="mm",
                symbol="b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "depth",
                "Longer side of the section. Needed for dimension lumber.",
                unit="mm",
                symbol="h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "joists",
                "yes: more than three joists of dimension lumber that are tied by a deck and share the load.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="a single member",
            ),
            Param(
                "load_ratio",
                "Characteristic variable load over characteristic permanent load. Counts below 1 for dimension lumber and engineered timber.",
                symbol="ρ",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "leading_load",
                "Leading variable load. snow and wind lower the strength of dimension lumber and engineered timber.",
                kind="choice",
                choices=("floor", "snow", "wind"),
                required=False,
                default="floor",
                default_reason="live load on floors",
            ),
        ),
        outputs=(
            Output("factor_bending", "Factor for bending.", "1", "k_b"),
            Output("factor_compression", "Factor for compression along the grain.", "1", "k_c"),
            Output("factor_tension", "Factor for tension.", "1", "k_t"),
            Output("factor_shear", "Factor for shear.", "1", "k_v"),
            Output("factor_bearing", "Factor for bearing across the grain.", "1", "k_90"),
            Output("factor_modulus", "Factor for the modulus of elasticity.", "1", "k_E"),
        ),
        formulas=(
            "each factor is the product of the ones that apply",
            "strength: open air 0.9, heat 0.8, permanent load 0.8, structure 0.9, short situation 1.2",
            "modulus: open air 0.85, heat 0.8, permanent load 0.8",
            "life: 1.1, 1.05, 1.0, 0.9 for 5, 25, 50, 100 years",
            "k_d = 0.83 + 0.17·ρ ≤ 1; snow 0.83, wind 0.91 (dimension lumber, engineered timber)",
        ),
        assumptions=(
            "Several conditions at once multiply.",
            "Dimension lumber is of the grades I_c to IV_c or IV_c1, stands on edge, and a depth between two sizes takes the factor of the larger one.",
        ),
        limitations=(
            GB_SCOPE,
            "The grades II_c1 and III_c1 have no size gain: divide it out. Lumber laid flat has its own factor (Table 4.3.9-4), which is left out here.",
            "Incised and pressure-treated timber needs further factors (4.3.20).",
            "The volume and curvature factors of glulam are in GB/T 50708.",
        ),
        sources=(gb50005("4.3.2, 4.3.9, 4.3.10", "Tables 4.3.9-1 to 4.3.9-3 and 4.3.10, equation 4.3.10."),),
        related=(
            "mechanical/J-5001",
            "mechanical/J-5004",
            "mechanical/J-5005",
        ),
        formula=_formula,
    )
)

"""mechanical/L-3305 — approximate fundamental frequency, EN 1991-1-4 Annex F.2."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._en_wind import en1991_1_4, length, need

CALC_ID = "mechanical/L-3305"
GRAVITY = 9.81
CHIMNEY = {"steel": 1000.0, "concrete_or_masonry": 700.0}  # m/s


def _formula(v, ctx):
    method = v["method"]
    out = {}
    if method == "tip_displacement":
        need(v, CALC_ID, ("self_weight_displacement",), "a cantilever with an end mass (F.1)")
        n = math.sqrt(GRAVITY / v["self_weight_displacement"]) / (2.0 * math.pi)
    elif method == "building":
        need(v, CALC_ID, ("height",), "a multi-storey building (F.2)")
        n = 46.0 / v["height"]
        if v["height"] <= 50.0:
            ctx.warn("guidance_only", "46/h is given for multi-storey buildings over 50 m; below that it is guidance.")
    elif method == "chimney":
        need(v, CALC_ID, ("height", "diameter", "chimney_material"), "a chimney (F.3)")
        if v["structural_weight_ratio"] > 1.0:
            raise CalcError("out_of_scope", f"{CALC_ID}: W_s/W_t is at most 1.", hint="Structural over total weight.")
        out["effective_height"] = v["height"] + v["base_height"] / 3.0
        n = (
            CHIMNEY[v["chimney_material"]]
            * v["diameter"]
            / out["effective_height"] ** 2
            * math.sqrt(v["structural_weight_ratio"])
        )
    else:
        names = ("diameter", "shell_thickness", "elastic_modulus", "shell_mass")
        need(v, CALC_ID, names, "the ovalling frequency of a shell (F.5)")
        t, b = v["shell_thickness"], v["diameter"]
        stiffness = t**3 * v["elastic_modulus"] / (v["shell_mass"] * (1.0 - v["poisson_ratio"] ** 2) * b**4)
        n = 0.492 * math.sqrt(stiffness)
    return {"frequency": n, "period": 1.0 / n, **out}


register(
    Calculation(
        id=CALC_ID,
        name="Approximate fundamental frequency (EN 1991-1-4 Annex F)",
        version="1.0.0",
        summary=(
            "Approximate fundamental frequency by EN 1991-1-4 Annex F.2: cantilever with an end mass from its "
            "self-weight displacement, multi-storey building 46/h, chimney from diameter, effective height and weight "
            "ratio, and the ovalling mode of a long cylindrical shell without stiffening rings."
        ),
        keywords=(
            "EN 1991-1-4",
            "fundamental frequency",
            "natural frequency",
            "46/h",
            "chimney frequency",
            "ovalling frequency",
            "欧标自振频率",
            "烟囱自振频率",
            "椭圆振型频率",
        ),  # fmt: skip
        inputs=(
            Param(
                "method",
                "tip_displacement, building, chimney or ovalling.",
                kind="choice",
                choices=("tip_displacement", "building", "chimney", "ovalling"),
            ),  # fmt: skip
            length(
                "self_weight_displacement",
                "Largest displacement under self weight applied in the direction of vibration.",
                "x_1",
                required=False,
            ),  # fmt: skip
            length("height", "Height of the building, or upper part h1 of a chimney.", "h", required=False),
            Param(
                "base_height",
                "Height of the widened or lower part of a chimney below h1.",
                unit="m",
                symbol="h_2",
                hard_min=0.0,
                default=0.0,
                default_reason="A chimney of constant diameter has no separate base part.",
            ),  # fmt: skip
            length("diameter", "Top diameter of the chimney, or diameter of the shell.", "b", required=False),
            Param(
                "chimney_material",
                "steel or concrete_or_masonry.",
                kind="choice",
                choices=tuple(CHIMNEY),
                required=False,
            ),  # fmt: skip
            Param(
                "structural_weight_ratio",
                "Weight of the parts that give stiffness over the total weight of the chimney.",
                symbol="W_s/W_t",
                hard_min=0.0,
                hard_min_exclusive=True,
                default=1.0,
                default_reason="Without lining or insulation the whole weight is structural.",
            ),  # fmt: skip
            length("shell_thickness", "Shell thickness.", "t", required=False),
            Param(
                "elastic_modulus",
                "Young's modulus of the shell.",
                unit="Pa",
                symbol="E",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),  # fmt: skip
            Param(
                "shell_mass",
                "Mass of the shell per unit area.",
                unit="kg/m^2",
                symbol="μ_s",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),  # fmt: skip
            Param(
                "poisson_ratio",
                "Poisson's ratio of the shell.",
                symbol="ν",
                hard_min=0.0,
                hard_max=0.5,
                default=0.3,
                default_reason="Structural steel.",
            ),  # fmt: skip
        ),
        outputs=(
            Output("frequency", "Fundamental frequency.", "Hz", "n_1"),
            Output("period", "Period.", "s", "T_1"),
            Output("effective_height", "Effective height of the chimney.", "m", "h_eff", intermediate=True),
        ),
        formulas=(
            "n_1 = √(g/x_1)/(2π)",
            "n_1 = 46/h",
            "n_1 = ε_1 b/h_eff² √(W_s/W_t), h_eff = h_1 + h_2/3, ε_1 = 1000 steel, 700 concrete and masonry",
            "n_1,0 = 0.492 √(t³ E/(μ_s (1 − ν²) b⁴))",
        ),
        assumptions=("Linear elastic behaviour; g = 9.81 m/s².",),
        limitations=(
            "Estimates for a first design; use a structural model where the dynamic response governs.",
            "The bridge formulas (F.6) to (F.11), mode shapes and damping values are not covered.",
        ),
        sources=(
            en1991_1_4(
                "Annex F.2, expressions (F.1) to (F.5)",
                "ε1 = 1000 for steel and 700 for concrete and masonry chimneys; ovalling constant 0.492.",
            ),  # fmt: skip
        ),
        related=("mechanical/L-3301", "mechanical/L-3306", "mechanical/L-3309"),
        formula=_formula,
    )
)

"""mechanical/R-9101 — Wall of a round concrete tank: hoop pull and vertical moments (shell theory)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ..foundations._gb import positive
from ._tank_wall import RoundWall, highest

CALC_ID = "mechanical/R-9101"


def _formula(v, ctx):
    height, radius, thick = v["height"], v["radius"], v["thickness"] / 1000.0
    if thick > 0.1 * radius * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the wall is thicker than a tenth of the radius.",
            hint="Thin shell theory does not hold there.",
        )
    wall = RoundWall(height, radius, thick, v["liquid_weight"], v["poisson"], v["base"])
    place, hoop = highest(wall.hoop, 0.0, height)
    outer_place, outer = highest(wall.moment, 0.0, height)
    if v["base"] == "sliding":
        outer_place = outer = 0.0
    return {
        "hoop_force": hoop,
        "hoop_height": place,
        "hoop_stress": hoop / thick / 1000.0,
        "base_moment": max(-wall.moment(0.0), 0.0),
        "outer_moment": outer,
        "outer_height": outer_place,
        "base_shear": wall.shear(0.0),
        "free_hoop": v["liquid_weight"] * height * radius,
        "shape_number": height**2 / (2.0 * radius * thick),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Wall of a round concrete tank: hoop pull and vertical moments (shell theory)",
        version="1.0.0",
        summary="Hoop tension, vertical bending moments and base shear of a round tank wall filled with liquid, with a fixed, hinged or sliding base and a free top, by the theory of thin cylindrical shells.",
        keywords=(
            "circular tank",
            "cylindrical wall",
            "hoop tension",
            "ring tension",
            "water tank",
            "shell theory",
            "fixed base",
            "圆形水池",
            "池壁",
            "环向拉力",
            "竖向弯矩",
            "薄壳",
            "底部固定",
            "底部铰接",
        ),
        inputs=(
            positive("height", "Height of the wall. The liquid stands up to the top.", "m", "H"),
            positive("radius", "Radius to the middle of the wall.", "m", "r"),
            positive("thickness", "Thickness of the wall, the same all the way up.", "mm", "t"),
            Param(
                "base",
                "Foot of the wall: fixed in the floor, hinged, or free to slide.",
                kind="choice",
                choices=("fixed", "hinged", "sliding"),
            ),
            Param(
                "liquid_weight",
                "Weight of the liquid.",
                unit="kN/m**3",
                symbol="γ",
                default=10.0,
                default_reason="water",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "poisson",
                "Poisson's ratio of the concrete.",
                unit="1",
                symbol="ν",
                default=0.2,
                default_reason="concrete",
                hard_min=0.0,
                hard_max=0.49,
            ),
        ),
        outputs=(
            Output("hoop_force", "Largest hoop pull per metre of height.", "kN/m", "N"),
            Output("hoop_height", "Its height above the base.", "m", "x_N"),
            Output("hoop_stress", "Hoop pull over the thickness.", "MPa", "σ_t"),
            Output("base_moment", "Vertical moment at the base, tension on the liquid face.", "kN*m/m", "M_b"),
            Output("outer_moment", "Largest vertical moment with tension on the outer face.", "kN*m/m", "M_o"),
            Output("outer_height", "Its height above the base.", "m", "x_o"),
            Output("base_shear", "Shear force at the base.", "kN/m", "V_b"),
            Output("free_hoop", "Hoop pull at the base if it could slide.", "kN/m", "N_f"),
            Output("shape_number", "Shape number of the tables for tanks.", "1", "k"),
        ),
        formulas=(
            "N'''' + 4·λ⁴·N = 4·λ⁴·γ·(H − x)·r, λ⁴ = 3·(1 − ν²)/(r·t)²",
            "M = −N''/(4·λ⁴·r), V = M'",
            "Fixed: N = N' = 0 at x = 0. Hinged: N = N'' = 0. Sliding: N'' = N''' = 0",
            "Top: N'' = N''' = 0",
            "N_f = γ·H·r, σ_t = N/t, k = H²/(2·r·t)",
        ),
        assumptions=(
            "The wall is thin, elastic and not cracked.",
            "The top edge is free: no roof or ring beam holds it.",
        ),
        limitations=(
            "Not tied to one code. The result is a characteristic value; add partial factors for strength checks.",
            "A real footing turns and moves a little. The truth lies between fixed and hinged or sliding.",
            "Heat, drying and earth outside the tank are not included.",
            "Crack width is a separate check (mechanical/C-5406).",
        ),
        sources=(
            Source(
                title="Own solution of the theory of thin elastic shells",
                publisher="CalcBasis",
                license_status="own_derivation",
                note="Exact solution of the equation of a round wall with four end conditions; no coefficient of a code or table is used.",
            ),
        ),
        related=("mechanical/R-9102",),
        formula=_formula,
    )
)

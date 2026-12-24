"""mechanical/R-9102 — Wall of a rectangular tank: plate fixed at the base and both sides, free at the top."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ..foundations._gb import not_negative, positive
from ._tank_wall import FlatWall, highest

CALC_ID = "mechanical/R-9102"


def _formula(v, ctx):
    length, height = v["length"], v["height"]
    if not 0.5 * (1.0 - 1e-9) <= length / height <= 3.0 * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: length over height must be 0.5 to 3.",
            hint="A longer wall acts as a cantilever in the middle.",
        )
    top, base = v["top_load"], v["base_load"]
    if (v["thickness"] is None) != (v["concrete_modulus"] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give thickness and concrete_modulus together.",
            hint="They are only needed for the deflection.",
        )
    wall = FlatWall(length, height, top, base, v["poisson"])
    side_place, side = highest(lambda z: -wall.at(1.0, z)[1], 0.0, 1.0, 40)
    level_place, level = highest(lambda z: wall.at(0.0, z)[1], 0.0, 1.0, 40)
    upright_place, upright = highest(lambda z: wall.at(0.0, z)[2], 0.0, 1.0, 40)
    result = {
        "side_moment": side,
        "side_height": side_place * height,
        "base_moment": -wall.at(0.0, 0.0)[2],
        "level_moment": level,
        "level_height": level_place * height,
        "upright_moment": upright,
        "upright_height": upright_place * height,
        "cantilever_moment": (2.0 * top + base) * height**2 / 6.0,
    }
    if v["thickness"] is not None:
        thick = v["thickness"] / 1000.0
        if thick > 0.2 * min(length, height):
            ctx.warn("thick_wall", "The wall is thick for its size. Thin plate theory gives too little deflection.")
        stiffness = v["concrete_modulus"] * 1000.0 * thick**3 / (12.0 * (1.0 - v["poisson"] ** 2))
        result["deflection"] = 1000.0 * wall.at(0.0, 1.0)[0] / stiffness
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Wall of a rectangular tank: plate fixed at the base and both sides, free at the top",
        version="1.0.0",
        summary="Bending moments of a flat tank or basement wall that is fixed at the base and at both sides and free at the top, under water or earth pressure, by elastic plate theory.",
        keywords=(
            "rectangular tank",
            "tank wall",
            "plate three edges fixed",
            "free top",
            "hydrostatic pressure",
            "plate theory",
            "bending moment",
            "矩形水池",
            "池壁",
            "三边固定",
            "顶边自由",
            "弹性薄板",
            "三角形荷载",
        ),
        inputs=(
            positive("length", "Length of the wall between the walls at its sides.", "m", "L"),
            positive("height", "Height of the wall from the floor to the free top.", "m", "H"),
            not_negative(
                "base_load",
                "Pressure at the base, for example 10 kN/m³ times the depth of the water.",
                "kN/m**2",
                "q_b",
            ),
            Param(
                "top_load",
                "Pressure at the top. The pressure changes evenly in between.",
                unit="kN/m**2",
                symbol="q_t",
                default=0.0,
                default_reason="liquid up to the top",
                hard_min=0.0,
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
            positive("thickness", "Thickness of the wall, for the deflection.", "mm", "t", False),
            positive("concrete_modulus", "Modulus of the concrete, for the deflection.", "MPa", "E_c", False),
        ),
        outputs=(
            Output(
                "side_moment", "Largest horizontal moment at the sides, tension on the loaded face.", "kN*m/m", "M_s"
            ),
            Output("side_height", "Its height above the base.", "m", "z_s"),
            Output(
                "base_moment", "Vertical moment at the middle of the base, tension on the loaded face.", "kN*m/m", "M_b"
            ),
            Output(
                "level_moment",
                "Largest horizontal moment half way between the sides, tension on the other face.",
                "kN*m/m",
                "M_h",
            ),
            Output("level_height", "Its height above the base.", "m", "z_h"),
            Output(
                "upright_moment",
                "Largest vertical moment half way between the sides, tension on the other face.",
                "kN*m/m",
                "M_v",
            ),
            Output("upright_height", "Its height above the base.", "m", "z_v"),
            Output("cantilever_moment", "Base moment if the sides did not help.", "kN*m/m", "M_c"),
            Output(
                "deflection",
                "Deflection at the middle of the top without cracks. Only with thickness and concrete_modulus.",
                "mm",
                "w",
            ),
        ),
        formulas=(
            "∇⁴w = q/D_p, D_p = E_c·t³/(12·(1 − ν²)), q = q_b + (q_t − q_b)·z/H",
            "w = Σ c_ij·(1 − s²)²·P_2i(s)·(z/H)²·P_j(2·z/H − 1), s = 2·y/L, with c_ij from the least total energy",
            "M_h, M_s: −D_p·(∂²w/∂y² + ν·∂²w/∂z²); M_b, M_v: −D_p·(∂²w/∂z² + ν·∂²w/∂y²)",
            "M_c = (2·q_t + q_b)·H²/6",
        ),
        assumptions=(
            "The wall is a thin elastic plate of even thickness.",
            "The sides and the base do not turn.",
        ),
        limitations=(
            "Not tied to one code. The moments are characteristic if the pressures are; add partial factors for strength checks.",
            "Walls of unequal length turn the corners. Then share out the difference of the side moments between them.",
            "The pull in the wall from the pressure on the walls at its sides is not included.",
            "Near the top corners the theory has a sharp peak. The side moment there may be off by about 3 %.",
            "Crack width is a separate check (mechanical/C-5406).",
        ),
        sources=(
            Source(
                title="Own solution of the theory of thin elastic plates",
                publisher="CalcBasis",
                license_status="own_derivation",
                note="Least potential energy with Legendre polynomials; no coefficient of a code or table is used.",
            ),
        ),
        related=(
            "mechanical/R-9101",
            "mechanical/R-3203",
        ),
        formula=_formula,
    )
)

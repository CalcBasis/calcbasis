"""mechanical/J-1108 — permissible compressive stress of masonry (IS 1905)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import (
    IS_MORTAR,
    IS_SCOPE,
    IS_STONE,
    IS_UNIT_SHAPE,
    IS_UNIT_STRENGTH,
    is1905,
    is_area_factor,
    is_basic_stress,
    is_shape_factor,
    is_stress_reduction,
    nbc_masonry,
    sp20,
)

CALC_ID = "mechanical/J-1108"


def _formula(v, ctx):
    basic = is_basic_stress(CALC_ID, v)
    slender = is_stress_reduction(CALC_ID, v["slenderness"], v["eccentricity_ratio"])
    area = 1.0 if v["area"] is None else is_area_factor(v["area"])
    shape = is_shape_factor(v["unit_strength"], v["unit_shape"])
    return {
        "permissible_stress": basic * slender * area * shape,
        "basic_stress": basic,
        "stress_reduction_factor": slender,
        "area_factor": area,
        "shape_factor": shape,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Permissible compressive stress of masonry (IS 1905)",
        version="1.0.0",
        summary="Permissible compressive stress of unreinforced masonry from unit strength and mortar grade, with the factors for slenderness, eccentricity, small area and unit shape.",
        keywords=(
            "permissible compressive stress",
            "basic compressive stress",
            "stress reduction factor",
            "shape modification factor",
            "area reduction factor",
            "容许抗压应力",
            "应力折减系数",
            "IS 1905",
            "Indian Standard",
            "印度标准砌体",
        ),
        inputs=(
            IS_MORTAR,
            IS_UNIT_STRENGTH,
            Param(
                "slenderness",
                "Slenderness ratio, from mechanical/J-1309. A value below 6 counts as 6.",
                symbol="SR",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=27.0,
            ),
            Param(
                "eccentricity_ratio",
                "Eccentricity of the load over the thickness of the wall.",
                symbol="e/t",
                required=False,
                default=0.0,
                default_reason="load in the middle of the wall",
                hard_min=0.0,
            ),
            Param(
                "area",
                "Area of the section in plan. Below 0.2 m² the stress is reduced.",
                unit="m**2",
                symbol="A",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            IS_UNIT_SHAPE,
            IS_STONE,
        ),
        outputs=(
            Output("permissible_stress", "Permissible compressive stress.", "MPa", "f_c"),
            Output("basic_stress", "Basic compressive stress of Table 8.", "MPa", "f_b"),
            Output("stress_reduction_factor", "Factor for slenderness and eccentricity.", "1", "k_s"),
            Output("area_factor", "Factor for a small section.", "1", "k_a"),
            Output("shape_factor", "Factor for tall units.", "1", "k_p"),
        ),
        formulas=(
            "f_c = f_b·k_s·k_a·k_p",
            "k_a = 0.7 + 1.5·A ≤ 1 (A in m²)",
            "k_p = 1 for units above 15 MPa",
            "random rubble: 0.75·f_b",
        ),
        assumptions=(
            "Values between the lines of the tables are interpolated. Units above 40 MPa count as 40 MPa, and units below 5 MPa get the shape factor of 5 MPa.",
            "The masonry is cured properly; the stresses hold after 28 days.",
            "Without an area the section counts as 0.2 m² or more.",
        ),
        limitations=(
            IS_SCOPE,
            "Two values look like misprints in the code and in the National Building Code, and are used as printed: 1.06 MPa for L1 mortar with units of 40 MPa, and 0.66 for a slenderness of 14 with an eccentricity of t/3.",
            "The increase of 25 % for a load off centre is not included; mechanical/J-2501 applies it.",
            "Within one eighth of the height from a floor the slenderness may be taken as 6.",
            "Not for a load off centre by more than t/3.",
        ),
        sources=(
            is1905("5.4.1, Tables 8 to 10", "Basic stresses and the three factors."),
            nbc_masonry("5.4.1, Tables 8 to 10", "Second print of the same tables, used to settle misprints."),
            sp20("Examples 3, 4 and 6", "Worked examples."),
        ),
        related=(
            "mechanical/J-2501",
            "mechanical/J-1309",
            "mechanical/J-1109",
            "mechanical/J-1101",
        ),
        formula=_formula,
    )
)

"""mechanical/J-2501 — masonry wall or column under vertical load (IS 1905)."""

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

CALC_ID = "mechanical/J-2501"


def _formula(v, ctx):
    width, thickness = v["length"], v["thickness"]
    ratio = v["eccentricity"] / thickness
    slender = is_stress_reduction(CALC_ID, v["slenderness"], ratio)
    basic = is_basic_stress(CALC_ID, v)
    area = is_area_factor(width * thickness / 1e6)
    shape = is_shape_factor(v["unit_strength"], v["unit_shape"])
    allowed, compressed = basic * slender * area * shape, thickness
    unit = 1000.0 / (width * thickness)  # mean stress in MPa for a load of 1 kN
    if ratio > 1.0 / 24.0 + 1e-9:
        allowed *= 1.25
        if ratio <= 1.0 / 6.0:
            unit *= 1.0 + 6.0 * ratio
        else:
            compressed = 3.0 * (thickness / 2.0 - v["eccentricity"])
            unit = 2000.0 / (width * compressed)
    stress = unit * v["load"]
    if stress > allowed * (1.0 + 1e-9):
        ctx.warn("overloaded", "The stress is above the permissible stress.")
    if width <= 4.0 * thickness and v["slenderness"] > 12.0:
        ctx.warn(
            "slender_column",
            "A piece this short counts as a column, and the code limits a load bearing column to a slenderness ratio "
            "of 12, unless a cross wall holds it.",
        )
    return {
        "utilization": stress / allowed,
        "compressive_stress": stress,
        "permissible_stress": allowed,
        "capacity": allowed / unit,
        "basic_stress": basic,
        "stress_reduction_factor": slender,
        "area_factor": area,
        "shape_factor": shape,
        "compressed_thickness": compressed,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Masonry wall or column under vertical load (IS 1905)",
        version="1.0.0",
        summary="Largest compressive stress in a wall or column under a vertical load, in the middle or off centre, against the permissible stress, and the load it can carry.",
        keywords=(
            "load bearing wall",
            "masonry column",
            "eccentric load",
            "permissible stress",
            "brick wall capacity",
            "承重墙",
            "砖柱",
            "偏心受压",
            "容许应力法",
            "IS 1905",
            "Indian Standard",
            "印度标准砌体",
        ),
        inputs=(
            Param(
                "load",
                "Vertical load on the length below, self-weight included.",
                unit="kN",
                symbol="W",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "length",
                "Length of the wall that carries the load, or width of the column. Take the whole wall and not a strip of 1 m, since small sections lose strength.",
                unit="mm",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "thickness",
                "Thickness of the masonry without the raked part of the joints.",
                unit="mm",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "eccentricity",
                "Distance of the load from the middle of the thickness.",
                unit="mm",
                symbol="e",
                required=False,
                default=0.0,
                default_reason="load in the middle of the wall",
                hard_min=0.0,
            ),
            Param(
                "slenderness",
                "Slenderness ratio, from mechanical/J-1309. A value below 6 counts as 6.",
                symbol="SR",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=27.0,
            ),
            IS_MORTAR,
            IS_UNIT_STRENGTH,
            IS_UNIT_SHAPE,
            IS_STONE,
        ),
        outputs=(
            Output("utilization", "Largest stress over the permissible stress. The wall is safe up to 1.", "1", "U"),
            Output("compressive_stress", "Largest compressive stress.", "MPa", "f_1"),
            Output("permissible_stress", "Permissible stress, with the increase for a load off centre.", "MPa", "f_c"),
            Output("capacity", "Largest load at this eccentricity.", "kN", "W_max"),
            Output("basic_stress", "Basic compressive stress of Table 8.", "MPa", "f_b"),
            Output("stress_reduction_factor", "Factor for slenderness and eccentricity.", "1", "k_s"),
            Output("area_factor", "Factor for a small section.", "1", "k_a"),
            Output("shape_factor", "Factor for tall units.", "1", "k_p"),
            Output("compressed_thickness", "Part of the thickness that is in compression.", "mm", "t_c"),
        ),
        formulas=(
            "e ≤ t/24: f_1 = W/(b·t), f_c = f_b·k_s·k_a·k_p",
            "t/24 < e ≤ t/6: f_1 = W/(b·t)·(1 + 6·e/t), f_c = 1.25·f_b·k_s·k_a·k_p",
            "e > t/6: t_c = 3·(t/2 - e), f_1 = 2·W/(b·t_c), f_c as before",
            "k_a = 0.7 + 1.5·b·t ≤ 1 (b, t in m)",
            "U = f_1/f_c",
        ),
        assumptions=(
            "The stress runs in a straight line over the thickness, and masonry takes no tension.",
            "The load is spread evenly along the length.",
            "Values between the lines of the tables are interpolated.",
        ),
        limitations=(
            IS_SCOPE,
            "Two values look like misprints in the code and in the National Building Code, and are used as printed: 1.06 MPa for L1 mortar with units of 40 MPa, and 0.66 for a slenderness of 14 with an eccentricity of t/3.",
            "Wind and other loads across the wall are not included; add their bending stress by hand.",
            "For a cavity wall with one loaded leaf see 5.5.1.2 of the code.",
            "The spread of a point load below a beam is not covered.",
        ),
        sources=(
            is1905("5.4.1, 5.5.1", "Permissible stress, its increase and the design of walls."),
            nbc_masonry("5.4.1, 5.5.1", "Second print of the same clauses."),
            sp20("Examples 3, 4 and 7", "Worked examples, and the cracked section for a load off centre."),
        ),
        related=(
            "mechanical/J-1309",
            "mechanical/J-1108",
            "mechanical/J-2503",
            "mechanical/J-2401",
        ),
        formula=_formula,
    )
)

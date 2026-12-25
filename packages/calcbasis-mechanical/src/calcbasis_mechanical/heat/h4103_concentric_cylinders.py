"""mechanical/H-4103 — view factors in the gap of two concentric cylinders."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Source, register

from ._common import positive, scope_error
from ._radiation import AHTT_VIEW

CALC_ID = "mechanical/H-4103"


CATALOG = Source(
    title="A Catalog of Radiation Heat Transfer Configuration Factors, 3rd edition",
    publisher="J. R. Howell, The University of Texas at Austin",
    license_status="method_cited",
    section="Factors C-91 and C-92",
    url="https://www.thermalradiation.net/indexCat.html",
    note="Read for the factor of the outer cylinder to itself and that of the inner to the outer one; the factors of the "
    "ends follow from sum and reciprocity and were checked against factor C-93.",
)


def _formula(v, ctx):
    length = v["length"]
    r1, r2 = v["inner_diameter"] / 2.0 / length, v["outer_diameter"] / 2.0 / length
    if r1 >= r2:
        raise scope_error(CALC_ID, "the inner cylinder does not fit into the shell.", "Check the diameters.")
    if not (1e-3 <= r2 <= 1e3 and r1 / r2 >= 1e-3 and (r2 - r1) / r2 >= 1e-3 and r2 - r1 >= 1e-3):
        raise scope_error(
            CALC_ID, "length, radii or gap differ by more than 1000 times.", "The formula would lose its digits."
        )
    a, b, root = r2 + r1, r2 - r1, math.sqrt(r2**2 - r1**2)
    edge = math.acos(r1 / r2)
    f12 = (
        0.5 * (root**2 - 1.0) * edge
        + math.pi * r1
        - math.pi / 2.0 * a * b
        - 2.0 * r1 * math.atan(root)
        + math.sqrt((1.0 + a * a) * (1.0 + b * b)) * math.atan(math.sqrt((1.0 + a * a) * b / ((1.0 + b * b) * a)))
    ) / (math.pi * r1)
    long = math.sqrt(1.0 + 4.0 * r2**2)
    f22 = (math.pi * b + edge - long * math.atan(long * root / r1) + 2.0 * r1 * math.atan(2.0 * root)) / (math.pi * r2)
    area1, area2 = 2.0 * math.pi * r1, 2.0 * math.pi * r2
    end = math.pi * root**2
    f21 = f12 * area1 / area2
    f13, f23 = (1.0 - f12) / 2.0, (1.0 - f21 - f22) / 2.0
    f31, f32 = f13 * area1 / end, f23 * area2 / end
    scale = (length / 1000.0) ** 2
    return {
        "inner_to_outer": f12,
        "outer_to_inner": f21,
        "outer_to_outer": f22,
        "inner_to_end": f13,
        "outer_to_end": f23,
        "end_to_inner": f31,
        "end_to_outer": f32,
        "end_to_end": 1.0 - f31 - f32,
        "area_inner": area1 * scale,
        "area_outer": area2 * scale,
        "area_end": end * scale,
    }


register(
    Calculation(
        id=CALC_ID,
        name="View factors between two concentric cylinders of finite length",
        version="1.0.0",
        summary=(
            "All view factors between an inner cylinder, the shell around it and the two open ends of the gap: "
            "heaters in a tube, crucibles in a furnace, fuel rods, vacuum vessels with a shield, short annular "
            "gaps."
        ),
        keywords=(
            "view factor concentric cylinders",
            "configuration factor annulus",
            "coaxial cylinders finite length view factor",
            "shape factor heater in tube",
            "annular gap radiation",
            "同心圆柱角系数",
            "套管辐射角系数",
            "有限长圆筒角系数",
            "环形间隙辐射",
            "内外筒角系数",
        ),
        inputs=(
            positive("inner_diameter", "Outer diameter of the inner cylinder.", "mm", "D_1"),
            positive("outer_diameter", "Inner diameter of the shell.", "mm", "D_2"),
            positive("length", "Length of both cylinders.", "mm", "L"),
        ),
        outputs=(
            Output("inner_to_outer", "From the inner cylinder to the shell.", "1", "F_12"),
            Output("outer_to_inner", "From the shell to the inner cylinder.", "1", "F_21"),
            Output("outer_to_outer", "From the shell to itself.", "1", "F_22"),
            Output("inner_to_end", "From the inner cylinder to one end of the gap.", "1", "F_13"),
            Output("outer_to_end", "From the shell to one end.", "1", "F_23"),
            Output("end_to_inner", "From one end to the inner cylinder.", "1", "F_31"),
            Output("end_to_outer", "From one end to the shell.", "1", "F_32"),
            Output("end_to_end", "From one end to the other.", "1", "F_34"),
            Output("area_inner", "Area of the inner cylinder.", "m**2", "A_1"),
            Output("area_outer", "Area of the shell.", "m**2", "A_2"),
            Output("area_end", "Area of one end of the gap.", "m**2", "A_3"),
        ),
        formulas=(
            "R_1 = D_1/(2·L), R_2 = D_2/(2·L), A = R_2 + R_1, B = R_2 − R_1",
            (
                "F_12 = 1/(π·R_1)·(½·(R_2² − R_1² − 1)·arccos(R_1/R_2) + π·R_1 − π·A·B/2 − 2·R_1·arctan(√(R_2² − "
                "R_1²)) + √((1 + A²)·(1 + B²))·arctan(√((1 + A²)·B/((1 + B²)·A))))"
            ),
            (
                "F_22 = 1/(π·R_2)·(π·(R_2 − R_1) + arccos(R_1/R_2) − √(1 + 4·R_2²)·arctan(√((1 + 4·R_2²)·(R_2² − "
                "R_1²))/R_1) + 2·R_1·arctan(2·√(R_2² − R_1²)))"
            ),
            "F_21 = F_12·A_1/A_2, F_13 = (1 − F_12)/2, F_23 = (1 − F_21 − F_22)/2",
            "F_31 = F_13·A_1/A_3, F_32 = F_23·A_2/A_3, F_34 = 1 − F_31 − F_32",
            "A_1 = π·D_1·L, A_2 = π·D_2·L, A_3 = π·(D_2² − D_1²)/4",
        ),
        assumptions=("Both cylinders begin and end at the same planes, share their axis and radiate diffusely.",),
        limitations=(
            "Cylinders of different length or off their axis are not covered.",
            "A cylinder without an inner body is in mechanical/H-4102.",
        ),
        sources=(
            CATALOG,
            AHTT_VIEW,
        ),
        related=(
            "mechanical/H-4102",
            "mechanical/H-4004",
            "mechanical/H-4003",
        ),
        formula=_formula,
    )
)

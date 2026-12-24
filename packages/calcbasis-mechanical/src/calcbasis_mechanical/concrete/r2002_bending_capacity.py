"""mechanical/R-2002 — Bending capacity of a beam with given bars (GB/T 50010)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ..foundations._gb import not_negative, positive, zero
from ._beam import (
    ALONG,
    BARS,
    BOTTOM_FLANGE,
    CONCRETE,
    CONCRETE_GRADE,
    SCOPE,
    STEEL,
    TOP_FLANGE,
    compressed,
    flanges,
    gb50010,
    least_ratio,
    limit_depth,
    stress_block,
    weak_concrete,
)

CALC_ID = "mechanical/R-2002"


def _formula(v, ctx):
    h0 = v["height"] - v["tension_cover"]
    if h0 <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: tension_cover must be below height.",
            hint="It is the distance from the edge to the centre of the bars.",
        )
    grade, steel, b, area = v["concrete"], v["steel"], v["width"], v["tension_steel"]
    wide, thick, low_wide, low_thick = flanges(v, CALC_ID)
    fy = STEEL[steel][1]
    alpha, _ = stress_block(grade)
    stress = alpha * CONCRETE[grade][0]
    limit = limit_depth(grade, steel)
    extra, top = v["compression_steel"], v["compression_cover"]
    if extra > 0.0 and top is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: compression_steel needs compression_cover.",
            hint="Distance from the compressed edge to the centre of the compression bars.",
        )
    if extra > 0.0 and top >= h0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the compression bars lie below the tension bars.",
            hint="Check compression_cover and tension_cover.",
        )

    def with_steel(second):
        """Capacity and depth of the stress block for the compression steel that counts."""
        force = (area - second) * fy
        if force <= 0.0:
            return None, 0.0
        x = force / (stress * wide)
        if x > thick and wide > b:
            x = thick + (force - stress * wide * thick) / (stress * b)
        x = min(x, limit * h0)
        zone, first = compressed(x, b, wide, thick)
        return stress * (zone * h0 - first) + second * fy * ((h0 - top) if second > 0.0 else 0.0), x

    capacity, depth = with_steel(extra)
    counted, case = extra, 1.0
    if extra > 0.0 and depth < 2.0 * top * (1.0 - 1e-12):
        lever, (alone, alone_depth) = area * fy * (h0 - top), with_steel(0.0)
        if alone >= lever:
            capacity, depth, counted, case = alone, alone_depth, 0.0, 3.0
        else:
            capacity, case = lever, 2.0
        ctx.warn(
            "compression_steel_not_yielding",
            "The stress block is thinner than twice compression_cover, so the compression steel does not reach its strength.",
        )
    if case != 2.0 and depth >= limit * h0 * (1.0 - 1e-12):
        ctx.warn(
            "too_much_steel",
            "The concrete fails before the tension steel yields. Only the part of the steel up to the limit depth counts, and the failure comes without notice.",
        )
    share = least_ratio(grade, steel)
    least = share * (b * v["height"] + (low_wide - b) * low_thick)
    if area < least * (1.0 - 1e-9):
        ctx.warn(
            "too_little_steel",
            f"The tension steel is below the smallest area of {least:.4g} mm². The beam can fail as soon as it cracks.",
        )
    weak_concrete(grade, steel, ctx)
    result = {
        "capacity": capacity / 1e6,
        "block_depth": depth,
        "relative_depth": depth / h0,
        "limit_depth": limit,
        "case": case,
        "counted_compression_steel": counted,
        "minimum_steel": least,
        "steel_ratio": 100.0 * area / (b * h0),
        "effective_depth": h0,
    }
    if v["moment"] is not None:
        result["utilization"] = 100.0 * v["moment"] * 1e6 / capacity
        if result["utilization"] > 100.0 * (1.0 + 1e-9):
            ctx.warn("overloaded", f"The moment is {result['utilization']:.4g} % of the capacity.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Bending capacity of a beam with given bars (GB/T 50010)",
        version="1.0.0",
        summary="Largest design moment of a rectangular, T- or I-section with known tension and compression bars, and how far it is used, to GB/T 50010, 6.2.10, 6.2.11 and 6.2.14.",
        keywords=(
            "moment capacity",
            "existing beam",
            "bending resistance",
            "check of a beam",
            "doubly reinforced",
            "T-beam capacity",
            "受弯承载力",
            "承载力复核",
            "双筋截面",
            "单筋截面",
            "T形梁",
            "已有梁复核",
            "GB 50010",
        ),
        inputs=(
            positive("width", "Width of the beam, or of its web.", "mm", "b"),
            positive("height", "Height of the beam.", "mm", "h"),
            positive("tension_cover", "Distance from the tension edge to the centre of the tension bars.", "mm", "a_s"),
            positive("tension_steel", "Area of the tension bars.", "mm**2", "A_s"),
            zero(
                "compression_steel",
                "Area of the compression bars. Leave out to neglect them.",
                "mm**2",
                "A'_s",
                "bars on the compressed side are neglected",
            ),
            positive(
                "compression_cover",
                "Distance from the compressed edge to the centre of the compression bars.",
                "mm",
                "a'_s",
                False,
            ),
            CONCRETE_GRADE,
            BARS,
            *TOP_FLANGE,
            *BOTTOM_FLANGE,
            not_negative("moment", "Design moment, for the utilization.", "kN*m", "M", False),
        ),
        outputs=(
            Output("capacity", "Largest design moment.", "kN*m", "M_u"),
            Output("utilization", "Moment over capacity.", "percent", "η"),
            Output("block_depth", "Depth of the stress block.", "mm", "x"),
            Output("relative_depth", "Depth of the stress block over the effective depth.", "1", "ξ"),
            Output("limit_depth", "Largest relative depth for which the tension steel yields.", "1", "ξ_b"),
            Output(
                "case",
                "1: general equations, 2: moment about the compression bars (6.2.14), 3: compression bars neglected.",
                "1",
                "k_c",
            ),
            Output("counted_compression_steel", "Compression steel in the equations.", "mm**2", "A'_c"),
            Output("minimum_steel", "Smallest area of tension steel.", "mm**2", "A_min"),
            Output("steel_ratio", "Tension steel over b·h_0.", "percent", "ρ"),
            Output("effective_depth", "Effective depth.", "mm", "h_0"),
        ),
        formulas=(
            "h_0 = h − a_s",
            "α_1·f_c·A_c = f_y·(A_s − A'_s), A_c = compressed area of depth x, x ≤ ξ_b·h_0",
            "x ≤ h'_f: A_c = b'_f·x; x > h'_f: A_c = b·x + (b'_f − b)·h'_f",
            "M_u = α_1·f_c·A_c·z_c + f_y·A'_s·(h_0 − a'_s), z_c = lever arm of A_c to the tension bars",
            "x < 2·a'_s: M_u = f_y·A_s·(h − a_s − a'_s), or without A'_s if this gives more",
            "η = M/M_u",
            "A_min = ρ_min·(b·h + (b_f − b)·h_f)",
        ),
        assumptions=(
            ALONG,
            "The compression bars have the same grade as the tension bars.",
        ),
        limitations=(
            SCOPE,
            "The bars must be anchored so that they reach their strength at this section (C-1411).",
            "No axial force and no prestress.",
            "For an old beam use the strengths that tests show, and check corrosion and cracks first.",
        ),
        sources=(
            gb50010(
                "6.2.6, 6.2.7, 6.2.10, 6.2.11 and 6.2.14",
                "Bending capacity; the commentary allows to neglect the compression bars.",
            ),
            gb50010("Table 8.5.1", "Smallest reinforcement."),
        ),
        related=(
            "mechanical/R-2001",
            "mechanical/R-1409",
            "mechanical/R-2003",
            "mechanical/C-1403",
        ),
        formula=_formula,
    )
)

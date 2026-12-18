"""mechanical/G-1208 — plastic section modulus and plastic neutral axis of a section built up from plates."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from .g1206_built_up_section_properties import elastic_properties, plate_fields, read_plates, warn_overlap

CALC_ID = "mechanical/G-1208"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

PLASTIC = Source(
    title="Plastic section modulus and equal-area axis (Horne, Plastic Theory of Structures; Neal, The Plastic "
    "Methods of Structural Analysis)",
    license_status="public_domain",
    note="In full plasticity of a homogeneous section the neutral axis divides the area into two equal parts; "
    "the plastic modulus is the sum of the first moments of the two parts about that axis.",
)


def equal_area_axis(strips: list[tuple[float, float, float]]) -> float:
    """Position that halves the area of strips given as (breadth, low edge, high edge) along one direction.

    Where the half-area level falls in a gap between strips, the middle of the gap is returned.
    """
    half = sum(b * (hi - lo) for b, lo, hi in strips) / 2.0
    edges = sorted({edge for _, lo, hi in strips for edge in (lo, hi)})

    def below(level: float) -> float:
        return sum(b * (min(max(level, lo), hi) - lo) for b, lo, hi in strips)

    for lo, hi in zip(edges[:-1], edges[1:], strict=True):
        a_lo, a_hi = below(lo), below(hi)
        if a_lo <= half <= a_hi:
            if a_hi - a_lo <= 1e-12 * max(half, 1.0):
                return (lo + hi) / 2.0
            position = lo + (half - a_lo) / (a_hi - a_lo) * (hi - lo)
            if abs(a_hi - half) <= 1e-12 * half:
                # exactly at the top of this interval: look for a flat stretch above it
                following = [e for e in edges if e > hi]
                if following and abs(below(following[0]) - half) <= 1e-12 * half:
                    return (hi + following[0]) / 2.0
            return position
    return edges[-1]


def first_moment(strips: list[tuple[float, float, float]], axis: float) -> float:
    """Sum of the first moments of area of both sides about the axis (both taken positive)."""
    total = 0.0
    for b, lo, hi in strips:
        if axis <= lo:
            total += b * (hi - lo) * ((lo + hi) / 2.0 - axis)
        elif axis >= hi:
            total += b * (hi - lo) * (axis - (lo + hi) / 2.0)
        else:
            total += b * ((hi - axis) ** 2 + (axis - lo) ** 2) / 2.0
    return total


def plastic_properties(plates: list[tuple[float, float, float, float]]) -> dict[str, float]:
    """Plastic neutral axes and plastic moduli about the horizontal (x) and vertical (y) axes."""
    horizontal = [(b, y - h / 2.0, y + h / 2.0) for b, h, _, y in plates]
    vertical = [(h, x - b / 2.0, x + b / 2.0) for b, h, x, _ in plates]
    pna_y, pna_x = equal_area_axis(horizontal), equal_area_axis(vertical)
    return {
        "pna_y": pna_y,
        "pna_x": pna_x,
        "zx": first_moment(horizontal, pna_y),
        "zy": first_moment(vertical, pna_x),
    }


def _formula(v, ctx):
    plates = read_plates(v["plates"], CALC_ID)
    warn_overlap(plates, ctx)
    plastic = plastic_properties(plates)
    elastic = elastic_properties(plates)
    wx = elastic["ix"] / max(elastic["top"], elastic["bottom"])
    wy = elastic["iy"] / max(elastic["left"], elastic["right"])
    out = {
        "plastic_modulus_x": plastic["zx"],
        "plastic_modulus_y": plastic["zy"],
        "plastic_axis_y": plastic["pna_y"],
        "plastic_axis_x": plastic["pna_x"],
        "shape_factor_x": plastic["zx"] / wx,
        "shape_factor_y": plastic["zy"] / wy,
        "centroid_y": elastic["cy"],
        "centroid_x": elastic["cx"],
        "area": elastic["area"],
    }
    if v["yield_strength"] is not None:
        out["plastic_moment_x"] = plastic["zx"] * v["yield_strength"] / 1.0e6
        out["plastic_moment_y"] = plastic["zy"] * v["yield_strength"] / 1.0e6
    if abs(elastic["ixy"]) > 1e-6 * min(elastic["ix"], elastic["iy"]):
        ctx.warn(
            "axes_not_principal",
            "The section has no axis of symmetry parallel to x or y. The plastic moduli are for bending "
            "constrained about the x and y axes; free bending follows other axes.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Plastic section modulus and plastic neutral axis of a section built up from plates",
        version="1.0.0",
        summary=(
            "Plastic section moduli of any section made of rectangular plates with sides parallel to the axes, "
            "about the horizontal and the vertical axis. The plastic neutral axis is the equal-area axis, "
            "which differs from the centroid in sections that are not symmetric about the bending axis, such "
            "as tees and monosymmetric I sections. Also returns the shape factors and, with the yield "
            "strength, the plastic moments."
        ),
        keywords=(
            "plastic section modulus",
            "plastic neutral axis",
            "equal area axis",
            "shape factor",
            "plastic moment",
            "monosymmetric section",
            "tee section plastic modulus",
            "塑性截面模量",
            "塑性中和轴",
            "等面积轴",
            "形状系数",
            "塑性弯矩",
        ),
        inputs=(
            Param(
                "plates",
                "Rectangular plates that make up the section, in any order.",
                kind="table",
                fields=plate_fields(),
            ),
            Param(
                "yield_strength",
                "Yield strength, to get the plastic moments. Optional.",
                unit="MPa",
                symbol="f_y",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("plastic_modulus_x", "Plastic section modulus about the horizontal axis.", "mm**3", "W_pl,x"),
            Output("plastic_modulus_y", "Plastic section modulus about the vertical axis.", "mm**3", "W_pl,y"),
            Output(
                "plastic_axis_y",
                "Height of the plastic neutral axis for bending about the horizontal axis, from the plate datum.",
                "mm",
                "y_p",
            ),
            Output(
                "plastic_axis_x",
                "Position of the plastic neutral axis for bending about the vertical axis, from the plate datum.",
                "mm",
                "x_p",
            ),
            Output("shape_factor_x", "W_pl,x over the smaller elastic modulus about the same axis.", "1"),
            Output("shape_factor_y", "W_pl,y over the smaller elastic modulus about the same axis.", "1"),
            Output("plastic_moment_x", "f_y·W_pl,x, when the yield strength is given.", "kN*m", "M_pl,x"),
            Output("plastic_moment_y", "f_y·W_pl,y, when the yield strength is given.", "kN*m", "M_pl,y"),
            Output(
                "centroid_y", "Height of the centroid, for comparison with the plastic axis.", "mm", intermediate=True
            ),
            Output("centroid_x", "Horizontal position of the centroid.", "mm", intermediate=True),
            Output("area", "Cross-sectional area.", "mm**2", "A", intermediate=True),
        ),
        formulas=(
            "plastic neutral axis: area above = area below = A/2",
            "W_pl = Σ A_i·|d_i|, with d_i the distance of each part's centroid from the plastic neutral axis",
            "shape factor = W_pl/W_el",
            "M_pl = f_y·W_pl",
        ),
        assumptions=(
            "One material with the same yield strength in tension and compression; no axial force.",
            "All plates are rectangles with sides parallel to the axes.",
        ),
        limitations=(
            "Hybrid sections with different steel grades are not covered.",
            "Whether the section can reach its plastic moment depends on its class or compactness, which is "
            "not checked here.",
            "If half the area lies on each side of a gap between plates, the axis is reported at the middle of the gap.",
        ),
        sources=(PLASTIC,),
        related=("mechanical/G-1206", "mechanical/G-1209", "mechanical/G-1201"),
        formula=_formula,
    )
)

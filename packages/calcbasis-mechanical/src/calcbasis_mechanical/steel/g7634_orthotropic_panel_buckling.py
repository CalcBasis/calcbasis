"""mechanical/G-7634 — orthotropic steel panel with trapezoidal ribs in compression, FHWA orthotropic deck manual, 4.8."""

from __future__ import annotations

from math import hypot, pi, sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7634"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _effective(width, thickness, e, fy):
    if width / thickness < 1.4 * sqrt(e / fy):
        return width
    root = sqrt(e / fy)
    return min(width, 1.92 * thickness * root * (1.0 - 0.38 / (width / thickness) * root))


def _formula(v, ctx):
    top, bottom, spacing, depth = v["rib_top_width"], v["rib_bottom_width"], v["rib_spacing"], v["rib_depth"]
    deck, rib, e, fy = v["deck_thickness"], v["rib_thickness"], v["elastic_modulus"], v["yield_strength"]
    if top >= spacing or bottom > top:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the rib must be narrower than the spacing and not wider at the bottom. No result is returned.",
            hint="Check rib_top_width, rib_bottom_width and rib_spacing.",
        )
    wall = hypot(depth, 0.5 * (top - bottom))
    plates = ((top, deck), (spacing - top, deck), (wall, rib), (wall, rib), (bottom, rib))
    area = sum(b * t for b, t in plates)
    effective = sum(_effective(b, t, e, fy) * t for b, t in plates)
    # distances from the middle of the deck plate
    level = 0.5 * deck + depth
    first = 2.0 * wall * rib * (0.5 * deck + 0.5 * depth) + bottom * rib * level
    axis = first / area
    inertia = (
        spacing * deck**3 / 12.0
        + spacing * deck * axis**2
        + 2.0 * wall * rib * (depth**2 / 12.0 + (0.5 * deck + 0.5 * depth - axis) ** 2)
        + bottom * rib**3 / 12.0
        + bottom * rib * (level - axis) ** 2
    )
    radius = sqrt(inertia / area)
    slender = v["effective_length_factor"] * v["span"] * 1000.0 / radius
    q = effective / area
    elastic = pi**2 * e / slender**2
    if slender <= 4.71 * sqrt(e / (q * fy)):
        critical = q * 0.658 ** (q * fy / elastic) * fy
    else:
        critical = 0.877 * elastic
    out = {
        "critical_stress": critical,
        "compression_resistance": critical * area / 1000.0,
        "reduction_factor": q,
        "slenderness": slender,
        "area": area,
        "inertia": inertia,
        "centroid": axis,
        "elastic_stress": elastic,
        "wall_slenderness": wall / rib,
    }
    if wall / rib > 60.0:
        ctx.warn("slender_wall", "The rib wall has h'/t_r above about 60: this method is then on the unsafe side.")
    stress, moment = v["axial_stress"], v["moment"]
    if stress is not None:
        out["stress_ratio"] = stress / critical
        if stress > critical:
            ctx.warn("buckling", "The axial stress is above the critical stress of the panel.")
        if stress >= elastic:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the axial stress is not below the elastic buckling stress. No result is returned.",
                hint="Use a stiffer rib or a shorter span between the floorbeams.",
            )
        factor = 1.0
        if moment is not None and v["deflection"] is not None:
            psi = pi**2 * v["deflection"] * e * inertia / (moment * 1.0e6 * (v["span"] * 1000.0) ** 2) - 1.0
            factor = 1.0 + psi * stress / elastic
        out["amplification"] = factor / (1.0 - stress / elastic)
        if moment is not None:
            out["amplified_moment"] = out["amplification"] * moment
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Orthotropic steel deck panel in compression: buckling with trapezoidal ribs",
        version="1.0.0",
        summary="Critical stress of an orthotropic steel deck or box flange panel with trapezoidal ribs under longitudinal compression, one rib with its strip of deck plate as a column, with local buckling and the second order moment.",
        keywords=(
            "orthotropic steel deck panel buckling",
            "trapezoidal rib stiffened panel compression strut",
            "closed rib local buckling reduction factor Q",
            "orthotropic deck P-delta amplification",
            "正交异性钢桥面板 受压稳定",
            "U 肋 加劲板 屈曲 有效宽度",
            "U形肋 钢箱梁 顶板 受压",
        ),
        inputs=(
            Param("rib_top_width", "Width of the rib at the deck plate.", unit="mm", symbol="a", **_POS),
            Param("rib_bottom_width", "Width of the rib at the bottom.", unit="mm", symbol="b_b", **_POS),
            Param(
                "rib_depth",
                "Depth from the underside of the deck plate to the middle of the rib bottom.",
                unit="mm",
                symbol="h_r",
                **_POS,
            ),
            Param("rib_spacing", "Spacing of the ribs, a + e.", unit="mm", symbol="s", **_POS),
            Param("deck_thickness", "Thickness of the deck plate.", unit="mm", symbol="t_d", **_POS),
            Param("rib_thickness", "Thickness of the rib.", unit="mm", symbol="t_r", **_POS),
            Param("span", "Span between the floorbeams.", unit="m", symbol="L", **_POS),
            Param(
                "effective_length_factor",
                "Effective length factor.",
                unit="1",
                symbol="K",
                default=1.0,
                default_reason="Pinned at the floorbeams.",
                **_POS,
            ),
            Param("yield_strength", "Yield strength.", unit="MPa", symbol="F_y", **_POS),
            Param(
                "elastic_modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                default=200000.0,
                default_reason="Steel, 29,000 ksi rounded.",
                **_POS,
            ),
            Param(
                "axial_stress",
                "Factored axial stress from compression alone.",
                unit="MPa",
                symbol="f_u",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "moment",
                "Largest first order moment of one rib from the loads across the panel.",
                unit="kN*m",
                symbol="M_o",
                required=False,
                **_POS,
            ),
            Param(
                "deflection",
                "Largest deflection from these loads.",
                unit="mm",
                symbol="δ_o",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("critical_stress", "Critical stress, without a resistance factor.", "MPa", "F_cr"),
            Output("stress_ratio", "Axial stress over the critical stress.", "1", "f_u/F_cr"),
            Output("compression_resistance", "Critical force of one rib with its deck strip.", "kN", "P_cr"),
            Output("amplification", "Factor on the first order moment.", "1", "B_1"),
            Output("amplified_moment", "Moment with second order effect.", "kN*m", "M_u"),
            Output("reduction_factor", "Reduction for local buckling.", "1", "Q"),
            Output("slenderness", "Slenderness of the strut.", "1", "λ", intermediate=True),
            Output("area", "Area of one rib with its deck strip.", "mm^2", "A", intermediate=True),
            Output("inertia", "Second moment of area of the strut.", "mm^4", "I", intermediate=True),
            Output("centroid", "Centroid below the middle of the deck plate.", "mm", "z_c", intermediate=True),
            Output("elastic_stress", "Elastic buckling stress.", "MPa", "F_e", intermediate=True),
            Output("wall_slenderness", "Slenderness of the rib wall.", "1", "h'/t_r", intermediate=True),
        ),
        formulas=(
            "b_e = 1.92·t·√(E/F_y)·[1 − 0.38·(t/b)·√(E/F_y)] ≤ b",
            "b_e = b for b/t < 1.4·√(E/F_y)",
            "Q = A_eff/A",
            "λ = K·L/√(I/A), F_e = π²·E/λ²",
            "Stocky: F_cr = Q·0.658^(Q·F_y/F_e)·F_y",
            "Slender: F_cr = 0.877·F_e",
            "Stocky means λ ≤ 4.71·√[E/(Q·F_y)]",
            "ψ = π²·δ_o·E·I/(M_o·L²) − 1",
            "B_1 = [1 + ψ·f_u/F_e]/(1 − f_u/F_e)",
            "M_u = B_1·M_o",
        ),
        assumptions=(
            "The rib is made of straight plates. The rounded corners are left out.",
            "Local buckling is worked out with f = F_y, on the safe side.",
            "Without M_o and δ_o the factor C_m is 1.",
        ),
        limitations=(
            "The bending across the panel and the torsional stiffness of the ribs are neglected, on the safe side.",
            "For stocky panels residual stresses can make the result a little unsafe, as the manual notes.",
            "No resistance factor is applied. Use the one of your code.",
            "Open ribs and wheel load effects are not covered.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(fhwa("orthotropic", "4.8.1, 4.8.2 and 4.8.5, equations 4-7 to 4-15 (pages 62 to 68)"),),
        related=(
            "mechanical/G-7635",
            "mechanical/G-7609",
        ),
        formula=_formula,
    )
)

"""mechanical/G-1219 — kern (core) of a doubly symmetric section and its radii of gyration."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-1219"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

KERN = Source(
    title="Kern of a cross-section from the linear stress distribution (own derivation, restated in our own words)",
    license_status="own_derivation",
    note=(
        "A force N at eccentricities e_y, e_z gives σ = (N/A)(1 + e_z·z/i_y² + e_y·y/i_z²) with i² = I/A. The stress "
        "keeps one sign when the smallest value over the section is not opposite to N, that is when the bracket is "
        "not negative anywhere on the convex outline. For a doubly symmetric section inside an h × b rectangle that "
        "it touches at the corners the smallest bracket is 1 − |e_z|·h/(2i_y²) − |e_y|·b/(2i_z²), so the kern is a "
        "rhombus with half-diagonals k_z = 2i_y²/h = W_y/A and k_y = 2i_z²/b = W_z/A. For a round section only "
        "e = √(e_y² + e_z²) matters and the kern is a circle of radius 2i²/D = W/A. Areas and second moments are "
        "sums of rectangles or circles; root radii and tube corner radii are ignored."
    ),
)

_NEEDS = {
    "rectangle": ("depth", "width"),
    "i_section": ("depth", "width", "flange_thickness", "web_thickness"),
    "rectangular_tube": ("depth", "width", "wall_thickness"),
    "round": ("diameter",),
}


def _bad(msg, hint):
    raise CalcError("invalid_value", msg, hint=hint)


def _formula(v, ctx):
    shape = v["shape"]
    for k in _NEEDS[shape]:
        if v[k] is None:
            raise CalcError("missing_input", f"Shape {shape} needs {k}.", hint=f"Give {k}.")
    t = v["wall_thickness"]
    if shape == "round":
        d = v["diameter"]
        if t is not None and 2 * t > d:
            _bad("The wall is thicker than the radius.", "Reduce t, or leave it out for a solid bar.")
        di = d - 2 * t if t is not None else 0.0
        area = math.pi * (d**2 - di**2) / 4
        iy = iz = math.pi * (d**4 - di**4) / 64
        h = b = d
    else:
        h, b = v["depth"], v["width"]
        if shape == "rectangle":
            hi = bi = 0.0
        elif shape == "i_section":
            tf, tw = v["flange_thickness"], v["web_thickness"]
            if 2 * tf >= h or tw > b:
                _bad("The plates do not form an I-section.", "Check h, b, t_f and t_w.")
            hi, bi = h - 2 * tf, b - tw
        else:
            if 2 * t >= min(h, b):
                _bad("The walls fill the tube.", "Reduce t, or use shape rectangle.")
            hi, bi = h - 2 * t, b - 2 * t
        area = b * h - bi * hi
        iy = (b * h**3 - bi * hi**3) / 12
        if shape == "i_section":
            iz = (2 * tf * b**3 + hi * tw**3) / 12
        else:
            iz = (h * b**3 - hi * bi**3) / 12
    kz, ky = 2 * iy / (area * h), 2 * iz / (area * b)
    ry, rz = math.sqrt(iy / area), math.sqrt(iz / area)
    ez, ey = abs(v["eccentricity_z"]), abs(v["eccentricity_y"])
    use = math.hypot(ez, ey) / kz if shape == "round" else ez / kz + ey / ky
    out = {
        "kern_z": kz,
        "kern_y": ky,
        "kern_utilization": use,
        "radius_of_gyration_y": ry,
        "radius_of_gyration_z": rz,
        "radius_ratio_y": ry / h,
        "radius_ratio_z": rz / b,
        "area": area,
        "inertia_y": iy,
        "inertia_z": iz,
    }
    if v["axial_force"] is not None:
        s0 = v["axial_force"] * 1e3 / area
        near, far = s0 * (1 + use), s0 * (1 - use)
        out["stress_near_side"] = near
        out["stress_far_side"] = 0.0 if abs(far) < 1e-9 * abs(s0) else far
    if use > 1 + 1e-9:
        ctx.warn("outside_kern", "The force acts outside the kern: the stress changes sign across the section.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Section kern and radii of gyration (rectangle, I-section, tube, round)",
        version="1.0.0",
        tier="open",
        summary=(
            "Kern (core) of a doubly symmetric section: how far from the centroid an axial force may act along "
            "each axis, or along both at once, before the stress changes sign, with the exact radii of gyration, "
            "their ratio to the outside dimensions for quick sizing, and the stresses on the two sides for a given "
            "force and eccentricity."
        ),
        keywords=(
            "section kern",
            "core of section",
            "middle third rule",
            "radius of gyration ratio",
            "截面核心 偏心受压",
            "回转半径 估算",
        ),
        inputs=(
            Param("shape", "Section shape.", kind="choice", choices=tuple(_NEEDS)),
            Param("depth", "Outside depth h along z.", unit="mm", symbol="h", required=False, **_POS),
            Param("width", "Outside width b along y.", unit="mm", symbol="b", required=False, **_POS),
            Param("diameter", "Outside diameter (round).", unit="mm", symbol="D", required=False, **_POS),
            Param("flange_thickness", "Flange thickness (I-section).", unit="mm", symbol="t_f", required=False, **_POS),
            Param("web_thickness", "Web thickness (I-section).", unit="mm", symbol="t_w", required=False, **_POS),
            Param(
                "wall_thickness",
                "Wall thickness (tubes; leave out for a solid round bar).",
                unit="mm",
                symbol="t",
                required=False,
                **_POS,
            ),
            Param("axial_force", "Axial force, for the stresses.", unit="kN", symbol="N", required=False),
            Param(
                "eccentricity_z",
                "Eccentricity of the force along z (bending about y).",
                unit="mm",
                symbol="e_z",
                required=False,
                default=0.0,
                default_reason="no eccentricity along z",
            ),
            Param(
                "eccentricity_y",
                "Eccentricity of the force along y (bending about z).",
                unit="mm",
                symbol="e_y",
                required=False,
                default=0.0,
                default_reason="no eccentricity along y",
            ),
        ),
        outputs=(
            Output("kern_z", "Kern distance along z from the centroid, W_y/A.", "mm", "k_z"),
            Output("kern_y", "Kern distance along y from the centroid, W_z/A.", "mm", "k_y"),
            Output("kern_utilization", "Position of the force in the kern (≤ 1 is inside).", "1", "u_k"),
            Output("stress_near_side", "Stress at the most stressed corner or edge (sign of N).", "MPa", "σ_1"),
            Output("stress_far_side", "Stress at the opposite corner or edge.", "MPa", "σ_2"),
            Output("radius_of_gyration_y", "Radius of gyration about y (strong axis of an I).", "mm", "i_y"),
            Output("radius_of_gyration_z", "Radius of gyration about z.", "mm", "i_z"),
            Output("radius_ratio_y", "i_y/h.", "1", "i_y/h", True),
            Output("radius_ratio_z", "i_z/b.", "1", "i_z/b", True),
            Output("area", "Area.", "mm**2", "A", True),
            Output("inertia_y", "Second moment of area about y.", "mm**4", "I_y", True),
            Output("inertia_z", "Second moment of area about z.", "mm**4", "I_z", True),
        ),
        formulas=(
            "k_z = 2I_y/(A·h);   k_y = 2I_z/(A·b)",
            "u_k = |e_z|/k_z + |e_y|/k_y   (round: √(e_z² + e_y²)/k)",
            "σ_1 = (N/A)(1 + u_k);   σ_2 = (N/A)(1 − u_k)",
            "i_y = √(I_y/A);   i_z = √(I_z/A)",
        ),
        assumptions=(
            "Linear elastic stress distribution on the full section; root radii and tube corner radii ignored.",
            "The section touches the corners of its h × b outline, so the corners govern.",
        ),
        limitations=(
            "Doubly symmetric sections only. No second-order effects, buckling or stress redistribution after "
            "cracking or uplift.",
        ),
        sources=(KERN,),
        related=("mechanical/G-1201", "mechanical/G-1202", "mechanical/G-1203"),
        formula=_formula,
    )
)

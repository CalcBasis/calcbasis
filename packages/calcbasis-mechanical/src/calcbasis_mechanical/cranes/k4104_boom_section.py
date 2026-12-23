"""mechanical/K-4104 — section properties of a telescopic boom."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import positive

CALC_ID = "mechanical/K-4104"
SHAPES = {
    "flat": "Flat bottom plate, a box",
    "folded": "Bottom with two bends, a six-sided section",
    "round": "Half circle at the bottom, a U section",
}


def _formula(v, ctx):
    width, side, shape = v["width"], v["side_height"], v["bottom"]
    top_t, side_t, low_t = v["top_thickness"], v["side_thickness"], v["bottom_thickness"]
    parts = [(width, top_t, 0.0, width**3 / 12.0, 0.0)]  # length, thickness, depth of center, ∫y²ds, own ∫z²ds
    parts.append((2.0 * side, side_t, side / 2.0, side * width**2 / 2.0, side**3 / 6.0))
    cell = width * side
    depth = side
    if shape == "folded":
        drop, flat = v["fold_depth"], v["flat_width"]
        if drop is None or flat is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a folded bottom needs fold_depth and flat_width.",
                hint="Enter both, or choose another bottom.",
            )
        if flat >= width:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the flat part is as wide as the boom.",
                hint="flat_width must be smaller than width. For a box choose the flat bottom.",
            )
        run = (width - flat) / 2.0
        slant = math.hypot(run, drop)
        middle = (width + flat) / 4.0
        parts.append(
            (2.0 * slant, low_t, side + drop / 2.0, 2.0 * slant * (middle**2 + run**2 / 12.0), slant * drop**2 / 6.0)
        )
        parts.append((flat, low_t, side + drop, flat**3 / 12.0, 0.0))
        cell += (width + flat) / 2.0 * drop
        depth += drop
    elif shape == "round":
        radius = width / 2.0
        arc = math.pi * radius
        inside = 2.0 * radius / math.pi
        parts.append((arc, low_t, side + inside, arc * radius**2 / 2.0, arc * (radius**2 / 2.0 - inside**2)))
        cell += math.pi * radius**2 / 2.0
        depth += radius
    else:
        parts.append((width, low_t, side, width**3 / 12.0, 0.0))
    area = sum(s * t for s, t, *_ in parts)
    center = sum(s * t * z for s, t, z, *_ in parts) / area
    vertical = sum(t * (own + s * (z - center) ** 2) for s, t, z, _, own in parts)
    sideways = sum(t * wide for _, t, _, wide, _ in parts)
    torsion = 4.0 * cell**2 / sum(s / t for s, t, *_ in parts)
    top_edge, low_edge = center + top_t / 2.0, depth - center + low_t / 2.0
    return {
        "area": area / 100.0,
        "center_depth": center,
        "inertia_vertical": vertical / 1e4,
        "inertia_side": sideways / 1e4,
        "modulus_top": vertical / top_edge / 1e3,
        "modulus_bottom": vertical / low_edge / 1e3,
        "modulus_side": sideways / ((width + side_t) / 2.0) / 1e3,
        "torsion_constant": torsion / 1e4,
        "enclosed_area": cell / 100.0,
        "mass_per_length": area * 1e-6 * v["density"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Telescopic boom: section properties",
        version="1.0.0",
        summary="Area, center, second moments of area, section moduli and torsion constant of a telescopic boom with a flat, folded or round bottom.",
        keywords=(
            "telescopic boom section properties",
            "boom section inertia",
            "hexagonal boom section",
            "U shaped boom section modulus",
            "伸缩臂 截面性质",
            "六边形臂 U形臂 截面",
            "吊臂 惯性矩 截面模量",
        ),
        inputs=(
            Param(
                "bottom",
                "Shape of the bottom: flat, folded (two bends) or round (half circle).",
                kind="choice",
                choices=tuple(SHAPES),
            ),
            positive("width", "Width between the mid-lines of the side plates.", "mm", "b"),
            positive(
                "side_height", "Height of the straight side plates, from the mid-line of the top plate.", "mm", "h_s"
            ),
            positive("top_thickness", "Thickness of the top plate.", "mm", "t_o"),
            positive("side_thickness", "Thickness of the side plates.", "mm", "t_s"),
            positive("bottom_thickness", "Thickness of the bottom, with its slanted or round part.", "mm", "t_u"),
            positive("fold_depth", "Folded bottom: depth of the slanted part.", "mm", "d_f", required=False),
            positive("flat_width", "Folded bottom: width of the flat part at the bottom.", "mm", "b_f", required=False),
            Param(
                "density",
                "Density of the steel.",
                unit="kg/m**3",
                symbol="ρ",
                default=7850.0,
                default_reason="structural steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("area", "Area of the section.", "cm**2", "A"),
            Output("center_depth", "Center of area below the mid-line of the top plate.", "mm", "z_c"),
            Output("inertia_vertical", "Second moment of area for vertical bending.", "cm**4", "I_y"),
            Output("inertia_side", "Second moment of area for side bending.", "cm**4", "I_z"),
            Output("modulus_top", "Section modulus at the top.", "cm**3", "W_o"),
            Output("modulus_bottom", "Section modulus at the bottom.", "cm**3", "W_u"),
            Output("modulus_side", "Section modulus at the side.", "cm**3", "W_z"),
            Output("torsion_constant", "Torsion constant of the closed section.", "cm**4", "I_t"),
            Output("enclosed_area", "Area inside the mid-lines.", "cm**2", "A_0"),
            Output("mass_per_length", "Mass per metre, without stiffeners and pads.", "kg/m", "m"),
        ),
        formulas=(
            "A = Σ s_i·t_i, z_c = Σ s_i·t_i·z_i/A",
            "I_y = Σ t_i·∫(z − z_c)² ds, I_z = Σ t_i·∫y² ds",
            "W_o = I_y/(z_c + t_o/2), W_u = I_y/(h_t − z_c + t_u/2), W_z = 2·I_z/(b + t_s)",
            "I_t = 4·A_0²/Σ(s_i/t_i)",
            "m = ρ·A",
        ),
        assumptions=(
            "The plates are thin: their area lies on the mid-line, and the corners are sharp.",
            "The whole section works. Thin plates that buckle carry less.",
        ),
        limitations=(
            "Thick plates in a small section make an error of a few percent.",
            "Pads, stiffeners, welds, holes and the round corners of bent plates are left out.",
            "Check the buckling of the plates and the pressure of the pads on their own.",
        ),
        sources=(
            Source(
                title="Section properties of thin plates",
                license_status="own_derivation",
                note="Sums and integrals along the mid-line, and the torsion constant of a thin closed section, derived for this page.",
            ),
        ),
        related=("mechanical/K-4102", "mechanical/K-2309", "mechanical/K-2301"),
        formula=_formula,
    )
)

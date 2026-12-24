"""mechanical/A-5105 — stiffness of hollow extruded decks (mechanics)."""

from __future__ import annotations

from math import hypot, pi

from calcbasis import Calculation, Output, Source, register

from ._en1999 import bad, choice, positive

CALC_ID = "mechanical/A-5105"


def _formula(v, ctx):
    young, nu = v["youngs_modulus"], v["poisson_ratio"]
    upper, lower, web = v["upper_thickness"], v["lower_thickness"], v["web_thickness"]
    depth, pitch = v["sheet_distance"], v["pitch"]
    if depth <= (upper + lower) / 2.0:
        raise bad("The sheets touch.", "sheet_distance runs between the middles of the two sheets.")
    slope = hypot(depth, pitch / 2.0)
    webs = 2.0 * web * slope / pitch if v["webs"] == "inclined" else web * depth / pitch
    area = upper + lower + webs
    level = (upper * depth + webs * depth / 2.0) / area
    inertia = (
        upper * (depth - level) ** 2
        + lower * level**2
        + webs * ((depth / 2.0 - level) ** 2 + depth**2 / 12.0)
        + (upper**3 + lower**3) / 12.0
    )
    pair = upper * lower / (upper + lower) * depth**2
    across = young * (pair + (upper**3 + lower**3) / 12.0)
    if v["webs"] == "inclined":
        shear = young * web * (depth / slope) ** 2 * (pitch / 2.0 / slope)
    else:
        plate = young / (12.0 * (1.0 - nu**2))
        turn = depth * pitch / (6.0 * plate * web**3)
        first, second = (pitch**2 / (12.0 * plate * t**3) + 2.0 * turn for t in (upper, lower))
        shear = (first + second + 2.0 * turn) / (first * second - turn**2)
    out = {
        "stiffness_along": young * inertia / 1.0e6,
        "stiffness_across": across / 1.0e6,
        "stiffness_twist": young / (1.0 + nu) * pair / 1.0e6,
        "shear_stiffness_across": shear,
        "inertia": inertia,
        "modulus_upper": inertia / (depth - level + upper / 2.0),
        "modulus_lower": inertia / (level + lower / 2.0),
        "area": area,
        "mass": area * v["density"] / 1.0e3,
    }
    if v["wave_width"] is not None:
        out["effective_across"] = out["stiffness_across"] / (1.0 + pi**2 * across / (shear * v["wave_width"] ** 2))
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Stiffness of hollow extruded aluminium deck panels",
        version="1.0.0",
        summary=(
            "Bending, twisting and shear stiffness per width of a hollow aluminium deck with two sheets and "
            "upright or sloping webs, treated as an orthotropic plate."
        ),
        keywords=(
            "hollow extruded aluminium deck equivalent stiffness",
            "orthotropic plate Dx Dy H aluminum bridge deck",
            "multi-cell panel transverse shear stiffness",
            "铝合金 桥面板 等效刚度",
            "多腔挤压板 正交异性 刚度",
        ),
        inputs=(
            choice(
                "webs",
                (
                    "upright: webs at right angles to the sheets; inclined: a zigzag of sloping webs that meet at "
                    "the sheets."
                ),
                "upright",
                "inclined",
            ),
            positive("upper_thickness", "Thickness of the upper sheet.", "mm", "t_1"),
            positive("lower_thickness", "Thickness of the lower sheet.", "mm", "t_2"),
            positive("web_thickness", "Thickness of a web.", "mm", "t_w"),
            positive("sheet_distance", "Distance between the middles of the two sheets.", "mm", "h"),
            positive(
                "pitch",
                ("upright: distance between webs; inclined: distance between neighbouring joints on the same sheet."),
                "mm",
                "p",
            ),
            positive(
                "wave_width",
                (
                    "Width over which the panel bends across the webs, such as the distance between hinged edges, "
                    "to count the shear deformation."
                ),
                "mm",
                "b_w",
                required=False,
            ),
            positive(
                "youngs_modulus",
                "Elastic modulus of the aluminium.",
                "MPa",
                "E",
                default=70000.0,
                default_reason="Value of GB 50429 and EN 1999-1-1 for all wrought alloys.",
            ),
            positive(
                "poisson_ratio",
                "Poisson ratio.",
                "1",
                "ν",
                hard_max=0.49,
                default=0.3,
                default_reason="Value of GB 50429 and EN 1999-1-1.",
            ),
            positive(
                "density",
                "Density.",
                "kg/m**3",
                "ρ",
                default=2700.0,
                default_reason="Value of GB 50429 and EN 1999-1-1.",
            ),
        ),
        outputs=(
            Output("stiffness_along", "Bending stiffness along the webs, per width.", "kN*m", "D_x"),
            Output(
                "stiffness_across",
                "Bending stiffness across the webs, per width, without shear deformation.",
                "kN*m",
                "D_y",
            ),
            Output(
                "effective_across", "The same with shear deformation, for a half wave of width b_w.", "kN*m", "D_y,eff"
            ),
            Output("stiffness_twist", "Twisting stiffness of the closed cells, per width.", "kN*m", "H"),
            Output("shear_stiffness_across", "Shear stiffness across the webs, per width.", "kN/m", "S_y"),
            Output("inertia", "Second moment of area along the webs, per width.", "mm**4/mm", "I_x"),
            Output("modulus_upper", "Section modulus at the upper face, per width.", "mm**3/mm", "W_1"),
            Output("modulus_lower", "Section modulus at the lower face, per width.", "mm**3/mm", "W_2"),
            Output("area", "Area per width.", "mm**2/mm", "A"),
            Output("mass", "Mass per area.", "kg/m**2", "m"),
        ),
        formulas=(
            "A_w = t_w·h/p (upright), 2·t_w·√(h² + p²/4)/p (inclined), A = t_1 + t_2 + A_w",
            "z = (t_1 + A_w/2)·h/A",
            "I_x = t_1·(h − z)² + t_2·z² + A_w·((h/2 − z)² + h²/12) + (t_1³ + t_2³)/12, D_x = E·I_x",
            "D_y = E·(t_1·t_2·h²/(t_1 + t_2) + (t_1³ + t_2³)/12)",
            "H = E/(1 + ν)·t_1·t_2·h²/(t_1 + t_2)",
            "inclined: S_y = E·t_w·sin²θ·cosθ, tan θ = 2·h/p",
            "upright: a_i = p²/(12·D_i) + 2·c, c = h·p/(6·D_w), D = E·t³/(12·(1 − ν²)) of each wall",
            "upright: S_y = (a_1 + a_2 + 2·c)/(a_1·a_2 − c²)",
            "D_y,eff = D_y/(1 + π²·D_y/(S_y·b_w²))",
        ),
        assumptions=(
            "The panel is much wider than one cell, and all joints of the walls are rigid.",
            "H is the value in the plate equation D_x·w,xxxx + 2·H·w,xxyy + D_y·w,yyyy = p.",
        ),
        limitations=(
            ("Upright webs make the panel soft in shear across the webs. Always enter b_w for such panels."),
            (
                "Joints between panels (tongue and groove, bolts) can be weaker than the panel. Then D_y is "
                "smaller or zero."
            ),
            ("Buckling of the sheets under the wheel or in compression is a separate check (A-9602, A-1605)."),
        ),
        sources=(
            Source(
                title="Orthotropic plate with two sheets and webs (own derivation)",
                license_status="own_derivation",
                note=(
                    "Bending from the areas about the common centroid. Twist from the closed shear flow around a "
                    "wide cell section (Bredt), with half of the torque carried by the twisting moments along each "
                    "direction. Shear across upright webs from a frame with points of zero moment at the middle of "
                    "the sheet panels; across sloping webs from the lattice of web members."
                ),
            ),
        ),
        related=(
            "mechanical/A-5104",
            "mechanical/A-9602",
            "mechanical/A-5005",
        ),
        formula=_formula,
    )
)

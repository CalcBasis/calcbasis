"""mechanical/M-7301 — mass and moments of inertia of simple bodies."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._motion import DENSITY, RPM

CALC_ID = "mechanical/M-7301"

BODIES = Source(
    title="Moments of inertia of homogeneous bodies and the parallel axis theorem",
    license_status="public_domain",
    note="Volume integrals of the squared distance from the axis. All cases are checked by numerical integration.",
)
NEEDS = {
    "cylinder": ("diameter", "length"),
    "box": ("width", "height", "length"),
    "sphere": ("diameter",),
    "cone": ("diameter", "length"),
    "torus": ("diameter", "section_diameter"),
}


def _body(v) -> tuple[float, float, float]:
    """Volume in mm³ and the squared radii of gyration about the own axis and across it, in mm²."""
    shape, d, h = v["shape"], v["diameter"], v["length"]
    if shape == "cylinder":
        bore = v["inner_diameter"]
        around = (d**2 + bore**2) / 8.0
        return math.pi / 4.0 * (d**2 - bore**2) * h, around, around / 2.0 + h**2 / 12.0
    if shape == "box":
        b, a = v["width"], v["height"]
        return a * b * h, (a**2 + b**2) / 12.0, (b**2 + h**2) / 12.0
    if shape == "sphere":
        bore = v["inner_diameter"]
        around = (d**5 - bore**5) / (d**3 - bore**3) / 10.0
        return math.pi / 6.0 * (d**3 - bore**3), around, around
    if shape == "cone":
        return math.pi / 12.0 * d**2 * h, 3.0 / 40.0 * d**2, 3.0 / 80.0 * (d**2 + h**2)
    t = v["section_diameter"]
    return math.pi**2 / 4.0 * d * t**2, d**2 / 4.0 + 3.0 * t**2 / 16.0, d**2 / 8.0 + 5.0 * t**2 / 32.0


def _formula(v, ctx):
    shape = v["shape"]
    missing = [name for name in NEEDS[shape] if v[name] is None]
    if missing:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a {shape} needs {', '.join(missing)}.",
            hint=f"For a {shape} give {', '.join(NEEDS[shape])}.",
        )
    if v["inner_diameter"] and shape not in ("cylinder", "sphere"):
        raise CalcError(
            "conflicting_inputs",
            f"{CALC_ID}: inner_diameter is only used for a cylinder or a sphere, not for a {shape}.",
            hint="Leave out inner_diameter, or subtract the hole as a second body.",
        )
    if shape in ("cylinder", "sphere") and v["inner_diameter"] >= v["diameter"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the hole is not smaller than the body.",
            hint="inner_diameter has to be smaller than diameter.",
        )
    if shape == "torus" and v["section_diameter"] > v["diameter"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the ring closes its own hole.",
            hint="diameter is measured from section centre to section centre and has to be larger than section_diameter.",
        )
    volume, around, across = _body(v)
    mass = v["density"] * volume * 1e-9 if v["mass"] is None else v["mass"]
    count = v["count"]
    shift = v["axis_distance"] ** 2
    own, cross = mass * around * 1e-6, mass * across * 1e-6
    turned = cross if v["rotation_axis"] == "across" else own
    total = count * (turned + mass * shift * 1e-6)
    result = {
        "inertia": total,
        "body_mass": mass,
        "total_mass": count * mass,
        "inertia_axial": own,
        "inertia_transverse": cross,
        "radius_of_gyration": 1000.0 * math.sqrt(total / (count * mass)),
        "volume": volume,
    }
    if v["speed"] is not None:
        result["kinetic_energy"] = total * (v["speed"] * RPM) ** 2 / 2000.0
    return result


def _size(name: str, text: str, symbol: str) -> Param:
    return positive(name, text, "mm", symbol, required=False)


register(
    Calculation(
        id=CALC_ID,
        name="Mass and moment of inertia of simple bodies",
        version="1.0.0",
        summary=(
            "Mass and moment of inertia of cylinders, tubes, boxes, spheres, cones and rings about their own axis, across it and "
            "about a parallel axis."
        ),
        keywords=(
            "moment of inertia",
            "mass moment of inertia",
            "parallel axis theorem",
            "radius of gyration",
            "cylinder inertia",
            "转动惯量",
            "圆柱转动惯量",
            "平行轴定理",
            "常见形体惯量",
        ),
        inputs=(
            Param(
                "shape",
                "Shape of the body. torus: a ring of round section.",
                kind="choice",
                choices=("cylinder", "box", "sphere", "cone", "torus"),
                default="cylinder",
                default_reason="most common",
            ),
            _size("diameter", "Outer diameter; for a cone that of the base, for a torus that of the centre line.", "D"),
            Param(
                "inner_diameter",
                "Diameter of a hole along the cylinder or of a hollow in the sphere.",
                unit="mm",
                symbol="d",
                default=0.0,
                default_reason="solid body",
                hard_min=0.0,
            ),
            _size("length", "Length along the axis; for a cone its height.", "L"),
            _size("width", "Width of a box, across the axis.", "B"),
            _size("height", "Height of a box, across the axis.", "H"),
            _size("section_diameter", "Diameter of the section of a torus.", "t"),
            DENSITY,
            positive("mass", "Mass of one body, in place of the density.", "kg", "m", required=False),
            Param(
                "rotation_axis",
                "own: about the axis of the body. across: about an axis through the centre of mass and square to it, for a box "
                "along its height.",
                kind="choice",
                choices=("own", "across"),
                default="own",
                default_reason="body turns about its own axis",
            ),
            Param(
                "axis_distance",
                "Distance from the centre of mass to the parallel axis of rotation.",
                unit="mm",
                symbol="e",
                default=0.0,
                default_reason="axis through the centre of mass",
                hard_min=0.0,
            ),
            Param(
                "count",
                "Number of equal bodies at the same distance.",
                symbol="N",
                default=1,
                default_reason="one body",
                hard_min=1,
                whole=True,
            ),
            positive("speed", "Speed, for the kinetic energy.", "rpm", "n", required=False),
        ),
        outputs=(
            Output("inertia", "Moment of inertia of all bodies about the axis of rotation.", "kg*m**2", "J"),
            Output("body_mass", "Mass of one body.", "kg", "m"),
            Output("total_mass", "Mass of all bodies.", "kg", "m_N"),
            Output("inertia_axial", "Moment of inertia of one body about its own axis.", "kg*m**2", "J_x"),
            Output("inertia_transverse", "Moment of inertia of one body about an axis across.", "kg*m**2", "J_y"),
            Output("radius_of_gyration", "Radius at which the whole mass would give the same inertia.", "mm", "i"),
            Output("volume", "Volume of one body.", "mm**3", "V"),
            Output("kinetic_energy", "Kinetic energy at the given speed.", "kJ", "E_k"),
        ),
        formulas=(
            "cylinder: J_x = m·(D² + d²)/8, J_y = m·(D² + d²)/16 + m·L²/12",
            "box: J_x = m·(B² + H²)/12, J_y = m·(B² + L²)/12",
            "sphere: J_x = J_y = m·(D⁵ − d⁵)/(10·(D³ − d³))",
            "cone: J_x = 3·m·D²/40, J_y = 3·m·(D² + L²)/80",
            "torus: J_x = m·(D²/4 + 3·t²/16), J_y = m·(D²/8 + 5·t²/32)",
            "J = N·(J_x + m·e²) or N·(J_y + m·e²), i = √(J/(N·m))",
            "E_k = J·ω²/2, ω = π·n/30",
        ),
        assumptions=("Homogeneous bodies. The centre of mass of a cone lies a quarter of its height above the base.",),
        limitations=("Build up other parts from several bodies and add their inertias about the same axis.",),
        sources=(BODIES,),
        related=("mechanical/M-4020", "mechanical/M-7302", "mechanical/M-7309"),
        formula=_formula,
    )
)

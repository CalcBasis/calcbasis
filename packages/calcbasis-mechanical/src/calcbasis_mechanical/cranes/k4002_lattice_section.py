"""mechanical/K-4002 — section properties and slenderness of a lattice boom."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import positive

CALC_ID = "mechanical/K-4002"


def _lacing(modulus, area, angle, post):
    """Shear stiffness (kN) of one laced plane, for the angle between diagonal and chord."""
    turn = math.radians(angle)
    soft = 1.0 / (modulus * area * math.sin(turn) ** 2 * math.cos(turn))
    if post is not None:
        soft += math.tan(turn) / (modulus * post)
    return 1.0 / soft


def _formula(v, ctx):
    width, height, shape = v["width"], v["height"], v["shape"]
    chord, own = v["chord_area"], v["chord_inertia"]
    modulus = v["elastic_modulus"] * 100.0  # kN/cm²
    upright = _lacing(modulus, v["side_lacing"], v["side_angle"], v["side_post"])
    level = _lacing(modulus, v["flat_lacing"], v["flat_angle"], v["flat_post"])
    if shape == "four":
        area = 4.0 * chord
        center = height / 2.0
        vertical = 4.0 * own + 4.0 * chord * (height / 20.0) ** 2
        side = 4.0 * own + 4.0 * chord * (width / 20.0) ** 2
        shear_v, shear_h = 2.0 * upright, 2.0 * level
    else:
        single = v["single_area"]
        if single is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: single_area is missing.",
                hint="A boom with three chords needs the area of the single chord.",
            )
        alone = v["single_inertia"] if v["single_inertia"] is not None else own
        area = 2.0 * chord + single
        center = 2.0 * chord * height / area  # from the single chord
        vertical = 2.0 * own + alone + (2.0 * chord * (height - center) ** 2 + single * center**2) / 100.0
        side = 2.0 * own + alone + 2.0 * chord * (width / 20.0) ** 2
        lean = math.atan2(width / 2.0, height)  # side planes from the upright
        shear_v = 2.0 * upright * math.cos(lean) ** 2
        shear_h = 2.0 * upright * math.sin(lean) ** 2 + level
    far = max(center, height - center)
    result = {
        "area": area,
        "center_depth": center,
        "inertia_vertical": vertical,
        "inertia_side": side,
        "radius_vertical": math.sqrt(vertical / area) * 10.0,
        "radius_side": math.sqrt(side / area) * 10.0,
        "modulus_vertical": vertical / (far / 10.0),
        "modulus_side": side / (width / 20.0),
        "shear_vertical": shear_v,
        "shear_side": shear_h,
    }
    for length, inertia, shear, tail in (
        ("length_vertical", vertical, shear_v, "vertical"),
        ("length_side", side, shear_h, "side"),
    ):
        if v[length] is None:
            continue
        slender = v[length] * 100.0 / math.sqrt(inertia / area)
        soft = math.pi**2 * modulus * area / shear
        result[f"slenderness_{tail}"] = slender
        result[f"effective_{tail}"] = math.sqrt(slender**2 + soft)
        result[f"critical_{tail}"] = math.pi**2 * modulus * area / (slender**2 + soft)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Lattice boom: section and effective slenderness",
        version="1.0.0",
        summary="Section properties of a lattice boom or mast with four or three chords, shear stiffness of its lacing, and the slenderness and critical force with this softness.",
        keywords=(
            "lattice boom section properties",
            "effective slenderness laced column",
            "shear stiffness lacing",
            "three chord lattice boom",
            "桁架臂 截面性质",
            "格构柱 换算长细比 四肢 三肢",
            "桁架臂 腹杆 剪切刚度",
        ),
        inputs=(
            Param(
                "shape",
                "Number of chords: four in a rectangle, or three in a triangle.",
                kind="choice",
                choices=("four", "three"),
            ),
            positive("width", "Width between the chord axes. For three chords, the distance of the pair.", "mm", "b"),
            positive("height", "Height between the chord axes.", "mm", "h"),
            positive("chord_area", "Area of one chord. For three chords, one of the pair.", "cm**2", "A_c"),
            Param(
                "chord_inertia",
                "Its own second moment of area.",
                unit="cm**4",
                symbol="I_c",
                default=0.0,
                default_reason="left out, it is small",
                hard_min=0.0,
            ),
            positive("single_area", "Area of the single chord of three.", "cm**2", "A_1", required=False),
            Param(
                "single_inertia",
                "Its own second moment of area.",
                unit="cm**4",
                symbol="I_1",
                required=False,
                hard_min=0.0,
            ),
            positive("side_lacing", "Area of a diagonal in the side planes.", "cm**2", "A_d"),
            Param(
                "side_angle",
                "Angle between this diagonal and the chord.",
                unit="deg",
                symbol="α",
                hard_min=20.0,
                hard_max=80.0,
            ),
            positive(
                "side_post",
                "Area of a post in the side planes, when there are posts between the diagonals.",
                "cm**2",
                "A_p",
                required=False,
            ),
            positive(
                "flat_lacing",
                "Area of a diagonal in the top and bottom planes, or in the plane of the pair.",
                "cm**2",
                "A_df",
            ),
            Param(
                "flat_angle",
                "Angle between this diagonal and the chord.",
                unit="deg",
                symbol="α_f",
                hard_min=20.0,
                hard_max=80.0,
            ),
            positive("flat_post", "Area of a post in these planes.", "cm**2", "A_pf", required=False),
            positive("elastic_modulus", "Elastic modulus of the steel.", "GPa", "E"),
            positive("length_vertical", "Buckling length for bending up and down.", "m", "l_y", required=False),
            positive("length_side", "Buckling length for sideways bending.", "m", "l_z", required=False),
        ),
        outputs=(
            Output("area", "Area of all chords.", "cm**2", "A"),
            Output("center_depth", "Center from the top chords, or from the single chord.", "mm", "z_c"),
            Output("inertia_vertical", "Second moment of area for bending up and down.", "cm**4", "I_y"),
            Output("inertia_side", "Second moment of area for sideways bending.", "cm**4", "I_z"),
            Output("radius_vertical", "Radius of gyration, up and down.", "mm", "i_y"),
            Output("radius_side", "Radius of gyration, sideways.", "mm", "i_z"),
            Output("modulus_vertical", "Section modulus at the axis of the farthest chord.", "cm**3", "W_y"),
            Output("modulus_side", "Section modulus at the axis of the outer chords, sideways.", "cm**3", "W_z"),
            Output("shear_vertical", "Shear stiffness, up and down.", "kN", "S_y"),
            Output("shear_side", "Shear stiffness, sideways.", "kN", "S_z"),
            Output("slenderness_vertical", "Slenderness of the chords alone, up and down.", "1", "λ_y"),
            Output("effective_vertical", "Slenderness with soft lacing, up and down.", "1", "λ_ye"),
            Output("critical_vertical", "Critical force for elastic buckling, up and down.", "kN", "N_y"),
            Output("slenderness_side", "Slenderness of the chords alone, sideways.", "1", "λ_z"),
            Output("effective_side", "Slenderness with soft lacing, sideways.", "1", "λ_ze"),
            Output("critical_side", "Critical force for elastic buckling, sideways.", "kN", "N_z"),
        ),
        formulas=(
            "four: A = 4·A_c, I_y = 4·I_c + A_c·h², I_z = 4·I_c + A_c·b²",
            "three: A = 2·A_c + A_1, z_c = 2·A_c·h/A, I_y = 2·I_c + I_1 + 2·A_c·(h − z_c)² + A_1·z_c², I_z = 2·I_c + I_1 + A_c·b²/2",
            "1/S = 1/(E·A_d·sin²α·cos α) + tan α/(E·A_p), for one plane, second part only with posts",
            "four: S_y = 2·S, S_z = 2·S_f",
            "three: S_y = 2·S·cos²β, S_z = 2·S·sin²β + S_f, tan β = b/(2·h)",
            "λ = l/i, λ_e = √(λ² + π²·E·A/S), N = π²·E·A/λ_e²",
        ),
        assumptions=(
            "Single diagonals with pinned ends, and chords that run through.",
            "All panels are alike over the buckling length.",
        ),
        limitations=(
            "The critical force is for a perfect elastic boom. Use the effective slenderness with the curves of your code.",
            "Crane codes give their own rules for this slenderness, which can differ a little.",
            "The chord between two joints needs its own buckling check.",
        ),
        sources=(
            Source(
                title="Shear deformation of a laced column",
                license_status="own_derivation",
                note="Stretch of diagonals and posts under a shear force, put into the buckling formula of a column that is soft in shear, derived for this page.",
            ),
        ),
        related=(
            "mechanical/K-2406",
            "mechanical/K-4001",
            "mechanical/K-4003",
            "mechanical/K-4004",
            "mechanical/K-5003",
        ),
        formula=_formula,
    )
)

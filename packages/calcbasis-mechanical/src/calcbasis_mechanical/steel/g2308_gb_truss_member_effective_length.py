"""mechanical/G-2308 — GB 50017 effective length of truss chords and web members."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-2308"

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="7.4.1, Tables 7.4.1-1 and 7.4.1-2 with their notes",
    note="Effective length of truss chords and single-system web members: with gusset plates, chord l in the "
    "truss plane and l_1 out of it, support diagonals and verticals l in every plane, other web members "
    "0.8·l in plane, l out of plane and 0.9·l in an inclined plane; for directly welded tubular trusses, "
    "chord 0.9·l in plane and l_1 out of plane (planar) or 0.9·l (spatial), support web members l, other "
    "web members 0.8·l in plane and l out of plane (planar) or 0.8·l (spatial). Web members without gusset "
    "plates, other than in tubular trusses, take l in every plane. Method cited; text not reproduced. "
    "Checked against a public online copy of the text of GB 50017-2017 on 2026-12-19.",
)

TRUSSES = ("gusset_plate", "planar_tubular", "spatial_tubular")
MEMBERS = ("chord", "support_web", "other_web", "web_without_gusset")
PLANES = ("in_plane", "out_of_plane", "inclined")

# (truss, member, plane) -> factor on l; "l1" means the distance between lateral supports
FACTORS = {
    ("gusset_plate", "chord", "in_plane"): 1.0,
    ("gusset_plate", "chord", "out_of_plane"): "l1",
    ("gusset_plate", "support_web", "in_plane"): 1.0,
    ("gusset_plate", "support_web", "out_of_plane"): 1.0,
    ("gusset_plate", "support_web", "inclined"): 1.0,
    ("gusset_plate", "other_web", "in_plane"): 0.8,
    ("gusset_plate", "other_web", "out_of_plane"): 1.0,
    ("gusset_plate", "other_web", "inclined"): 0.9,
    ("gusset_plate", "web_without_gusset", "in_plane"): 1.0,
    ("gusset_plate", "web_without_gusset", "out_of_plane"): 1.0,
    ("gusset_plate", "web_without_gusset", "inclined"): 1.0,
    ("planar_tubular", "chord", "in_plane"): 0.9,
    ("planar_tubular", "chord", "out_of_plane"): "l1",
    ("planar_tubular", "support_web", "in_plane"): 1.0,
    ("planar_tubular", "support_web", "out_of_plane"): 1.0,
    ("planar_tubular", "other_web", "in_plane"): 0.8,
    ("planar_tubular", "other_web", "out_of_plane"): 1.0,
    ("spatial_tubular", "chord", "in_plane"): 0.9,
    ("spatial_tubular", "chord", "out_of_plane"): 0.9,
    ("spatial_tubular", "support_web", "in_plane"): 1.0,
    ("spatial_tubular", "support_web", "out_of_plane"): 1.0,
    ("spatial_tubular", "other_web", "in_plane"): 0.8,
    ("spatial_tubular", "other_web", "out_of_plane"): 0.8,
}


def length_factor(truss: str, member: str, plane: str):
    """Factor on the geometric length, or "l1" where the lateral support spacing governs."""
    key = (truss, member, plane)
    if key not in FACTORS:
        raise CalcError(
            "out_of_scope",
            f"The tables of clause 7.4.1 have no entry for {member.replace('_', ' ')}, "
            f"{plane.replace('_', ' ')}, in a {truss.replace('_', ' ')} truss.",
            hint="The inclined plane applies to web members of trusses with gusset plates; tubular web "
            "members always have gusset-free joints, so use support_web or other_web for them.",
        )
    return FACTORS[key]


def _formula(v, ctx):
    truss, member, plane = v["truss_type"], v["member"], v["plane"]
    length = v["geometric_length"]
    factor = length_factor(truss, member, plane)
    if factor == "l1":
        if v["lateral_support_spacing"] is None:
            raise CalcError(
                "invalid_value",
                "Out of the truss plane a chord buckles between its lateral supports.",
                hint="Enter lateral_support_spacing.",
            )
        effective = v["lateral_support_spacing"]
    else:
        effective = factor * length
    if truss == "spatial_tubular" and member == "chord" and plane == "out_of_plane":
        ctx.warn(
            "spatial_chord",
            "For a spatial truss also check the truss as a built-up strut with 0.9 times the unbraced length.",
        )
    out = {"effective_length": effective, "length_factor": effective / length}
    if v["radius_of_gyration"] is not None:
        out["slenderness"] = effective / v["radius_of_gyration"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Effective length of truss chords and web members (GB 50017)",
        version="1.0.0",
        summary=(
            "Effective length of a truss chord or single-system web member for the slenderness check, from "
            "GB 50017 Tables 7.4.1-1 (trusses with gusset plates) and 7.4.1-2 (directly welded tubular "
            "trusses), in the truss plane, out of it or in an inclined plane, with the slenderness when a "
            "radius of gyration is given."
        ),
        keywords=(
            "GB 50017 truss effective length",
            "truss web member buckling length",
            "chord out-of-plane effective length",
            "tubular truss effective length factor",
            "桁架计算长度",
            "弦杆计算长度",
            "腹杆计算长度",
            "钢管桁架计算长度",
            "斜平面",
        ),
        inputs=(
            Param("truss_type", "gusset_plate, planar_tubular or spatial_tubular.", kind="choice", choices=TRUSSES),
            Param(
                "member",
                "chord; support_web (support diagonal or vertical); other_web; web_without_gusset (a web "
                "member joined without gusset plates in a truss that is not tubular).",
                kind="choice",
                choices=MEMBERS,
            ),
            Param(
                "plane",
                "Buckling direction: in_plane, out_of_plane, or inclined (for single angles and cruciform "
                "double angles whose principal axes are both out of the truss plane).",
                kind="choice",
                choices=PLANES,
            ),
            Param(
                "geometric_length",
                "Geometric length of the member between joint centres (the panel length for a chord).",
                unit="mm",
                symbol="l",
                **_POS,
            ),
            Param(
                "lateral_support_spacing",
                "Distance between lateral supports of the chord (unbraced length out of plane).",
                unit="mm",
                symbol="l_1",
                required=False,
                **_POS,
            ),
            Param(
                "radius_of_gyration",
                "Radius of gyration for the buckling direction, to get the slenderness.",
                unit="mm",
                symbol="i",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("effective_length", "Effective length.", "mm", "l_0"),
            Output("slenderness", "l_0/i, when i is given.", "1", "λ"),
            Output("length_factor", "l_0/l.", "1", "l_0/l", intermediate=True),
        ),
        formulas=(
            "gusset plates: chord l_0 = l in plane, l_1 out of plane; support web members l_0 = l",
            "gusset plates, other web members: l_0 = 0.8·l in plane, l out of plane, 0.9·l inclined",
            "tubular: chord 0.9·l in plane, l_1 out of plane (planar) or 0.9·l (spatial)",
            "tubular: support web members l; other web members 0.8·l in plane, l out of plane (planar) or 0.8·l (spatial)",
            "λ = l_0/i",
        ),
        assumptions=(
            "A spatial tubular truss has one factor per member in the table; it is used for both directions.",
        ),
        limitations=(
            "Main compression diagonals of subdivided web systems and verticals of K systems take l in the "
            "truss plane: use support_web for them.",
            "Tubular web members with flattened or necked ends take l: use support_web for them.",
            "Crossed diagonals and chords with a force that changes between lateral supports are in G-2309.",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-2309", "mechanical/G-2307", "mechanical/G-2302"),
        formula=_formula,
    )
)

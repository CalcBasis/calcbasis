"""mechanical/G-9004 — buckling lengths of truss members, EN 1993-1-1 Annex BB.1."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-9004"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN_BB1 = Source(
    title="EN 1993-1-1:2005, Eurocode 3, Design of steel structures, Part 1-1, Annex BB.1 (informative)",
    publisher="CEN",
    license_status="method_cited",
    section="BB.1.1 (1)B to (4)B, BB.1.2 (1)B, (2)B and formula (BB.1), BB.1.3 (1)B to (3)B",
    note="Chords generally and web members out of plane: L_cr = system length L unless analysis justifies less. "
    "I or H chords: 0.9L in plane, 1.0L out of plane. Web members with end restraint from the chords and fixed "
    "end connections (at least 2 bolts if bolted): 0.9L in plane in normal triangulated structures, except "
    "angles. Angle web members with such restraint: λ_eff,v = 0.35 + 0.7λ̄_v, λ_eff,y = 0.50 + 0.7λ̄_y, "
    "λ_eff,z = 0.50 + 0.7λ̄_z (BB.1); with one bolt the eccentricity is taken into account by 6.2.9 and L_cr = L. "
    "Hollow section chords: 0.9L in and out of plane (out-of-plane system length between lateral supports). "
    "Hollow section braces with bolted connections: 1.0L; without cropping or flattening, welded all round to "
    "hollow chords: 0.75L in and out of plane. The National Annex may give more information. Method cited; text "
    "not reproduced. Checked against a public copy of EN 1993-1-1:2005 (PDF page 82) on 2026-12-20.",
)

# member: (in-plane factor, out-of-plane factor, needs restraint and two bolts)
MEMBERS: dict[str, tuple[float, float, bool]] = {
    "chord": (1.0, 1.0, False),
    "chord_i_or_h": (0.9, 1.0, False),
    "chord_hollow": (0.9, 0.9, False),
    "web": (1.0, 1.0, False),
    "web_restrained": (0.9, 1.0, True),
    "web_angle": (1.0, 1.0, True),
    "web_hollow_bolted": (1.0, 1.0, False),
    "web_hollow_welded": (0.75, 0.75, False),
}


def effective_slenderness(axis: str, slenderness: float) -> float:
    """(BB.1) for angle web members."""
    return (0.35 if axis == "v" else 0.50) + 0.7 * slenderness


def _formula(v, ctx):
    member = v["member"]
    k_in, k_out, restrained = MEMBERS[member]
    one_bolt = v["end_bolts"] == "one"
    if one_bolt and restrained:
        k_in, k_out = 1.0, 1.0
        ctx.warn(
            "single_bolt",
            "With one bolt at the ends the reduced length does not apply: L_cr = L and, for angles, the "
            "eccentricity is taken into account by 6.2.9.",
        )
    elif one_bolt:
        raise CalcError(
            "invalid_value",
            "end_bolts matters only for restrained web members and angle web members.",
            hint="Leave end_bolts at two_or_more_or_welded for this member.",
        )
    out = {
        "in_plane_factor": k_in,
        "out_of_plane_factor": k_out,
        "in_plane_length": k_in * v["in_plane_length"],
        "out_of_plane_length": k_out * v["out_of_plane_length"],
    }
    given = {a: v[f"slenderness_{a}"] for a in ("v", "y", "z") if v[f"slenderness_{a}"] is not None}
    if given:
        if member != "web_angle":
            raise CalcError(
                "invalid_value",
                "The effective slenderness (BB.1) applies to angle web members only.",
                hint="Set member to web_angle or leave the slenderness inputs out.",
            )
        if not one_bolt:
            for axis, lam in given.items():
                out[f"effective_slenderness_{axis}"] = effective_slenderness(axis, lam)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Buckling lengths of truss members (EN 1993-1-1 Annex BB.1)",
        version="1.0.0",
        summary=(
            "Buckling lengths of chords and web members of triangulated and lattice structures in and out of "
            "plane, including I/H and hollow section chords, bolted and welded hollow braces, and the effective "
            "slenderness of angle web members, per EN 1993-1-1 Annex BB.1."
        ),
        keywords=(
            "EN 1993-1-1 Annex BB.1 truss member buckling length",
            "lattice girder chord 0.9L web member 0.9L",
            "angle web member effective slenderness 0.35 + 0.7λ",
            "hollow section brace 0.75L welded",
            "欧标 桁架杆件 计算长度",
            "桁架弦杆 腹杆 计算长度系数 欧标",
            "角钢腹杆 有效长细比",
            "钢管桁架 腹杆 0.75L",
        ),
        inputs=(
            Param("member", "Truss member and section type.", kind="choice", choices=tuple(MEMBERS)),
            Param(
                "in_plane_length",
                "System length in the plane of the truss (between joints).",
                unit="mm",
                symbol="L_y",
                **_POS,
            ),
            Param(
                "out_of_plane_length",
                "System length out of plane (between lateral supports).",
                unit="mm",
                symbol="L_z",
                **_POS,
            ),
            Param(
                "end_bolts",
                "End connection of restrained or angle web members.",
                kind="choice",
                choices=("two_or_more_or_welded", "one"),
                default="two_or_more_or_welded",
                default_reason="BB.1.1(3) and BB.1.2(1) assume at least two bolts; flag a single bolt.",
            ),
            Param(
                "slenderness_v",
                "Angle: non-dimensional slenderness λ̄_v about the minor axis v-v (6.3.1.2).",
                unit="1",
                symbol="λ̄_v",
                required=False,
                hard_min=0.0,
            ),
            Param("slenderness_y", "Angle: λ̄_y about y-y.", unit="1", symbol="λ̄_y", required=False, hard_min=0.0),
            Param("slenderness_z", "Angle: λ̄_z about z-z.", unit="1", symbol="λ̄_z", required=False, hard_min=0.0),
        ),
        outputs=(
            Output("in_plane_factor", "Buckling length factor in plane.", "1"),
            Output("out_of_plane_factor", "Buckling length factor out of plane.", "1"),
            Output("in_plane_length", "Buckling length in plane.", "mm", "L_cr,y"),
            Output("out_of_plane_length", "Buckling length out of plane.", "mm", "L_cr,z"),
            Output("effective_slenderness_v", "λ_eff,v of an angle web member.", "1", "λ_eff,v"),
            Output("effective_slenderness_y", "λ_eff,y of an angle web member.", "1", "λ_eff,y"),
            Output("effective_slenderness_z", "λ_eff,z of an angle web member.", "1", "λ_eff,z"),
        ),
        formulas=(
            "chords, webs out of plane: L_cr = L",
            "I/H chords: 0.9L in plane, 1.0L out of plane",
            "restrained webs (≥ 2 bolts): 0.9L in plane; hollow chords: 0.9L",
            "hollow braces: 1.0L bolted, 0.75L welded",
            "angles (BB.1): λ_eff,v = 0.35 + 0.7λ̄_v; λ_eff,y|z = 0.50 + 0.7λ̄_y|z",
        ),
        assumptions=(
            "The chords give the web members appropriate end restraint where a reduced length is used.",
            "λ̄ of angles is computed with the system length.",
        ),
        limitations=(
            "Smaller lengths justified by analysis or tests, and National Annex values, are not covered.",
            "GB 50017 truss lengths (Table 7.4.1) are in mechanical/G-2308.",
        ),
        sources=(EN_BB1,),
        related=("mechanical/G-2308", "mechanical/G-9005"),
        formula=_formula,
    )
)

"""mechanical/G-7758 — truss-to-column joint of an ordinary moment frame, AISC 341-22 section E1.7."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7758"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    level = 1.5 if v["design_method"] == "ASD" else 1.0
    depth, fyc, ryc = v["truss_depth"], v["column_yield_strength"], v["column_ry"]
    chord = v["chord_ry"] * v["chord_yield_strength"] * v["chord_area"] / 10.0 / level
    bending = 1.1 * ryc * fyc * v["column_plastic_modulus"] / 1e3 / level / depth
    shear = 0.6 * ryc * fyc * v["column_depth"] * v["column_web_thickness"] / 1e3 / level
    force = min(chord, bending, shear)
    out = {
        "chord_force": force,
        "end_moment": force * depth,
        "seismic_shear": 2.0 * force * depth / v["span"],
        "from_chord": chord,
        "from_column_bending": bending,
        "from_column_shear": shear,
    }
    out["joint_shear"] = out["seismic_shear"] + v["gravity_shear"]
    if force == chord:
        ctx.warn(
            "chord_yields_first",
            "The truss chord yields before the column. The members between the joints must still carry the chord force.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Truss in an ordinary moment frame: forces of the truss-to-column joint (AISC 341-22)",
        version="1.0.0",
        summary="Chord force, end moment and shear for the joints of a roof truss to the columns of a one-storey ordinary moment frame, from chord yielding, column bending and column shear.",
        keywords=(
            "AISC 341",
            "seismic provisions",
            "抗震 美标 AISC 341",
            "truss moment frame ordinary",
            "truss to column connection seismic",
            "roof truss moment connection",
            "chord force capacity limited",
            "OMF truss",
            "屋架 刚接 抗震",
            "桁架 柱 节点 弦杆力",
            "单层 桁架框架 美标",
            "AISC 341 E1.7",
        ),
        inputs=(
            Param("chord_area", "Gross area of the truss chord.", unit="cm^2", symbol="A_g", **_POS),
            Param(
                "chord_yield_strength", "Specified minimum yield stress of the chord.", unit="MPa", symbol="F_y", **_POS
            ),
            Param(
                "chord_ry",
                "R_y of the chord steel, from Table A3.2 of AISC 341.",
                unit="1",
                symbol="R_y",
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param(
                "truss_depth",
                "Distance between the centre lines of the chords at the column.",
                unit="m",
                symbol="h",
                **_POS,
            ),
            Param("span", "Span of the truss between the columns.", unit="m", symbol="L", **_POS),
            Param(
                "column_plastic_modulus",
                "Plastic modulus of the column in the plane of the frame.",
                unit="cm^3",
                symbol="Z_c",
                **_POS,
            ),
            Param("column_depth", "Depth of the column.", unit="mm", symbol="d_c", **_POS),
            Param("column_web_thickness", "Thickness of the column web.", unit="mm", symbol="t_w", **_POS),
            Param(
                "column_yield_strength",
                "Specified minimum yield stress of the column.",
                unit="MPa",
                symbol="F_yc",
                **_POS,
            ),
            Param("column_ry", "R_y of the column steel.", unit="1", symbol="R_yc", hard_min=1.0, hard_max=2.0),
            Param(
                "gravity_shear",
                "End shear of the truss from the gravity loads, at the same force level.",
                unit="kN",
                symbol="V_g",
                default=0.0,
                default_reason="No gravity load.",
                hard_min=0.0,
            ),
            Param(
                "design_method",
                "LRFD or ASD. It sets the force level factor α_s, 1.0 or 1.5.",
                kind="choice",
                choices=("LRFD", "ASD"),
                default="LRFD",
                default_reason="Strength design.",
            ),
        ),
        outputs=(
            Output("chord_force", "Force of the top and bottom chord at the joint.", "kN", "F_c"),
            Output("end_moment", "End moment of the truss that belongs to it.", "kN*m", "M_e"),
            Output("joint_shear", "Vertical shear of the joint.", "kN", "V_r"),
            Output("seismic_shear", "Shear from the end moments alone.", "kN", "V_e", intermediate=True),
            Output("from_chord", "Chord force when the chord yields.", "kN", "F_1", intermediate=True),
            Output(
                "from_column_bending", "Chord force when the column yields in bending.", "kN", "F_2", intermediate=True
            ),
            Output(
                "from_column_shear",
                "Chord force when the column yields in shear between the chords.",
                "kN",
                "F_3",
                intermediate=True,
            ),
        ),
        formulas=(
            "F_1 = R_y·F_y·A_g/α_s",
            "F_2 = 1.1·R_yc·F_yc·Z_c/(α_s·h)",
            "F_3 = 0.6·R_yc·F_yc·d_c·t_w/α_s",
            "F_c = min(F_1, F_2, F_3), M_e = F_c·h",
            "V_e = 2·M_e/L, V_r = V_e + V_g",
        ),
        assumptions=(
            "The frame has one storey, and the column ends at the top chord.",
            "The column web is stocky, so that it yields in shear without buckling. Its shear strength is that of the expected yield stress.",
            "Both ends of the truss have the same joint and column.",
        ),
        limitations=(
            "The bottom chord joint can get more force, because the shear of the column below the truss adds to it.",
            "The truss members and their joints must carry the forces that belong to this end moment.",
            "The columns must be braced out of plane at both chords. That is not checked.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="ANSI/AISC 341-22, Seismic Provisions for Structural Steel Buildings, September 26, 2022",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Sections E1.7a to E1.7d",
                note="Three limits of the chord force. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
            Source(
                title="Statics and plane geometry of this calculation",
                publisher="CalcBasis",
                license_status="own_derivation",
                section="Derived for this calculation",
                note="End shear from two equal end moments; chord force from the end moment and the truss depth.",
            ),
        ),
        related=(
            "mechanical/G-7757",
            "mechanical/G-7759",
            "mechanical/G-9002",
        ),
        formula=_formula,
    )
)

"""mechanical/G-7759 — special segment of a special truss moment frame, AISC 341-22 section E4."""

from __future__ import annotations

from math import atan, sin

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7759"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    span, length, height = v["span"], v["segment_length"], v["panel_height"]
    braced = v["segment"] == "x_braced"
    pull, push = v["diagonal_tension"], v["diagonal_compression"]
    if length >= span:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the special segment is not shorter than the truss. No result is returned.",
            hint="Check the two lengths in m.",
        )
    if braced and None in (pull, push, v["diagonal_ry"]):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: X-braced panels need the two strengths and the R_y of the diagonals. No result is returned.",
            hint="Enter diagonal_tension, diagonal_compression and diagonal_ry.",
        )
    if not braced and (pull is not None or push is not None):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: Vierendeel panels have no diagonals. No result is returned.",
            hint="Choose segment x_braced, or leave out the diagonal strengths.",
        )
    panel = length / v["panels"]
    moment = v["chord_moment_strength"]
    hinges = 3.60 * v["chord_ry"] * moment / length
    stiffening = 0.036 * 2e5 * v["chord_inertia"] * 1e4 * span / length**3 / 1e9
    chords, diagonals, web = 4.0 * 0.9 * moment / length, 0.0, 0.0
    if braced:
        rise = sin(atan(height / panel))
        web = v["diagonal_ry"] * (pull + 0.3 * push) * rise
        diagonals = 0.9 * (pull + 0.3 * push) * rise
    expected = hinges + stiffening + web
    out = {
        "expected_shear": expected,
        "end_moment": expected * span / 2.0,
        "design_shear": chords + diagonals,
        "chord_shear": chords,
        "hinge_part": hinges,
        "hardening_part": stiffening,
        "diagonal_part": web,
        "panel_ratio": panel / height,
    }
    if v["required_shear"] is not None:
        out["shear_use"] = v["required_shear"] / out["design_shear"]
        out["chord_share"] = chords / v["required_shear"]
        if out["shear_use"] > 1.0 + 1e-9:
            ctx.warn("strength_exceeded", "The special segment is too weak for the required shear.")
        if out["chord_share"] < 0.25 - 1e-9:
            ctx.warn("chords_too_weak", "The chords must carry at least 25 % of the required shear.")
    if span > 20.0 or v["truss_depth"] > 1.8:
        ctx.warn("truss_too_large", "The standard limits the span to 20 m and the overall depth to 1.8 m.")
    if not 0.1 <= length / span <= 0.5:
        ctx.warn("segment_length", "The special segment must be 0.1 to 0.5 times the span long.")
    if not 0.67 <= panel / height <= 1.5:
        ctx.warn("panel_shape", "Length over depth of a panel must be between 0.67 and 1.5.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Special truss moment frame: expected shear of the special segment (AISC 341-22)",
        version="1.0.0",
        summary="Expected and design shear strength of the special segment of a truss girder in a special truss moment frame, with open or X-braced panels, and the moment that the columns must carry.",
        keywords=(
            "AISC 341",
            "seismic provisions",
            "抗震 美标 AISC 341",
            "special truss moment frame",
            "STMF special segment",
            "expected vertical shear strength Ve",
            "Vierendeel special segment",
            "truss girder seismic",
            "特殊桁架抗弯框架",
            "桁架 耗能段 抗震",
            "桁架框架 特殊节段 剪力",
            "AISC 341 E4",
        ),
        inputs=(
            Param(
                "segment",
                "vierendeel: open panels without diagonals. x_braced: every panel has crossed flat bars.",
                kind="choice",
                choices=("vierendeel", "x_braced"),
            ),
            Param("span", "Span of the truss between the columns.", unit="m", symbol="L", **_POS),
            Param("segment_length", "Length of the special segment.", unit="m", symbol="L_s", **_POS),
            Param("truss_depth", "Overall depth of the truss.", unit="m", symbol="D", **_POS),
            Param("panel_height", "Distance between the centre lines of the chords.", unit="m", symbol="h", **_POS),
            Param(
                "panels",
                "Number of panels in the special segment.",
                unit="1",
                symbol="n",
                whole=True,
                default=1.0,
                default_reason="One panel.",
                hard_min=1.0,
                hard_max=20.0,
            ),
            Param("chord_inertia", "Second moment of area of one chord.", unit="cm^4", symbol="I", **_POS),
            Param(
                "chord_moment_strength",
                "Nominal moment strength of one chord, with its axial force counted if it matters.",
                unit="kN*m",
                symbol="M_nc",
                **_POS,
            ),
            Param(
                "chord_ry",
                "R_y of the chord steel, from Table A3.2 of AISC 341.",
                unit="1",
                symbol="R_yc",
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param(
                "diagonal_tension",
                "Nominal tensile strength of one diagonal.",
                unit="kN",
                symbol="P_nt",
                required=False,
                **_POS,
            ),
            Param(
                "diagonal_compression",
                "Nominal compressive strength of one diagonal, with half its length as buckling length.",
                unit="kN",
                symbol="P_nc",
                required=False,
                **_POS,
            ),
            Param(
                "diagonal_ry",
                "R_y of the steel of the diagonals.",
                unit="1",
                symbol="R_yd",
                required=False,
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param(
                "required_shear",
                "Required shear of the special segment from the load combinations.",
                unit="kN",
                symbol="V_u",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output(
                "expected_shear",
                "Expected shear strength at mid-length. The rest of the frame must carry it.",
                "kN",
                "V_e",
            ),
            Output("end_moment", "Moment at the column line from this shear.", "kN*m", "M_e"),
            Output("design_shear", "Design shear strength of the special segment.", "kN", "φ·V_n"),
            Output("shear_use", "Required shear over the design strength.", "1", "U_v"),
            Output(
                "chord_share", "Design shear of the chords over the required shear. It must reach 0.25.", "1", "R_c"
            ),
            Output("chord_shear", "Design shear of the two chords.", "kN", "φ·V_c", intermediate=True),
            Output("hinge_part", "Part of the plastic hinges of the chords.", "kN", "V_1", intermediate=True),
            Output("hardening_part", "Part of the hardening of the chords.", "kN", "V_2", intermediate=True),
            Output("diagonal_part", "Part of the diagonals.", "kN", "V_3", intermediate=True),
            Output("panel_ratio", "Length over depth of a panel.", "1", "r", intermediate=True),
        ),
        formulas=(
            "V_1 = 3.60·R_yc·M_nc/L_s",
            "V_2 = 0.036·E·I·L/L_s³",
            "V_3 = R_yd·(P_nt + 0.3·P_nc)·sin α, tan α = h·n/L_s",
            "V_e = V_1 + V_2 + V_3, M_e = V_e·L/2",
            "φV_c = 4·φ·M_nc/L_s, φ = 0.90",
            "φV_n = φV_c + φ·(P_nt + 0.3·P_nc)·sin α",
            "U_v = V_u/φV_n, R_c = φV_c/V_u ≥ 0.25",
            "r = L_s/(n·h), 0.67 ≤ r ≤ 1.5, 0.1 ≤ L_s/L ≤ 0.5",
        ),
        assumptions=(
            "Both chords have the same section and form a plastic hinge at each end of the special segment.",
            "The special segment is at the middle of the span, and the moment is zero there.",
            "Strength design (LRFD) only.",
        ),
        limitations=(
            "Vertical members inside the special segment with their own bending strength raise the expected shear. They are not counted.",
            "The rest of the truss and the columns need an analysis with this shear, the gravity loads and second-order effects.",
            "The special segment must lie between the quarter points of the span. No splice is allowed in it.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="ANSI/AISC 341-22, Seismic Provisions for Structural Steel Buildings, September 26, 2022",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Sections E4.2, E4.4a, E4.5b and E4.5c, equation E4-5",
                note="Expected shear, shape limits and design strength of the special segment. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
            Source(
                title="Statics and plane geometry of this calculation",
                publisher="CalcBasis",
                license_status="own_derivation",
                section="Derived for this calculation",
                note="Shear of two chords with a plastic hinge at both ends; moment at the column from the shear at mid-length.",
            ),
        ),
        related=(
            "mechanical/G-7760",
            "mechanical/G-9002",
            "mechanical/G-7758",
        ),
        formula=_formula,
    )
)

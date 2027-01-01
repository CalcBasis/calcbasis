"""mechanical/G-7753 — cast bolted bracket moment joint, AISC 358-22 section 9.7."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7753"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

YIELD_LINE = {"2": 5.9, "4": 6.5, "6": 7.5}


def _formula(v, ctx):
    moment, lever, count = v["face_moment"] * 1e6, v["lever_arm"], v["column_bolts"]
    fy, fu, bolt = v["column_yield_strength"], v["column_tensile_strength"], v["column_bolt_diameter"]
    if lever <= v["beam_depth"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the lever arm of the bolt groups is not above the beam depth. No result is returned.",
            hint="It is the distance between the centres of the bolt groups above and below the beam.",
        )
    margin = 1.0 - v["ry"] * fy / (v["rt"] * fu)
    if margin <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the expected tensile strength of the column is not above its expected yield stress. No result is returned.",
            hint="Check the strengths and the factors R_y and R_t.",
        )
    pull = moment / (lever * int(count))
    strength = 0.9 * v["bolt_tensile_stress"] * pi * bolt**2 / 4.0
    thick = sqrt(1.11 * moment / (fy * lever * YIELD_LINE[count]))
    force = moment / v["beam_depth"]
    out = {
        "bolt_tension": pull / 1e3,
        "bolt_use": pull / strength,
        "flange_width_required": 2.0 * (bolt + 3.0) / margin,
        "flange_thickness_required": thick,
        "flange_force": force / 1e3,
        "bolt_strength": strength / 1e3,
    }
    uses = [out["bolt_use"]]
    if v["bracket"] == "welded":
        size, metal, width = v["weld_size"], v["electrode_strength"], v["bracket_width"]
        if size is None or metal is None or width is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a welded bracket needs its width, the weld size and the electrode strength. No result is returned.",
                hint="Enter bracket_width, weld_size and electrode_strength.",
            )
        overlap = 0.0 if v["beam_flange_width"] >= width else 125.0
        length = 2.0 * (v["bracket_length"] - 64.0 - overlap)
        if length <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the bracket is too short for a weld. No result is returned.",
                hint="Check bracket_length in mm.",
            )
        out["weld_length"] = length
        out["weld_use"] = force / (0.9 * 0.60 * metal * length * 0.707 * size)
        out["weld_size_required"] = size * out["weld_use"]
        uses.append(out["weld_use"])
    else:
        number, shear, fub, thin = (
            v["beam_bolts"],
            v["bolt_shear_stress"],
            v["beam_tensile_strength"],
            v["beam_flange_thickness"],
        )
        end, inner = v["end_clear_distance"], v["inner_clear_distance"]
        if None in (number, shear, fub, thin, end, inner):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a bolted bracket needs the data of the beam bolts. No result is returned.",
                hint="Enter beam_bolts, bolt_shear_stress, beam_tensile_strength, beam_flange_thickness, end_clear_distance and inner_clear_distance.",
            )
        if number % 2:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the number of beam bolts is odd. No result is returned.",
                hint="The bolts sit in two lines.",
            )
        size = v["beam_bolt_diameter"]
        most = min(shear * pi * size**2 / 4.0, 2.4 * fub * size * thin)
        total = 2.0 * min(most, 1.2 * end * fub * thin) + (number - 2.0) * min(most, 1.2 * inner * fub * thin)
        out["beam_bolt_strength"] = 0.9 * total / 1e3
        out["beam_bolt_use"] = force / (0.9 * total)
        uses.append(out["beam_bolt_use"])
    if v["column_flange_width"] is not None and v["column_flange_width"] < out["flange_width_required"]:
        ctx.warn("column_flange_too_narrow", "The column flange is narrower than this check asks for.")
    if v["column_flange_thickness"] is not None and v["column_flange_thickness"] < thick:
        ctx.warn("column_flange_too_thin", "The column flange is thinner than this check asks for.")
    if max(uses) > 1.0 + 1e-9:
        ctx.warn("strength_exceeded", "A bolt or weld check is above 1.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cast bolted bracket moment joint: column bolts, column flange and bracket weld or bolts (AISC 358-22)",
        version="1.0.0",
        summary="Checks of a beam-to-column joint with cast steel brackets above and below the beam: column bolts in tension, least width and thickness of the column flange, and the weld or the bolts at the beam flange.",
        keywords=(
            "AISC 358",
            "prequalified moment connection",
            "抗震节点 美标 AISC 358",
            "cast bolted bracket connection",
            "CBB moment connection",
            "seismic retrofit bracket",
            "bolted bracket column flange",
            "铸钢托架节点",
            "铸造螺栓托架 梁柱节点",
            "托架节点 抗震 AISC 358",
        ),
        inputs=(
            Param(
                "bracket",
                "welded: W-series, fillet welded to the beam flange. bolted: B-series, bolted to the beam flange.",
                kind="choice",
                choices=("welded", "bolted"),
            ),
            Param(
                "column_bolts",
                "Bolts of one bracket in the column flange, from the table of brackets in the standard.",
                kind="choice",
                choices=("2", "4", "6"),
            ),
            Param(
                "face_moment",
                "Probable largest moment at the column face, from mechanical/G-7729 with the hinge distance of this joint.",
                unit="kN*m",
                symbol="M_f",
                **_POS,
            ),
            Param("beam_depth", "Depth of the beam.", unit="mm", symbol="d", **_POS),
            Param(
                "lever_arm",
                "Distance between the centres of the column bolt groups of the upper and lower bracket.",
                unit="mm",
                symbol="d_eff",
                **_POS,
            ),
            Param(
                "bracket_length",
                "Length of the bracket along the beam. The plastic hinge is at its end.",
                unit="mm",
                symbol="L_bb",
                **_POS,
            ),
            Param(
                "column_bolt_diameter",
                "Diameter of the column bolts.",
                unit="mm",
                symbol="d_b",
                **_POS,
                metric_thread=True,
            ),
            Param(
                "bolt_tensile_stress",
                "Nominal tensile stress of the bolts, from Table J3.2 of AISC 360. For A325 bolts 620 MPa, for A490 bolts 780 MPa.",
                unit="MPa",
                symbol="F_nt",
                **_POS,
            ),
            Param(
                "column_yield_strength",
                "Specified minimum yield stress of the column.",
                unit="MPa",
                symbol="F_yf",
                **_POS,
            ),
            Param(
                "column_tensile_strength",
                "Specified minimum tensile strength of the column.",
                unit="MPa",
                symbol="F_uf",
                **_POS,
            ),
            Param(
                "ry",
                "Expected over specified minimum yield stress, from Table A3.2 of AISC 341.",
                unit="1",
                symbol="R_y",
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param(
                "rt",
                "Expected over specified minimum tensile strength, from Table A3.2 of AISC 341.",
                unit="1",
                symbol="R_t",
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param(
                "column_flange_width",
                "Width of the column flange, for a comparison.",
                unit="mm",
                symbol="b_cf",
                required=False,
                **_POS,
            ),
            Param(
                "column_flange_thickness",
                "Thickness of the column flange, for a comparison.",
                unit="mm",
                symbol="t_cf",
                required=False,
                **_POS,
            ),
            Param("beam_flange_width", "Width of the beam flange.", unit="mm", symbol="b_bf", **_POS),
            Param(
                "bracket_width",
                "Width of the bracket, for the welded type.",
                unit="mm",
                symbol="b_bb",
                required=False,
                **_POS,
            ),
            Param(
                "weld_size",
                "Leg of the fillet weld, for the welded type.",
                unit="mm",
                symbol="w",
                required=False,
                **_POS,
            ),
            Param(
                "electrode_strength",
                "Classification strength of the filler metal, for the welded type.",
                unit="MPa",
                symbol="F_EXX",
                required=False,
                **_POS,
            ),
            Param(
                "beam_bolts",
                "Bolts between one bracket and the beam flange, for the bolted type.",
                unit="1",
                symbol="n_bb",
                required=False,
                whole=True,
                hard_max=40.0,
                **_POS,
            ),
            Param(
                "beam_bolt_diameter",
                "Diameter of the beam bolts.",
                unit="mm",
                symbol="d_bb",
                default=28.0,
                default_reason="The brackets of the standard have 28 mm bolts.",
                **_POS,
                metric_thread=True,
            ),
            Param(
                "bolt_shear_stress",
                "Nominal shear stress of the beam bolts, threads outside the shear plane, from Table J3.2 of AISC 360.",
                unit="MPa",
                symbol="F_nv",
                required=False,
                **_POS,
            ),
            Param(
                "beam_tensile_strength",
                "Specified minimum tensile strength of the beam.",
                unit="MPa",
                symbol="F_ub",
                required=False,
                **_POS,
            ),
            Param(
                "beam_flange_thickness",
                "Thickness of the beam flange.",
                unit="mm",
                symbol="t_f",
                required=False,
                **_POS,
            ),
            Param(
                "end_clear_distance",
                "Clear distance from the edge of the end hole to the end of the beam.",
                unit="mm",
                symbol="l_ce",
                required=False,
                **_POS,
            ),
            Param(
                "inner_clear_distance",
                "Clear distance between two holes along the beam.",
                unit="mm",
                symbol="l_ci",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("bolt_tension", "Tension of one column bolt.", "kN", "r_ut"),
            Output("bolt_use", "Tension over the design strength of the bolt.", "1", "U_b"),
            Output("flange_width_required", "Least width of the column flange.", "mm", "b_cf,req"),
            Output("flange_thickness_required", "Least thickness of the column flange.", "mm", "t_cf,req"),
            Output("flange_force", "Force of the beam flange.", "kN", "F_uf"),
            Output("weld_use", "Flange force over the weld strength.", "1", "U_w"),
            Output("weld_size_required", "Least size of the fillet weld for the force.", "mm", "w_req"),
            Output("beam_bolt_use", "Flange force over the strength of the beam bolts.", "1", "U_bb"),
            Output("beam_bolt_strength", "Design strength of the beam bolts of one bracket.", "kN", "R_bb"),
            Output("bolt_strength", "Design tension of one column bolt.", "kN", "φ·r_n", intermediate=True),
            Output("weld_length", "Length of the fillet weld.", "mm", "l_w", intermediate=True),
        ),
        formulas=(
            "r_ut = M_f/(d_eff·n_cb) ≤ φ_n·F_nt·π·d_b²/4, φ_n = 0.90",
            "b_cf ≥ 2·(d_b + 3)/(1 − R_y·F_yf/(R_t·F_uf))",
            "t_cf ≥ √(1.11·M_f/(φ_d·F_yf·d_eff·Y_m)), φ_d = 1.00, Y_m = 5.9, 6.5, 7.5 (2, 4, 6 bolts)",
            "F_uf = M_f/d",
            "welded: l_w = 2·(L_bb − 64 − l), l = 0 (b_bf ≥ b_bb), 125 mm (narrower beam flange)",
            "U_w = F_uf/(φ_n·0.60·F_EXX·l_w·0.707·w)",
            "bolted: r_n = min(F_nv·π·d_bb²/4, 2.4·F_ub·d_bb·t_f, 1.2·l_c·F_ub·t_f)",
            "R_bb = φ_n·(2·r_n(l_ce) + (n_bb − 2)·r_n(l_ci))",
        ),
        assumptions=(
            "The hinge is at the end of the bracket: S_h = L_bb. Use that distance for the face moment.",
            "The column goes on above the top bolts by at least half the root of flange width times gauge.",
            "There are no continuity plates in the yield line value. With them the flange thickness is on the safe side.",
        ),
        limitations=(
            "The joint must also be inside the tested ranges of the standard for its type, for the beam, the column, the bolts and the span. They are not checked here.",
            "Take the dimensions, the bolts and the least weld size of the bracket from the tables of the standard. The castings need the quality tests of its appendix.",
            "For bolted brackets check the beam flange holes with mechanical/G-7754, and block shear.",
            "Box columns need washer plates, which are not covered.",
            "Lateral bracing, the protected zone, the panel zone, the continuity plate welds and the column-beam moment ratio need their own checks.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="ANSI/AISC 358-22, Prequalified Connections for Special and Intermediate Steel Moment Frames for Seismic Applications, August 18, 2022",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Section 9.7, steps 3 to 14, equations 9.7-1 to 9.7-12M",
                note="Checks of the column bolts, the column flange and the joint of bracket and beam. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
        ),
        related=(
            "mechanical/G-7729",
            "mechanical/G-7754",
            "mechanical/G-7748",
            "mechanical/G-7723",
        ),
        formula=_formula,
    )
)

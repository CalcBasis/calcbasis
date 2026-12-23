"""mechanical/G-7178 — torsional bracing of I-girders by cross-frames or diaphragms, FHWA handbook volume 13."""

from __future__ import annotations

from math import cos, hypot, radians

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7178"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
_FRAMES = ("x_tension_only", "x_tension_compression", "k_brace", "lean_on")
_DIAPHRAGMS = ("diaphragm_same_sway", "diaphragm_opposite_sway")


def _need(v, *names):
    for name in names:
        if v[name] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: {name} is needed for this brace. No result is returned.",
                hint="Cross-frames need brace_depth and the member areas, diaphragms need diaphragm_inertia.",
            )


def _formula(v, ctx):
    kind, e, spacing = v["brace_type"], v["elastic_modulus"], v["girder_spacing"] * 1e3
    skew = cos(radians(v["skew_angle"]))
    s = spacing / skew  # length of the brace, mm
    hb, ho, span = v["brace_depth"], v["flange_distance"], v["span"] * 1e3
    count, ngc = v["girder_count"], v["girders_per_frame"]
    if kind == "lean_on":
        if ngc > count:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: girders_per_frame is above girder_count. No result is returned.",
                hint="Count the girders that lean on one cross-frame, with the two that hold it.",
            )
    else:
        ngc = 2.0
    out = {}
    if kind in _DIAPHRAGMS:
        _need(v, "diaphragm_inertia")
        brace = (6.0 if kind == "diaphragm_same_sway" else 2.0) * e * v["diaphragm_inertia"] * 1e4 / s
    else:
        _need(v, "brace_depth", "diagonal_area")
        if kind != "x_tension_compression":
            _need(v, "horizontal_area")
        if hb > ho:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: brace_depth is above flange_distance. No result is returned.",
                hint="The brace depth is the distance between the chords of the cross-frame.",
            )
        ld = hypot(hb, s / 2.0 if kind == "k_brace" else s)
        d = ld**3 / v["diagonal_area"]
        c = s**3 / v["horizontal_area"] if v["horizontal_area"] else 0.0
        top = e * s**2 * hb**2
        if kind == "x_tension_compression":
            brace = top / d
        elif kind == "k_brace":
            brace = 2.0 * top / (8.0 * d + c)
        else:
            brace = top / (ngc * d + c * (ngc - 1.0) ** 2)
        out["diagonal_length"] = ld
    flex = 1.0 / brace
    if v["web_parts"]:
        web = 0.0
        for row in v["web_parts"]:
            h = row["height"]
            second = (
                1.5 * h * v["web_thickness"] ** 3 + row["stiffener_thickness"] * row["stiffener_width"] ** 3
            ) / 12.0
            web += 1.0 / (3.3 * e / h * (ho / h) ** 2 * second)
        if sum(row["height"] for row in v["web_parts"]) > ho * (1.0 + 1e-9):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the web parts together are higher than flange_distance. No result is returned.",
                hint="Enter only the parts of the web above and below the brace.",
            )
        out["web_stiffness"] = 1.0 / web / 1e6
        flex += web
    else:
        ctx.warn("web_distortion_ignored", "No web parts are given, so bending of the web beside the brace is ignored.")
    girder = (12.0 if kind == "lean_on" else 24.0) * (count - 1.0) ** 2 / count
    girder *= spacing**2 * e * v["girder_inertia_x"] * 1e4 / span**3
    flex += 1.0 / girder
    if v["connection_stiffness"] is not None:
        flex += 2.0 / (v["connection_stiffness"] * 1e6)
    system = 1.0 / flex
    i_eff = (v["compression_flange_inertia"] + v["tension_side_ratio"] * v["tension_flange_inertia"]) * 1e4
    n, cbb, moment = v["brace_count"], v["moment_factor"], abs(v["moment"]) * 1e6
    needed = 2.4 * span * moment**2 / (v["resistance_factor"] * n * e * i_eff * cbb**2) / skew**2
    lb = v["unbraced_length"] * 1e3 if v["unbraced_length"] is not None else span / (n + 1.0)
    m_br = 0.005 * lb * span * moment**2 / (n * e * i_eff * cbb**2 * ho) / skew
    out |= {
        "system_stiffness": system / 1e6,
        "required_stiffness": needed / 1e6,
        "utilisation": needed / system,
        "brace_moment": m_br / 1e6,
        "brace_stiffness": brace / 1e6,
        "girder_stiffness": girder / 1e6,
        "effective_inertia": i_eff / 1e4,
        "unbraced_length_used": lb / 1e3,
    }
    if kind not in _DIAPHRAGMS:
        force = m_br / hb
        ends = {"x_tension_compression": 1.0, "lean_on": ngc}.get(kind, 2.0)
        out |= {
            "chord_force": force * (ngc - 1.0) / 1e3,
            "diagonal_force": ends * force * out["diagonal_length"] / s / 1e3,
        }
    if needed > system:
        ctx.warn("bracing_too_flexible", "The bracing system is less stiff than required.")
    if girder < needed:
        ctx.warn(
            "system_buckling",
            "The girders alone are too flexible in bending for any brace to work. Check system buckling in mechanical/G-7179.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cross-frame and diaphragm bracing of bridge girders: stiffness and forces",
        version="1.0.0",
        summary=(
            "Torsional stiffness of a cross-frame or diaphragm between I-girders, with web distortion and girder bending, "
            "against the stiffness needed for lateral-torsional buckling. Gives the brace moment and member forces."
        ),
        keywords=(
            "cross-frame stiffness bridge girder",
            "torsional bracing diaphragm stiffness",
            "K-brace X-brace cross frame member force",
            "lean-on bracing",
            "in-plane girder stiffness brace system",
            "钢桥 横向联结系 刚度",
            "钢板梁桥 横联 横隔 扭转支撑 刚度 内力",
            "K 形 X 形 横撑 侧扭屈曲 支撑力",
        ),
        inputs=(
            Param(
                "brace_type",
                "Tension-only X or single diagonal, X with both diagonals, K, lean-on frame, or a diaphragm beam. "
                "The girders beside a diaphragm sway the same way (deck or flange held) or opposite ways (through girders).",
                kind="choice",
                choices=_FRAMES + _DIAPHRAGMS,
            ),
            Param("span", "Span of the girders.", unit="m", symbol="L", **_POS),
            Param("girder_spacing", "Spacing of the girders.", unit="m", symbol="S_g", **_POS),
            Param("moment", "Largest factored moment in one girder.", unit="kN*m", symbol="M_f"),
            Param("brace_count", "Braces along the span.", unit="1", symbol="n", whole=True, hard_min=1.0),
            Param("flange_distance", "Distance between the flange centroids.", unit="mm", symbol="h_o", **_POS),
            Param(
                "compression_flange_inertia",
                "Moment of inertia of the compression flange about the web axis.",
                unit="cm^4",
                symbol="I_yc",
                **_POS,
            ),
            Param(
                "tension_flange_inertia",
                "Moment of inertia of the tension flange about the web axis.",
                unit="cm^4",
                symbol="I_yt",
                **_POS,
            ),
            Param(
                "tension_side_ratio",
                "Distance from the centroid to the tension flange over that to the compression flange.",
                unit="1",
                symbol="t/c",
                default=1.0,
                default_reason="Section with equal flanges.",
                **_POS,
            ),
            Param(
                "girder_inertia_x",
                "Moment of inertia of one girder about its strong axis.",
                unit="cm^4",
                symbol="I_x",
                **_POS,
            ),
            Param(
                "girder_count",
                "Girders joined by the bracing.",
                unit="1",
                symbol="n_g",
                default=2.0,
                default_reason="A pair of girders.",
                whole=True,
                hard_min=2.0,
            ),
            Param(
                "brace_depth",
                "Distance between the chords of the cross-frame.",
                unit="mm",
                symbol="h_b",
                required=False,
                **_POS,
            ),
            Param("diagonal_area", "Area of one diagonal.", unit="mm^2", symbol="A_d", required=False, **_POS),
            Param("horizontal_area", "Area of one chord.", unit="mm^2", symbol="A_h", required=False, **_POS),
            Param(
                "diaphragm_inertia",
                "Moment of inertia of the diaphragm beam.",
                unit="cm^4",
                symbol="I_b",
                required=False,
                **_POS,
            ),
            Param(
                "girders_per_frame",
                "Girders that lean on one cross-frame, with the two that hold it. Lean-on frames only.",
                unit="1",
                symbol="n_gc",
                default=2.0,
                default_reason="No girder leans on the frame.",
                whole=True,
                hard_min=2.0,
            ),
            Param("web_thickness", "Thickness of the girder web.", unit="mm", symbol="t_w", **_POS),
            Param(
                "web_parts",
                "Parts of the web above and below the brace that can bend, with their stiffeners. Left out: no web bending.",
                kind="table",
                required=False,
                min_rows=1,
                max_rows=4,
                fields=(
                    Param("height", "Height of the part.", unit="mm", symbol="h_i", **_POS),
                    Param(
                        "stiffener_width",
                        "Total width of the stiffeners on both sides, 0 for none.",
                        unit="mm",
                        symbol="b_s",
                        hard_min=0.0,
                    ),
                    Param(
                        "stiffener_thickness",
                        "Thickness of the stiffener, 0 for none.",
                        unit="mm",
                        symbol="t_s",
                        hard_min=0.0,
                    ),
                ),
            ),
            Param(
                "connection_stiffness",
                "Rotational stiffness of one end connection of the brace. Left out: stiff.",
                unit="kN*m/rad",
                symbol="β_conn",
                required=False,
                **_POS,
            ),
            Param(
                "unbraced_length",
                "Distance between braces. Left out: span/(n + 1).",
                unit="m",
                symbol="L_b",
                required=False,
                **_POS,
            ),
            Param(
                "moment_factor",
                "Moment modification factor of the braced girder.",
                unit="1",
                symbol="C_bb",
                default=1.0,
                default_reason="Always on the safe side.",
                hard_min=1.0,
            ),
            Param(
                "skew_angle",
                "Angle between the brace and the normal to the girders.",
                unit="deg",
                symbol="θ",
                default=0.0,
                default_reason="Braces square to the girders.",
                hard_min=0.0,
                hard_max=60.0,
            ),
            Param(
                "resistance_factor",
                "Resistance factor on the stiffness.",
                unit="1",
                symbol="φ",
                default=0.75,
                default_reason="Value of the handbook.",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                default=200000.0,
                default_reason="Steel, 29,000 ksi rounded.",
                **_POS,
            ),
        ),
        outputs=(
            Output("system_stiffness", "Torsional stiffness of the bracing system.", "kN*m/rad", "β_T"),
            Output("required_stiffness", "Required stiffness.", "kN*m/rad", "β_req"),
            Output("utilisation", "Required over available stiffness.", "1", "U"),
            Output("brace_moment", "Moment in the brace.", "kN*m", "M_br"),
            Output("chord_force", "Largest force in a chord.", "kN", "F_h"),
            Output("diagonal_force", "Force in a diagonal.", "kN", "F_d"),
            Output("brace_stiffness", "Stiffness of the brace alone.", "kN*m/rad", "β_b", intermediate=True),
            Output("web_stiffness", "Stiffness of the web parts.", "kN*m/rad", "β_sec", intermediate=True),
            Output("girder_stiffness", "Stiffness from bending of the girders.", "kN*m/rad", "β_g", intermediate=True),
            Output(
                "effective_inertia", "Effective out-of-plane inertia of a girder.", "cm^4", "I_eff", intermediate=True
            ),
            Output("diagonal_length", "Length of a diagonal.", "mm", "L_d", intermediate=True),
            Output("unbraced_length_used", "Distance between braces used.", "m", "L_b,u", intermediate=True),
        ),
        formulas=(
            "1/β_T = 1/β_b + Σ 1/β_i + 1/β_g + 2/β_conn",
            "β_req = 2.4·L·M_f²/(φ·n·E·I_eff·C_bb²)/cos²θ, I_eff = I_yc + (t/c)·I_yt",
            "M_br = 0.005·L_b·L·M_f²/(n·E·I_eff·C_bb²·h_o)/cosθ, F = M_br/h_b, S = S_g/cosθ",
            "Tension-only X: β_b = E·S²·h_b²/(2·L_d³/A_d + S³/A_h), F_d = 2·F·L_d/S",
            "X, both diagonals: β_b = A_d·E·S²·h_b²/L_d³, F_d = F·L_d/S",
            "K: β_b = 2·E·S²·h_b²/(8·L_d³/A_d + S³/A_h), F_d = 2·F·L_d/S",
            "Lean-on: β_b = E·S²·h_b²/(n_gc·L_d³/A_d + (n_gc − 1)²·S³/A_h)",
            "Lean-on forces: F_d = n_gc·F·L_d/S, F_h = (n_gc − 1)·F",
            "Diaphragm: β_b = 6·E·I_b/S (same sway), 2·E·I_b/S (opposite sway)",
            "Web part: β_i = 3.3·E/h_i·(h_o/h_i)²·(1.5·h_i·t_w³ + t_s·b_s³)/12",
            "β_g = 24·(n_g − 1)²/n_g·S_g²·E·I_x/L³ (12 for lean-on)",
        ),
        assumptions=(
            "The load acts at the top flange, and the girders have an initial twist from a flange offset of span/500.",
            "The diagonals run over the full brace: from girder to girder, or to mid-length for the K-brace.",
            "The web within the depth of the brace does not bend.",
        ),
        limitations=(
            "Stability forces only. Wind, curvature and live load in the braces come on top.",
            "Strength and buckling of the brace members and their connections are separate checks.",
            "With the connection stiffness left out, flexible tees and clip angles are not covered.",
        ),
        sources=(fhwa("bracing", "2.3.1 to 2.3.5, 2.4 and 2.5, equations 13 to 21, figures 8, 9 and 23"),),
        related=("mechanical/G-7179", "mechanical/G-4403"),
        formula=_formula,
    )
)

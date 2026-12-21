"""mechanical/G-6316 — rigid bolted flange of a steel tube to GB 50135-2019 5.9.2: bolt tension, plate thickness, rib welds."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-6316"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

# Table 5.9.2: a/b, bending coefficient m_b and rib reaction ratio α for a plate fixed on two edges (the ribs)
# and simply supported on one (the tube wall), under uniform load.
RATIO = (0.35, 0.40, 0.45, 0.50, 0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85,
         0.90, 0.95, 1.00, 1.10, 1.20, 1.30, 1.40, 1.50, 1.75, 2.00)  # fmt: skip
M_B = (0.0785, 0.0834, 0.0874, 0.0895, 0.0900, 0.0901, 0.0900, 0.0897, 0.0892, 0.0884, 0.0872,
       0.0860, 0.0848, 0.0843, 0.0840, 0.0838, 0.0836, 0.0835, 0.0834, 0.0833, 0.0833)  # fmt: skip
ALPHA = (0.67, 0.71, 0.73, 0.74, 0.76, 0.79, 0.80, 0.80, 0.81, 0.82, 0.83,
         0.83, 0.84, 0.85, 0.86, 0.87, 0.88, 0.89, 0.90, 0.91, 0.92)  # fmt: skip
M_B_BEYOND, ALPHA_BEYOND = 0.0833, 1.00

GB = Source(
    title="GB 50135-2019 Standard for design of high-rising structures, clause 5.9.2 (rigid flanges)",
    license_status="method_cited",
    note="(5.9.2-1) N_max = M·y_n/Σy_i² + N/n_0 ≤ N_t^b for friction-type high-strength bolts, compression not "
    "counted (commentary). (5.9.2-2) t ≥ √(5M_max/f), plate allowed to yield locally. (5.9.2-3) M_max = m_b·q·b², "
    "(5.9.2-4) q = N_tmax/(b·a), a = fixed (rib) edge length, b = simply supported edge at the tube, the mean "
    "width (b1 + b2)/2 of the sector; plates without ribs are taken as cantilevers. Table 5.9.2 gives m_b and α "
    "for a/b = 0.35 to 2.00 and above 2.00 (0.0833, 1.00). Rib welds, F = α·N_tmax: τ_f = αN/(t(h − S1 − 2t)) ≤ "
    "f_v^w (5.9.2-5), σ_f = 6αNe/(t(h − S1 − 2t)²) ≤ f_t^w (5.9.2-6), √(σ_f² + 3τ_f²) ≤ 1.1f_t^w (5.9.2-7), "
    "horizontal weld σ_f = αN/(t(B − S2 − 2t)) ≤ f_t^w (5.9.2-8), e from the bolt centre to the tube wall. Read "
    "from the formula and table images of the code on yuanlin8.com.",
)
OWN = Source(
    title="Bolt circle sums and the cantilever plate without ribs",
    license_status="own_derivation",
    note="For n_0 ≥ 3 bolts equally spaced on a circle of diameter D_b, Σy_i² = n_0·D_b²/8 about any diameter; "
    "y_n = D_b/2 puts a bolt on the bending plane. Without ribs the bolt load is spread over a × b and the plate "
    "taken as a cantilever of length a from the tube wall, M_max = q·a²/2; the code gives only the words "
    "'cantilever plate'.",
)


def _interp(ratio: float):
    if ratio > RATIO[-1]:
        return M_B_BEYOND, ALPHA_BEYOND
    for i in range(len(RATIO) - 1):
        r0, r1 = RATIO[i], RATIO[i + 1]
        if ratio <= r1 + 1e-12:
            s = (ratio - r0) / (r1 - r0)
            return M_B[i] + s * (M_B[i + 1] - M_B[i]), ALPHA[i] + s * (ALPHA[i + 1] - ALPHA[i])
    return M_B[-1], ALPHA[-1]  # pragma: no cover


def _formula(v, ctx):
    n0 = v["bolt_count"]
    r = v["bolt_circle_diameter"] / 2.0
    sum_y2 = n0 * r**2 / 2.0
    n_max = v["moment"] * 1000.0 * r / sum_y2 + v["axial_tension"] / n0  # kN
    out = {"sum_y_squared": sum_y2, "bolt_tension": n_max, "bolt_utilization": None}
    if v["bolt_tension_capacity"] is not None:
        out["bolt_utilization"] = n_max / v["bolt_tension_capacity"]
        if n_max > v["bolt_tension_capacity"]:
            ctx.warn("bolt_tension_exceeded", f"N_max = {n_max:.1f} kN is above N_t^b.")
    a = v["fixed_edge_length"]
    b = (v["inner_width"] + v["outer_width"]) / 2.0
    q = n_max * 1000.0 / (a * b)  # MPa
    ribbed = v["flange_type"] == "ribbed"
    if ribbed:
        ratio = a / b
        if ratio < RATIO[0] - 1e-12:
            raise CalcError("out_of_scope", f"a/b = {ratio:.3f} is below 0.35, the start of table 5.9.2.",
                            hint="Space the ribs closer or treat the plate another way.")  # fmt: skip
        m_b, alpha = _interp(ratio)
        m_max = m_b * q * b**2
    else:
        ratio, m_b, alpha = a / b, None, None
        m_max = q * a**2 / 2.0
    t_req = math.sqrt(5.0 * m_max / v["design_strength"])
    out.update(
        mean_width=b, plate_pressure=q, aspect_ratio=ratio, bending_coefficient=m_b, rib_ratio=alpha,
        plate_moment=m_max, required_thickness=t_req, rib_force=None, rib_shear_stress=None,
        rib_bending_stress=None, rib_combined_stress=None, rib_horizontal_stress=None,
    )  # fmt: skip
    if v["flange_thickness"] is not None and v["flange_thickness"] < t_req - 1e-9:
        ctx.warn("flange_too_thin", f"t = {v['flange_thickness']:.1f} mm is below the {t_req:.1f} mm required.")
    tr = v["rib_thickness"]
    if ribbed and tr is not None:
        h, s1, e = v["rib_height"], v["rib_cope_height"], v["bolt_offset"]
        width, s2 = v["rib_width"], v["rib_cope_width"]
        if h is None or e is None or width is None:
            raise CalcError("missing_input", "Rib welds need the rib height, rib width and bolt offset.",
                            hint="Give rib_height, rib_width and bolt_offset, or leave rib_thickness empty.")  # fmt: skip
        lv, lh = h - s1 - 2 * tr, width - s2 - 2 * tr
        if lv <= 0 or lh <= 0:
            raise CalcError("invalid_value", "The rib welds have no effective length after the copes and 2t.",
                            hint="Check rib_height, rib_width and the cope sizes.")  # fmt: skip
        force = alpha * n_max * 1000.0  # N
        tau = force / (tr * lv)
        sigma = 6.0 * force * e / (tr * lv**2)
        out.update(rib_force=force / 1000.0, rib_shear_stress=tau, rib_bending_stress=sigma,
                   rib_combined_stress=math.sqrt(sigma**2 + 3 * tau**2), rib_horizontal_stress=force / (tr * lh))  # fmt: skip
        ftw, fvw = v["weld_tension_strength"], v["weld_shear_strength"]
        if ftw is not None:
            if sigma > ftw or out["rib_horizontal_stress"] > ftw:
                ctx.warn("rib_weld_tension_exceeded", "A rib weld normal stress is above f_t^w.")
            if out["rib_combined_stress"] > 1.1 * ftw:
                ctx.warn("rib_weld_combined_exceeded", "√(σ_f² + 3τ_f²) is above 1.1·f_t^w.")
        if fvw is not None and tau > fvw:
            ctx.warn("rib_weld_shear_exceeded", f"τ_f = {tau:.1f} MPa is above f_v^w.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Rigid bolted tube flange to GB 50135",
        version="1.0.0",
        summary=(
            "Rigid bolted flange of a steel tube or pole to GB 50135-2019 5.9.2: the largest bolt tension under "
            "moment and axial tension, the flange plate thickness from the table 5.9.2 plate coefficients (ribbed) or "
            "as a cantilever (no ribs), and the stresses in the rib welds."
        ),
        keywords=(
            "tube flange bolt tension",
            "pole flange plate thickness",
            "ribbed flange",
            "钢管 法兰 螺栓拉力",
            "刚性法兰 法兰板厚度",
            "法兰 加劲肋 焊缝",
        ),
        inputs=(
            Param("moment", "Design bending moment at the flange.", unit="kN*m", symbol="M", hard_min=0.0),
            Param(
                "axial_tension",
                "Design axial tension (0 when in compression).",
                unit="kN",
                symbol="N",
                required=False,
                default=0.0,
                default_reason="Moment only.",
                hard_min=0.0,
            ),
            Param("bolt_count", "Number of bolts n_0, equally spaced.", symbol="n_0", hard_min=3, whole=True),
            Param("bolt_circle_diameter", "Bolt circle diameter.", unit="mm", symbol="D_b", **_POS),
            Param(
                "bolt_tension_capacity",
                "Design tension capacity of one bolt.",
                unit="kN",
                symbol="N_t^b",
                required=False,
                **_POS,
            ),
            Param(
                "flange_type",
                "Flange with ribs between the bolts, or without.",
                kind="choice",
                choices=("ribbed", "unribbed"),
                symbol="type",
            ),
            Param(
                "fixed_edge_length",
                "a: rib length (ribbed) or plate projection from the tube wall (no ribs).",
                unit="mm",
                symbol="a",
                **_POS,
            ),
            Param("inner_width", "b1: width of the plate panel at the tube wall.", unit="mm", symbol="b_1", **_POS),
            Param("outer_width", "b2: width of the plate panel at the free edge.", unit="mm", symbol="b_2", **_POS),
            Param("design_strength", "Design tensile strength f of the flange plate.", unit="MPa", symbol="f", **_POS),
            Param(
                "flange_thickness", "Flange plate thickness provided.", unit="mm", symbol="t", required=False, **_POS
            ),
            Param(
                "rib_thickness", "Rib thickness, for the weld checks.", unit="mm", symbol="t_r", required=False, **_POS
            ),
            Param("rib_height", "Rib height h.", unit="mm", symbol="h", required=False, **_POS),
            Param("rib_width", "Rib width B on the flange plate.", unit="mm", symbol="B", required=False, **_POS),
            Param(
                "rib_cope_height",
                "Cope height S1 at the foot of the rib.",
                unit="mm",
                symbol="S_1",
                required=False,
                default=0.0,
                default_reason="No cope.",
                hard_min=0.0,
            ),
            Param(
                "rib_cope_width",
                "Cope width S2 at the foot of the rib.",
                unit="mm",
                symbol="S_2",
                required=False,
                default=0.0,
                default_reason="No cope.",
                hard_min=0.0,
            ),
            Param(
                "bolt_offset", "e: bolt centre to the outer tube wall.", unit="mm", symbol="e", required=False, **_POS
            ),
            Param(
                "weld_tension_strength",
                "Butt weld tensile design strength.",
                unit="MPa",
                symbol="f_t^w",
                required=False,
                **_POS,
            ),
            Param(
                "weld_shear_strength",
                "Butt weld shear design strength.",
                unit="MPa",
                symbol="f_v^w",
                required=False,
                **_POS,
            ),
        ),  # fmt: skip
        outputs=(
            Output("bolt_tension", "Largest bolt tension (5.9.2-1).", "kN", "N_max"),
            Output("bolt_utilization", "N_max/N_t^b.", "", "N_max/N_t^b"),
            Output("required_thickness", "√(5M_max/f) (5.9.2-2).", "mm", "t_req"),
            Output("rib_force", "α·N_max on one rib.", "kN", "F"),
            Output("rib_shear_stress", "Vertical rib weld shear (5.9.2-5).", "MPa", "τ_f"),
            Output("rib_bending_stress", "Vertical rib weld bending (5.9.2-6).", "MPa", "σ_f"),
            Output("rib_combined_stress", "√(σ_f² + 3τ_f²) (5.9.2-7).", "MPa", "σ_eq"),
            Output("rib_horizontal_stress", "Horizontal rib weld (5.9.2-8).", "MPa", "σ_f,h"),
            Output("sum_y_squared", "Σy_i² = n_0·D_b²/8.", "mm**2", "Σy²", intermediate=True),
            Output("mean_width", "b = (b1 + b2)/2.", "mm", "b", intermediate=True),
            Output("plate_pressure", "q = N_max/(b·a).", "MPa", "q", intermediate=True),
            Output("aspect_ratio", "a/b.", "", "a/b", intermediate=True),
            Output("bending_coefficient", "m_b from table 5.9.2.", "", "m_b", intermediate=True),
            Output("rib_ratio", "α from table 5.9.2.", "", "α", intermediate=True),
            Output("plate_moment", "M_max per unit width.", "N*mm/mm", "M_max", intermediate=True),
        ),  # fmt: skip
        formulas=(
            "N_max = M·y_n/Σy_i² + N/n_0,   Σy_i² = n_0·D_b²/8",
            "q = N_max/(b·a),   b = (b_1 + b_2)/2",
            "M_max = m_b·q·b² (ribs),   q·a²/2 (no ribs)",
            "t ≥ √(5·M_max/f)",
            "τ_f = αN/(t(h − S_1 − 2t)),   σ_f = 6αNe/(t(h − S_1 − 2t)²)",
            "√(σ_f² + 3τ_f²) ≤ 1.1f_t^w,   σ_f,h = αN/(t(B − S_2 − 2t))",
        ),
        assumptions=(
            "The flange stays closed under the design loads (rigid flange); compression is carried by contact.",
            "Bolts are equally spaced on one circle, with a bolt on the bending plane.",
            "Table 5.9.2 is interpolated linearly in a/b.",
        ),
        limitations=(
            "Semi-rigid flanges with ordinary high-strength bolts (5.9.3), bolt shear (checked as for high-strength "
            "bolts) and the welds of the plate to the tube are not covered. DL/T 5254 and GB 50017 11.7 are not "
            "covered.",
        ),
        sources=(GB, OWN),
        related=("mechanical/G-9009", "mechanical/G-6301"),
        formula=_formula,
    )
)

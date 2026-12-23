"""mechanical/G-7181 — design forces of a bolted girder field splice, FHWA handbook volume 14 after AASHTO LRFD 2010."""

from __future__ import annotations

from math import hypot

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7181"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _web(tw, d, f1, f2):
    """Moment (kN·m) and horizontal force (kN) in the web for the stresses at its two edges, tension positive."""
    return tw * d**2 / 12.0 * abs(f1 - f2) / 1e6, tw * d / 2.0 * abs(f1 + f2) / 1e3


def _bolt(v, vertical, horizontal, moment):
    n, m = v["bolts_per_row"], v["bolt_rows"]
    s, g = v["bolt_pitch"], v["row_spacing"]
    polar = n * m / 12.0 * (s**2 * (n**2 - 1.0) + g**2 * (m**2 - 1.0))
    x, y = (m - 1.0) * g / 2.0, (n - 1.0) * s / 2.0
    count = n * m
    return hypot(vertical / count + moment * 1e3 * x / polar, horizontal / count + moment * 1e3 * y / polar)


def _formula(v, ctx):
    fcf, fncf = v["controlling_stress"], v["other_stress"]
    fy_c = v["yield_strength"]
    fy_n = v["other_yield_strength"] or fy_c
    phi, alpha, rh = v["flexure_factor"], v["alpha"], v["hybrid_factor"]
    if fcf == 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: controlling_stress is zero. No result is returned.",
            hint="Enter the stress of the flange that is closest to its resistance.",
        )
    if abs(fcf) / rh > alpha * phi * fy_c:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the controlling stress is above the flange resistance. No result is returned.",
            hint="The girder itself is overstressed. Use a larger section at the splice.",
        )
    least = 0.75 * alpha * phi * fy_c
    big_f = max((abs(fcf) / rh + alpha * phi * fy_c) / 2.0, least)
    ratio = big_f / abs(fcf)
    other = max(ratio * abs(fncf) / rh, 0.75 * alpha * phi * fy_n)
    tw, d = v["web_thickness"], v["web_depth"]
    sign = 1.0 if fcf > 0 else -1.0
    m_uw, h_uw = _web(tw, d, sign * rh * big_f, ratio * fncf)
    vu, vr = abs(v["shear"]), v["shear_resistance"]
    if vu > vr:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the shear is above the factored shear resistance of the web. No result is returned.",
            hint="Use a thicker web or closer stiffeners at the splice.",
        )
    v_uw = 1.5 * vu if vu < 0.5 * vr else (vu + vr) / 2.0
    total = m_uw + v_uw * v["eccentricity"] / 1e3
    out = {
        "controlling_flange_force": big_f * v["controlling_area"] / 1e3,
        "other_flange_force": other * v["other_area"] / 1e3,
        "web_moment": total,
        "web_horizontal_force": h_uw,
        "web_shear": v_uw,
        "slip_controlling_force": 0.8 * big_f * v["controlling_area"] / 1e3,
        "slip_other_force": 0.8 * other * v["other_area"] / 1e3,
        "slip_web_shear": 0.8 * v_uw,
        "controlling_design_stress": big_f,
        "other_design_stress": other,
        "stress_ratio": ratio,
        "web_flexure_moment": m_uw,
    }
    service = v["service_controlling_stress"], v["service_other_stress"]
    if (service[0] is None) != (service[1] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: both service stresses are needed. No result is returned.",
            hint="Enter service_controlling_stress and service_other_stress, or neither.",
        )
    if service[0] is not None:
        m_s, h_s = _web(tw, d, *service)
        m_s += 0.8 * v_uw * v["eccentricity"] / 1e3
        out |= {"slip_web_moment": m_s, "slip_web_horizontal_force": h_s}
    group = [v[name] for name in ("bolts_per_row", "bolt_pitch", "row_spacing")]
    if any(x is not None for x in group):
        if any(x is None for x in group):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: bolts_per_row, bolt_pitch and row_spacing go together. No result is returned.",
                hint="Enter all three, or none.",
            )
        out["web_bolt_force"] = _bolt(v, v_uw, h_uw, total)
        if service[0] is not None:
            out["slip_web_bolt_force"] = _bolt(v, 0.8 * v_uw, h_s, m_s)
    if big_f == least:
        ctx.warn("minimum_governs", "The minimum of 75 % of the flange resistance governs the controlling flange.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bolted field splice of a bridge girder: design forces (AASHTO LRFD 2010)",
        version="1.0.0",
        summary=(
            "Design forces for the flange and web splices of a steel bridge girder: flange forces, web moment, horizontal "
            "force and shear, the forces for the slip check, and the force on the worst web bolt."
        ),
        keywords=(
            "bolted field splice girder AASHTO",
            "flange splice design force controlling flange",
            "web splice moment and horizontal force",
            "6.13.6.1.4 splice design stress Fcf",
            "plate girder splice bridge",
            "钢桥 主梁 栓接 拼接 设计内力",
            "工地拼接 翼缘拼接 腹板拼接 AASHTO",
            "钢板梁 现场螺栓接头 控制翼缘",
        ),
        inputs=(
            Param(
                "controlling_stress",
                "Factored stress at mid-thickness of the controlling flange, tension positive.",
                unit="MPa",
                symbol="f_cf",
            ),
            Param(
                "other_stress",
                "Factored stress at mid-thickness of the other flange for the same load, tension positive.",
                unit="MPa",
                symbol="f_ncf",
            ),
            Param("yield_strength", "Yield strength of the controlling flange.", unit="MPa", symbol="F_yf", **_POS),
            Param(
                "other_yield_strength",
                "Yield strength of the other flange. Left out: the same.",
                unit="MPa",
                symbol="F_yf2",
                required=False,
                **_POS,
            ),
            Param(
                "controlling_area",
                "Smaller effective area of the controlling flange beside the splice. In compression the gross area.",
                unit="mm^2",
                symbol="A_e",
                **_POS,
            ),
            Param("other_area", "The same for the other flange.", unit="mm^2", symbol="A_e2", **_POS),
            Param("web_depth", "Depth of the web.", unit="mm", symbol="D", **_POS),
            Param("web_thickness", "Smaller web thickness beside the splice.", unit="mm", symbol="t_w", **_POS),
            Param("shear", "Factored shear at the splice.", unit="kN", symbol="V_u"),
            Param("shear_resistance", "Factored shear resistance of the web.", unit="kN", symbol="V_r", **_POS),
            Param(
                "eccentricity",
                "Distance from the centre of the splice to the centre of the web bolts on one side.",
                unit="mm",
                symbol="e",
                hard_min=0.0,
            ),
            Param(
                "service_controlling_stress",
                "Stress of the controlling flange under Service II, tension positive.",
                unit="MPa",
                symbol="f_s",
                required=False,
            ),
            Param(
                "service_other_stress",
                "Stress of the other flange under Service II, tension positive.",
                unit="MPa",
                symbol="f_os",
                required=False,
            ),
            Param(
                "bolts_per_row",
                "Web bolts in one vertical row.",
                unit="1",
                symbol="n",
                required=False,
                whole=True,
                hard_min=2.0,
            ),
            Param(
                "bolt_rows",
                "Vertical rows of web bolts on each side.",
                unit="1",
                symbol="m",
                default=2.0,
                default_reason="The least number that the standard allows.",
                whole=True,
                hard_min=2.0,
            ),
            Param("bolt_pitch", "Vertical pitch of the web bolts.", unit="mm", symbol="s", required=False, **_POS),
            Param("row_spacing", "Distance between the vertical rows.", unit="mm", symbol="g", required=False, **_POS),
            Param(
                "alpha",
                "Flange strength over yield strength, below 1 when the flange buckles first.",
                unit="1",
                symbol="α",
                default=1.0,
                default_reason="On the safe side.",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "hybrid_factor",
                "Hybrid factor.",
                unit="1",
                symbol="R_h",
                default=1.0,
                default_reason="Webs and flanges of the same steel.",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "flexure_factor",
                "Resistance factor for bending.",
                unit="1",
                symbol="φ_f",
                default=1.0,
                default_reason="AASHTO LRFD value used in the example.",
                hard_max=1.0,
                **_POS,
            ),
        ),
        outputs=(
            Output("controlling_flange_force", "Design force of the controlling flange splice.", "kN", "P_cf"),
            Output("other_flange_force", "Design force of the other flange splice.", "kN", "P_ncf"),
            Output("web_moment", "Design moment of the web splice, with the shear offset.", "kN*m", "M_t"),
            Output("web_horizontal_force", "Design horizontal force of the web splice.", "kN", "H_uw"),
            Output("web_shear", "Design shear of the web splice.", "kN", "V_uw"),
            Output("web_bolt_force", "Force on the worst web bolt.", "kN", "P_r"),
            Output("slip_controlling_force", "Slip check: force of the controlling flange.", "kN", "P_fs"),
            Output("slip_other_force", "Slip check: force of the other flange.", "kN", "P_fs2"),
            Output("slip_web_shear", "Slip check: web shear.", "kN", "V_ws"),
            Output("slip_web_moment", "Slip check: web moment with the shear offset.", "kN*m", "M_ts"),
            Output("slip_web_horizontal_force", "Slip check: horizontal web force.", "kN", "H_s"),
            Output("slip_web_bolt_force", "Slip check: force on the worst web bolt.", "kN", "P_rs"),
            Output("controlling_design_stress", "Design stress, controlling flange.", "MPa", "F_cf", intermediate=True),
            Output("other_design_stress", "Design stress, other flange.", "MPa", "F_ncf", intermediate=True),
            Output("stress_ratio", "Design stress over calculated stress.", "1", "R_cf", intermediate=True),
            Output("web_flexure_moment", "Web moment from bending alone.", "kN*m", "M_uw", intermediate=True),
        ),
        formulas=(
            "F_cf = (|f_cf|/R_h + α·φ_f·F_yf)/2 ≥ 0.75·α·φ_f·F_yf, P_cf = F_cf·A_e",
            "F_ncf = R_cf·|f_ncf|/R_h ≥ 0.75·α·φ_f·F_yf2, R_cf = F_cf/|f_cf|, P_ncf = F_ncf·A_e2",
            "M_uw = t_w·D²/12·|R_h·F_cf − R_cf·f_ncf|, H_uw = t_w·D/2·|R_h·F_cf + R_cf·f_ncf|",
            "F_cf in M_uw and H_uw has the sign of f_cf",
            "V_uw = 1.5·V_u (V_u < 0.5·V_r), (V_u + V_r)/2 otherwise",
            "M_t = M_uw + V_uw·e",
            "Slip: P_fs = 0.8·P_cf, P_fs2 = 0.8·P_ncf, V_ws = 0.8·V_uw",
            "Slip: M_ts = t_w·D²/12·|f_s − f_os| + V_ws·e, H_s = t_w·D/2·|f_s + f_os|",
            "I_p = n·m/12·[s²·(n² − 1) + g²·(m² − 1)], N_b = n·m",
            "P_r = √((V_uw/N_b + M_t·x/I_p)² + (H_uw/N_b + M_t·y/I_p)²)",
            "x = (m − 1)·g/2, y = (n − 1)·s/2",
        ),
        assumptions=(
            "The web bolts fill a rectangle, and the bolts share the loads elastically.",
            "The web stresses are taken at mid-thickness of the flanges, a little on the safe side.",
            "The largest moment and the largest shear act together.",
        ),
        limitations=(
            "Follows AASHTO LRFD 2010 (5th edition). Later editions design splices in another way.",
            "Run it once for each sign of the live load moment. Both flanges can control.",
            "The splice plates, bolt strength, slip resistance and fatigue are separate checks.",
        ),
        sources=(
            fhwa(
                "splice",
                "5.1 to 5.7, equations 1 to 11, and the worked example in 10 and 11",
                "In case 2 of the example the web forces are printed without the sign of the compressed flange.",
            ),
        ),
        related=("mechanical/G-6302", "mechanical/G-6303"),
        formula=_formula,
    )
)

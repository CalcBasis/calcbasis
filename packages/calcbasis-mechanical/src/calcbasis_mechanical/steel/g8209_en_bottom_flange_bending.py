"""mechanical/G-8209 — bottom flange under trolley wheels: local bending (5.8) and resistance (6.7), EN 1993-6."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-8209"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _poly(a, b, c, k):
    return lambda mu: a + b * mu + c * math.exp(k * mu)


# Table 5.2: c_x0, c_x1, c_x2, c_y0, c_y1 (c_y2 = 0).
COEFFICIENTS = {
    "parallel": (
        _poly(0.050, -0.580, 0.148, 3.015),
        _poly(2.230, -1.490, 1.390, -18.33),
        _poly(0.730, -1.580, 2.910, -6.000),
        _poly(-2.110, 1.977, 0.0076, 6.530),
        _poly(10.108, -7.408, -10.108, -1.364),
    ),
    "taper": (
        _poly(-0.981, -1.479, 1.120, 1.322),
        _poly(1.810, -1.150, 1.060, -7.700),
        _poly(1.990, -2.810, 0.840, -4.690),
        _poly(-1.096, 1.095, 0.192, -6.000),
        _poly(3.965, -4.835, -3.965, -2.675),
    ),
}

EN_58 = Source(
    title="EN 1993-6:2007, Eurocode 3, Design of steel structures, Part 6: Crane supporting structures, 5.8",
    publisher="CEN",
    license_status="method_cited",
    section="5.8 (5.5) to (5.8), Table 5.2",
    note="Bottom flange of an I-section loaded by wheels: σ_ox,Ed = c_x·F_z,Ed/t_1², σ_oy,Ed = c_y·F_z,Ed/t_1² at "
    "location 0 (web-to-flange transition), 1 (wheel centreline) and 2 (flange edge), with μ = 2n/(b − t_w) and "
    "the Table 5.2 coefficients for parallel or taper (14% or 8°) flanges; signs positive for tension at the "
    "bottom face. Valid for wheels more than b from the beam end and spaced x_w ≥ 1.5b. At an unstiffened "
    "perpendicular end σ_oy,end,Ed = (5.6 − 3.225μ − 2.8μ³)F_z,Ed/t_f². Method cited; text not reproduced. "
    "Checked against a public copy of EN 1993-6:2007 (PDF pages 20 to 21) on 2026-12-20.",
)
EN_67 = Source(
    title="EN 1993-6:2007, Eurocode 3, Design of steel structures, Part 6: Crane supporting structures, 6.7",
    publisher="CEN",
    license_status="method_cited",
    section="6.7 (6.2) to (6.4), Table 6.2",
    note="Resistance of a bottom flange to a wheel load F_f,Rd = ℓ_eff·t_f²·(f_y/γ_M0)/(4m)·[1 − (σ_f,Ed/(f_y/γ_M0))²], "
    "with m = 0.5(b − t_w) − 0.8r − n for rolled sections and 0.5(b − t_w) − 0.8√2·a − n for welded sections. "
    "Table 6.2 gives ℓ_eff for a wheel (a) next to a non-reinforced simple joint, 2(m + n); (b) remote from the "
    "member end, 4√2(m + n), or 2√2(m + n) + 0.5x_w when x_w < 4√2(m + n); (c) next to an end stop at x_e ≤ "
    "2√2(m + n), 2(m + n)[x_e/m + √(1 + (x_e/m)²)] but not more than √2(m + n) + x_e, or √2(m + n) + (x_w + x_e)/2 "
    "when x_w < 2√2(m + n) + x_e; (d) next to a fully supported end at x_e ≤ 2√2(m + n), "
    "2√2(m + n) + x_e + 2(m + n)²/x_e, or √2(m + n) + (x_e + x_w)/2 + (m + n)²/x_e when x_w is less than the first "
    "expression. Method cited; text not reproduced. Checked against a public copy of EN 1993-6:2007 (PDF pages "
    "26 to 27) on 2026-12-20.",
)
EN_61 = Source(
    title="EN 1993-1-1:2005, Eurocode 3, Design of steel structures, Part 1-1, 6.1",
    publisher="CEN",
    license_status="method_cited",
    section="6.1(1) NOTE 2B",
    note="Recommended partial factor γ_M0 = 1.00; the National Annex may give another value.",
)
WHEEL_CASES = ("simple_joint", "remote", "end_stop", "end_supported")
R2 = 2.0**0.5


def _resist_length(case, m, n, xw, xe):
    k = m + n
    if case == "simple_joint":
        return 2.0 * k
    if case == "remote":
        if xw is None or xw >= 4.0 * R2 * k:
            return 4.0 * R2 * k
        return 2.0 * R2 * k + 0.5 * xw
    if xe is None:
        raise CalcError(
            "missing_input",
            "This wheel position needs x_e, the distance from the member end to the wheel centreline.",
            hint="Enter end_distance.",
        )
    if xe > 2.0 * R2 * k:
        raise CalcError(
            "invalid_value",
            "Table 6.2 cases (c) and (d) apply for x_e ≤ 2√2(m + n).",
            hint="For a wheel further from the end use the remote case.",
        )
    if case == "end_stop":
        value = 2.0 * k * (xe / m + (1.0 + (xe / m) ** 2) ** 0.5)
        if xw is None or xw >= 2.0 * R2 * k + xe:
            return min(value, R2 * k + xe)
        return min(value, R2 * k + (xw + xe) / 2.0)
    full = 2.0 * R2 * k + xe + 2.0 * k**2 / xe
    if xw is None or xw >= full:
        return full
    return R2 * k + (xe + xw) / 2.0 + k**2 / xe


def _formula(v, ctx):
    b, tw, n, t1 = v["flange_width"], v["web_thickness"], v["edge_distance"], v["flange_thickness"]
    if n > (b - tw) / 2.0:
        raise CalcError(
            "invalid_value",
            "The wheel centreline lies beyond the outstand: n must not exceed (b − t_w)/2.",
            hint="Enter n, the distance from the wheel centreline to the free edge of the flange.",
        )
    mu = 2.0 * n / (b - tw)
    f = v["wheel_load"] * 1000.0
    cx0, cx1, cx2, cy0, cy1 = (c(mu) for c in COEFFICIENTS[v["flange_type"]])
    q = f / t1**2
    out = {
        "mu": mu,
        "cx0": cx0,
        "cx1": cx1,
        "cx2": cx2,
        "cy0": cy0,
        "cy1": cy1,
        "sigma_x0": cx0 * q,
        "sigma_x1": cx1 * q,
        "sigma_x2": cx2 * q,
        "sigma_y0": cy0 * q,
        "sigma_y1": cy1 * q,
    }
    tf = v["mean_flange_thickness"] if v["mean_flange_thickness"] is not None else t1
    out["sigma_y_end"] = (5.6 - 3.225 * mu - 2.8 * mu**3) * f / tf**2
    if v["wheel_spacing"] is not None and v["wheel_spacing"] < 1.5 * b:
        ctx.warn("close_wheels", "Wheel spacing x_w < 1.5b: Table 5.2 is outside its stated range.")
    if v["yield_strength"] is not None:
        if v["section_type"] == "rolled":
            if v["root_radius"] is None:
                raise CalcError("missing_input", "A rolled section needs the root radius r.", hint="Enter root_radius.")
            m = 0.5 * (b - tw) - 0.8 * v["root_radius"] - n
        else:
            if v["weld_throat"] is None:
                raise CalcError(
                    "missing_input", "A welded section needs the fillet weld throat a.", hint="Enter weld_throat."
                )
            m = 0.5 * (b - tw) - 0.8 * R2 * v["weld_throat"] - n
        if m <= 0.0:
            raise CalcError(
                "invalid_value",
                "The lever arm m from the wheel to the flange root is not positive.",
                hint="Check n, r or a: the wheel must bear outside the root of the flange.",
            )
        l_res = _resist_length(v["wheel_position"], m, n, v["wheel_spacing"], v["end_distance"])
        fd = v["yield_strength"] / v["gamma_m0"]
        ratio = v["flange_stress"] / fd
        if ratio >= 1.0:
            raise CalcError(
                "invalid_value",
                "The global flange stress σ_f,Ed reaches f_y/γ_M0, so no resistance is left.",
                hint="Check the flange stress from overall bending.",
            )
        f_rd = l_res * tf**2 * fd / (4.0 * m) * (1.0 - ratio**2) / 1000.0
        out.update(lever_arm=m, resisting_length=l_res, flange_resistance=f_rd, utilization=v["wheel_load"] / f_rd)
        if v["wheel_load"] > f_rd:
            ctx.warn("flange_overloaded", "F_z,Ed exceeds F_f,Rd.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bottom flange under trolley wheels: local bending and resistance (EN 1993-6)",
        version="1.1.0",
        summary=(
            "Local longitudinal and transverse bending stresses in the bottom flange of an I-section runway or "
            "monorail beam under the wheels of an underslung trolley or hoist, at the root, under the wheel and at "
            "the flange edge, the transverse stress at an unstiffened beam end (5.8), and the flange resistance "
            "F_f,Rd to the wheel load with the Table 6.2 effective lengths (6.7), per EN 1993-6."
        ),
        keywords=(
            "EN 1993-6 5.8 bottom flange local bending wheel load",
            "monorail underslung trolley flange bending cx cy mu",
            "hoist trolley bottom flange stress table 5.2",
            "bottom flange resistance wheel load Ff,Rd EN 1993-6 6.7",
            "欧标 单轨吊 下翼缘局部受弯",
            "悬挂吊车 电动葫芦 下翼缘 轮压 弯曲应力",
        ),
        inputs=(
            Param("wheel_load", "Vertical wheel load F_z,Ed.", unit="kN", symbol="F_{z,Ed}", **_POS),
            Param(
                "flange_type",
                "Parallel flanges, or taper flanges (slope 14% or 8°).",
                kind="choice",
                choices=tuple(COEFFICIENTS),
            ),
            Param("flange_width", "Flange width b.", unit="mm", symbol="b", **_POS),
            Param("web_thickness", "Web thickness t_w.", unit="mm", symbol="t_w", **_POS),
            Param(
                "edge_distance",
                "Distance n from the wheel load centreline to the free edge of the flange.",
                unit="mm",
                symbol="n",
                **_POS,
            ),
            Param(
                "flange_thickness",
                "Flange thickness t_1 at the wheel centreline.",
                unit="mm",
                symbol="t_1",
                **_POS,
            ),
            Param(
                "mean_flange_thickness",
                "Mean flange thickness t_f for the end check; default t_1.",
                unit="mm",
                symbol="t_f",
                required=False,
                **_POS,
            ),
            Param("wheel_spacing", "Distance x_w between adjacent wheels.", unit="mm", required=False, **_POS),
            Param(
                "yield_strength",
                "Flange yield strength f_y; enter it to get the resistance F_f,Rd of 6.7.",
                unit="MPa",
                symbol="f_y",
                required=False,
                **_POS,
            ),
            Param(
                "section_type",
                "Rolled or welded section, for the lever arm m.",
                kind="choice",
                choices=("rolled", "welded"),
                default="rolled",
                default_reason="Most monorail beams are rolled I-sections.",
            ),
            Param(
                "root_radius", "Root radius r of a rolled section.", unit="mm", symbol="r", required=False, hard_min=0.0
            ),
            Param(
                "weld_throat",
                "Throat a of the web-to-flange fillet weld.",
                unit="mm",
                symbol="a",
                required=False,
                **_POS,
            ),
            Param(
                "wheel_position",
                "Wheel position case of Table 6.2.",
                kind="choice",
                choices=WHEEL_CASES,
                default="remote",
                default_reason="A wheel away from member ends is the usual case.",
            ),
            Param(
                "end_distance",
                "Distance x_e from the member end to the wheel centreline (cases end_stop and end_supported).",
                unit="mm",
                symbol="x_e",
                required=False,
                **_POS,
            ),
            Param(
                "flange_stress",
                "Stress σ_f,Ed at the flange midline from overall bending of the beam.",
                unit="MPa",
                symbol="σ_f,Ed",
                default=0.0,
                default_reason="No global bending stress unless entered.",
                hard_min=0.0,
            ),
            Param(
                "gamma_m0",
                "Partial factor γ_M0.",
                unit="1",
                default=1.0,
                default_reason="Recommended value of EN 1993-1-1 6.1.",
                **_POS,
            ),
        ),
        outputs=(
            Output("mu", "Ratio μ = 2n/(b − t_w).", "1", "μ"),
            Output("cx0", "Coefficient c_x0.", "1", "c_x0"),
            Output("cx1", "Coefficient c_x1.", "1", "c_x1"),
            Output("cx2", "Coefficient c_x2.", "1", "c_x2"),
            Output("cy0", "Coefficient c_y0.", "1", "c_y0"),
            Output("cy1", "Coefficient c_y1 (c_y2 = 0).", "1", "c_y1"),
            Output("sigma_x0", "Longitudinal stress at the web-to-flange transition.", "MPa", "σ_ox0"),
            Output("sigma_x1", "Longitudinal stress under the wheel.", "MPa", "σ_ox1"),
            Output("sigma_x2", "Longitudinal stress at the flange edge.", "MPa", "σ_ox2"),
            Output("sigma_y0", "Transverse stress at the web-to-flange transition.", "MPa", "σ_oy0"),
            Output("sigma_y1", "Transverse stress under the wheel.", "MPa", "σ_oy1"),
            Output("sigma_y_end", "Transverse stress at an unstiffened beam end.", "MPa", "σ_oy,end"),
            Output("lever_arm", "Lever arm m from the wheel to the flange root.", "mm", "m"),
            Output("resisting_length", "Effective length ℓ_eff of flange resisting the wheel (Table 6.2).", "mm"),
            Output("flange_resistance", "Bottom flange resistance F_f,Rd.", "kN", "F_f,Rd"),
            Output("utilization", "F_z,Ed/F_f,Rd.", "1"),
        ),
        formulas=(
            "μ = 2n/(b − t_w)   (5.7)",
            "σ_ox,Ed = c_x·F_z,Ed/t_1²; σ_oy,Ed = c_y·F_z,Ed/t_1²; c_y2 = 0   (5.5), (5.6)",
            "parallel c_x0 = 0.050 − 0.580μ + 0.148e^(3.015μ)",
            "parallel c_x1 = 2.230 − 1.490μ + 1.390e^(−18.33μ)",
            "parallel c_x2 = 0.730 − 1.580μ + 2.910e^(−6.000μ)",
            "parallel c_y0 = −2.110 + 1.977μ + 0.0076e^(6.530μ)",
            "parallel c_y1 = 10.108 − 7.408μ − 10.108e^(−1.364μ)",
            "taper c_x0 = −0.981 − 1.479μ + 1.120e^(1.322μ)",
            "taper c_x1 = 1.810 − 1.150μ + 1.060e^(−7.700μ)",
            "taper c_x2 = 1.990 − 2.810μ + 0.840e^(−4.690μ)",
            "taper c_y0 = −1.096 + 1.095μ + 0.192e^(−6.000μ)",
            "taper c_y1 = 3.965 − 4.835μ − 3.965e^(−2.675μ)",
            "σ_oy,end,Ed = (5.6 − 3.225μ − 2.8μ³)·F_z,Ed/t_f²   (5.8)",
            "F_f,Rd = ℓ_eff·t_f²·(f_y/γ_M0)/(4m)·[1 − (σ_f,Ed/(f_y/γ_M0))²]   (6.2)",
            "m = 0.5(b − t_w) − 0.8r − n (rolled), 0.5(b − t_w) − 0.8√2·a − n (welded)",
            "ℓ_eff (Table 6.2): 2(m + n); 4√2(m + n) or 2√2(m + n) + 0.5x_w; end cases with x_e",
        ),
        assumptions=(
            "Positive stresses are tension at the bottom face of the flange.",
            "The location 0 to 2 stresses apply to wheels more than b from the beam end.",
        ),
        limitations=(
            "Table 5.3 approximate values near the flange edge are not used.",
            "Taper coefficients are for 14% or 8° slopes; for smaller slopes the parallel ones are conservative.",
            "The flange stresses must still be combined with global bending and checked by the user.",
            "For F_f,Rd the flange thickness t_1 is used as t_f.",
        ),
        sources=(EN_58, EN_67, EN_61),
        related=("mechanical/G-8208", "mechanical/G-8205"),
        formula=_formula,
    )
)

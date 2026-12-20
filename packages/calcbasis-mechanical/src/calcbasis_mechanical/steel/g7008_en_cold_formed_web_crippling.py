"""mechanical/G-7008 — local transverse resistance of cold-formed webs, EN 1993-1-3 6.1.7.2 to 6.1.7.4."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7008"
LOADINGS = ("single", "opposing")
YES_NO = ("no", "yes")
WEBS = ("one", "two_or_more")
CATEGORIES = ("category_1", "category_2")
PROFILES = ("sheeting", "liner_tray_or_hat")
# (6.20a) to (6.20d): α by category and profile
ALPHA = {
    ("category_1", "sheeting"): 0.075,
    ("category_1", "liner_tray_or_hat"): 0.057,
    ("category_2", "sheeting"): 0.15,
    ("category_2", "liner_tray_or_hat"): 0.115,
}
EXPRESSIONS = (
    "6.15a",
    "6.15b",
    "6.15c",
    "6.15d",
    "6.15e",
    "6.15f",
    "6.15g",
    "6.16a",
    "6.16b",
    "6.16c",
    "6.16d",
    "6.18",
)
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN_1993_1_3 = Source(
    title="EN 1993-1-3, Eurocode 3: Design of steel structures — Part 1-3: Supplementary rules for cold-formed "
    "members and sheeting",
    publisher="CEN",
    license_status="method_cited",
    section="6.1.7.2 to 6.1.7.4, expressions (6.14a) to (6.22), figures 6.7 to 6.10 (2006 edition with AC:2009)",
    note="Valid for h_w/t ≤ 200, r/t ≤ 6 and 45° ≤ φ ≤ 90°. k = f_yb/228 (f_yb in N/mm²); k1 = 1.33 − 0.33k; "
    "k2 = 1.15 − 0.15r/t within 0.50 to 1.0; k3 = 0.7 + 0.3(φ/90)²; k4 = 1.22 − 0.22k; k5 = 1.06 − 0.06r/t ≤ "
    "1.0. Single load, c ≤ 1.5h_w: stiffened flanges k1k2k3[9.04 − (h_w/t)/60][1 + 0.01s_s/t]t²f_yb/γM1 (6.15a); "
    "unstiffened flanges k1k2k3[5.92 − (h_w/t)/132]·[1 + 0.01s_s/t] (s_s/t ≤ 60, 6.15b) or [0.71 + 0.015s_s/t] "
    "(6.15c). c > 1.5h_w: k3k4k5[14.7 − (h_w/t)/49.5]·[1 + 0.007s_s/t] (6.15d) or [0.75 + 0.011s_s/t] (6.15e). "
    "Two opposing loads closer than 1.5h_w: k1k2k3[6.66 − (h_w/t)/64][1 + 0.01s_s/t] (6.15f) or "
    "k3k4k5[21.0 − (h_w/t)/16.3][1 + 0.0013s_s/t] (6.15g). Web rotation prevented: k7[8.8 + 1.1√(s_s/t)] "
    "(6.16a), k5*k6[13.2 + 2.87√(s_s/t)] (6.16b), k10k11[8.8 + 1.1√(s_s/t)] (6.16c), k8k9[13.2 + 2.87√(s_s/t)] "
    "(6.16d), with k5* = 1.49 − 0.53k ≥ 0.6, k6 = 0.88 − 0.12t/1.9, k7 = 1 + h_w/(750t) (s_s/t < 150) or 1.20, "
    "k8 = 1/k (s_s/t < 66.5) or (1.10 − h_w/(665t))/k, k9 = 0.82 + 0.15t/1.9, k10 = (0.98 − h_w/(865t))/k, "
    "k11 = 0.64 + 0.31t/1.9. Two or more webs (6.1.7.3), valid for c ≥ 40 mm, r/t ≤ 10, h_w/t ≤ 200 sin φ and "
    "45° ≤ φ ≤ 90°: R_w,Rd = α t² √(f_yb E)(1 − 0.1√(r/t))[0.5 + √(0.02 l_a/t)][2.4 + (φ/90)²]/γM1 per web (6.18); "
    "l_a = 10 mm for category 1 (6.19a); for category 2 l_a = s_s for β_V ≤ 0.2 and 10 mm for β_V ≥ 0.3, linear "
    "between (6.19b, c), β_V = (|V_Ed,1| − |V_Ed,2|)/(|V_Ed,1| + |V_Ed,2|); l_a ≤ 200 mm; α = 0.075 and 0.057 "
    "(category 1, sheeting and liner trays or hat sections), 0.15 and 0.115 (category 2) (6.20a to d). "
    "Stiffened webs (6.1.7.4), 2 < e_max/t < 12: factor κ_a,s = 1.45 − 0.05e_max/t ≤ 0.95 + 35000t²e_min/(b_d²s_p) "
    "(6.22). Recommended γM1 = 1.00. Method cited; text not reproduced. Checked against a public copy of "
    "EN 1993-1-3:2006 (PDF pages 10, 49 to 54) on 2026-12-20.",
)


def coefficients(fyb: float, r_t: float, phi: float) -> dict[str, float]:
    """k1 to k5 and k of 6.1.7.2(3)."""
    k = fyb / 228.0
    return {
        "k": k,
        "k1": 1.33 - 0.33 * k,
        "k2": min(max(1.15 - 0.15 * r_t, 0.50), 1.0),
        "k3": 0.7 + 0.3 * (phi / 90.0) ** 2,
        "k4": 1.22 - 0.22 * k,
        "k5": min(1.06 - 0.06 * r_t, 1.0),
    }


def bearing_length(category: str, ss: float, beta_v: float | None) -> float:
    """Effective bearing length l_a of (6.19a) to (6.19c), mm, before the 200 mm cap."""
    if category == "category_1":
        return 10.0
    assert beta_v is not None
    if beta_v <= 0.2:
        return ss
    if beta_v >= 0.3:
        return 10.0
    return ss + (10.0 - ss) * (beta_v - 0.2) / 0.1


def _need(v, names: tuple[str, ...], why: str):
    missing = [n for n in names if v[n] is None]
    if missing:
        raise CalcError(
            "missing_input",
            f"{CALC_ID} needs {', '.join(missing)} {why}.",
            hint="Give the missing inputs or leave out the option that needs them.",
        )


def _multiple_webs(v, ctx):
    t, hw, r, phi, ss, c = (
        v["thickness"],
        v["web_height"],
        v["inner_radius"],
        v["web_angle"],
        v["bearing_length"],
        v["end_distance"],
    )
    fyb, e = v["basic_yield_strength"], v["elastic_modulus"]
    _need(v, ("category", "profile"), "for sections with two or more webs")
    category, profile = v["category"], v["profile"]
    if category not in CATEGORIES:
        raise CalcError("invalid_value", f"category = {category!r} is not one of {', '.join(CATEGORIES)}.", hint="")
    if profile not in PROFILES:
        raise CalcError("invalid_value", f"profile = {profile!r} is not one of {', '.join(PROFILES)}.", hint="")
    r_t, h_t = r / t, hw / t
    bad = []
    if c < 40.0:
        bad.append(f"c = {c:g} mm < 40 mm")
    if r_t > 10.0:
        bad.append(f"r/t = {r_t:.2f} > 10")
    if h_t > 200.0 * math.sin(math.radians(phi)):
        bad.append(f"h_w/t = {h_t:.1f} > 200 sin φ = {200.0 * math.sin(math.radians(phi)):.1f}")
    if phi < 45.0:
        bad.append(f"φ = {phi:g}° < 45°")
    if bad:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: {', '.join(bad)} (conditions of 6.1.7.3(1)). "
            "No result is returned.",
            hint="Outside these limits the resistance has to come from tests (section 9).",
        )
    if v["rotation_restrained"] == "yes" or v["loading"] == "opposing":
        ctx.warn("single_web_inputs_ignored", "loading and rotation_restrained only apply to single webs.")
    out: dict[str, float] = {}
    beta_v = None
    if category == "category_2":
        _need(v, ("shear_larger", "shear_smaller"), "to find β_V for category 2")
        v1, v2 = abs(v["shear_larger"]), abs(v["shear_smaller"])
        if v2 > v1:
            v1, v2 = v2, v1
        if v1 + v2 <= 0.0:
            raise CalcError("invalid_value", "The shear forces on both sides cannot both be zero.", hint="")
        beta_v = (v1 - v2) / (v1 + v2)
        out["shear_ratio"] = beta_v
    la = bearing_length(category, ss, beta_v)
    if la > 200.0:
        la = 200.0
        ctx.warn("bearing_length_capped", "l_a is limited to 200 mm (6.1.7.3(3)).")
    alpha = ALPHA[(category, profile)]
    factor = (
        alpha
        * math.sqrt(fyb * e)
        / fyb
        * (1.0 - 0.1 * math.sqrt(r_t))
        * (0.5 + math.sqrt(0.02 * la / t))
        * (2.4 + (phi / 90.0) ** 2)
    )
    out.update({"effective_bearing_length": la, "alpha": alpha})
    return out, factor, "6.18"


def _formula(v, ctx):
    t, g1, fyb = v["thickness"], v["gamma_m1"], v["basic_yield_strength"]
    if v["webs"] not in WEBS:
        raise CalcError("invalid_value", f"webs = {v['webs']!r} is not one of {', '.join(WEBS)}.", hint="")
    if v["webs"] == "one":
        out, factor, eq = _single_web(v, ctx)
    else:
        out, factor, eq = _multiple_webs(v, ctx)
    if factor <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: expression ({eq}) gives no positive resistance. "
            "No result is returned.",
            hint="Check f_yb, h_w/t and the bearing length.",
        )
    stiff = ("fold_eccentricity_max", "fold_eccentricity_min", "developed_flange_width", "slant_height")
    if v["fold_eccentricity_max"] is not None:
        _need(v, stiff, "for a stiffened web (6.1.7.4)")
        emax, emin, bd, sp = (v[n] for n in stiff)
        if emin > emax:
            emax, emin = emin, emax
        if not 2.0 < emax / t < 12.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID} does not apply to these inputs: e_max/t = {emax / t:.2f} is not between 2 and 12 "
                "(6.21). No result is returned.",
                hint="Treat the web as unstiffened or determine the resistance by tests.",
            )
        kas = min(1.45 - 0.05 * emax / t, 0.95 + 35000.0 * t**2 * emin / (bd**2 * sp))
        out["stiffened_web_factor"] = kas
        factor *= kas
    rw = factor * t**2 * fyb / g1 / 1000.0
    out.update({"web_resistance": rw, "resistance_factor": factor})
    out["expression"] = float(EXPRESSIONS.index(eq) + 1)
    if v["design_force"] is not None:
        out["utilization"] = v["design_force"] / rw
        if out["utilization"] > 1.0:
            ctx.warn("web_crippling_fails", "F_Ed exceeds R_w,Rd (6.13).")
    return out


def _single_web(v, ctx):
    t, hw, r, phi, ss, c = (
        v["thickness"],
        v["web_height"],
        v["inner_radius"],
        v["web_angle"],
        v["bearing_length"],
        v["end_distance"],
    )
    fyb = v["basic_yield_strength"]
    loading = v["loading"]
    if loading not in LOADINGS:
        raise CalcError("invalid_value", f"loading = {loading!r} is not one of {', '.join(LOADINGS)}.", hint="")
    h_t, r_t, s_t = hw / t, r / t, ss / t
    bad = []
    if h_t > 200.0:
        bad.append(f"h_w/t = {h_t:.1f} > 200")
    if r_t > 6.0:
        bad.append(f"r/t = {r_t:.2f} > 6")
    if phi < 45.0:
        bad.append(f"φ = {phi:g}° < 45°")
    if bad:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: {', '.join(bad)} (limits (6.14a) to (6.14c)). "
            "No result is returned.",
            hint="Outside these limits the resistance has to come from tests (section 9).",
        )
    kc = coefficients(fyb, r_t, phi)
    near = c <= 1.5 * hw
    out = dict(kc)
    if v["rotation_restrained"] == "yes":
        k = kc["k"]
        if loading == "single" and near:
            k7 = 1.0 + hw / (750.0 * t) if s_t < 150.0 else 1.20
            factor, eq = k7 * (8.8 + 1.1 * math.sqrt(s_t)), "6.16a"
        elif loading == "single":
            k5s = max(1.49 - 0.53 * k, 0.6)
            k6 = 0.88 - 0.12 * t / 1.9
            if k6 <= 0.0:
                raise CalcError(
                    "out_of_scope",
                    f"{CALC_ID} does not apply to these inputs: k6 = 0.88 − 0.12t/1.9 is not positive for "
                    f"t = {t:g} mm. No result is returned.",
                    hint="(6.16b) is meant for thin cold-formed webs.",
                )
            factor, eq = k5s * k6 * (13.2 + 2.87 * math.sqrt(s_t)), "6.16b"
        elif near:
            k10 = (0.98 - hw / (865.0 * t)) / k
            k11 = 0.64 + 0.31 * t / 1.9
            factor, eq = k10 * k11 * (8.8 + 1.1 * math.sqrt(s_t)), "6.16c"
        else:
            k8 = 1.0 / k if s_t < 66.5 else (1.10 - hw / (665.0 * t)) / k
            k9 = 0.82 + 0.15 * t / 1.9
            factor, eq = k8 * k9 * (13.2 + 2.87 * math.sqrt(s_t)), "6.16d"
    else:
        k123 = kc["k1"] * kc["k2"] * kc["k3"]
        k345 = kc["k3"] * kc["k4"] * kc["k5"]
        if loading == "single" and near:
            if v["stiffened_flanges"] == "yes":
                factor, eq = k123 * (9.04 - h_t / 60.0) * (1.0 + 0.01 * s_t), "6.15a"
            elif s_t <= 60.0:
                factor, eq = k123 * (5.92 - h_t / 132.0) * (1.0 + 0.01 * s_t), "6.15b"
            else:
                factor, eq = k123 * (5.92 - h_t / 132.0) * (0.71 + 0.015 * s_t), "6.15c"
        elif loading == "single":
            if s_t <= 60.0:
                factor, eq = k345 * (14.7 - h_t / 49.5) * (1.0 + 0.007 * s_t), "6.15d"
            else:
                factor, eq = k345 * (14.7 - h_t / 49.5) * (0.75 + 0.011 * s_t), "6.15e"
        elif near:
            factor, eq = k123 * (6.66 - h_t / 64.0) * (1.0 + 0.01 * s_t), "6.15f"
        else:
            factor, eq = k345 * (21.0 - h_t / 16.3) * (1.0 + 0.0013 * s_t), "6.15g"
    out["near_free_end"] = 1.0 if near else 0.0
    return out, factor, eq


register(
    Calculation(
        id=CALC_ID,
        name="Web crippling of cold-formed sections (EN 1993-1-3 6.1.7)",
        version="1.1.0",
        summary=(
            "Local transverse resistance R_w,Rd of a single unstiffened web of a cold-formed section (channel, "
            "Z and similar single-web sections) under a local load or support reaction, by expressions (6.15a) to "
            "(6.15g) of EN 1993-1-3, or (6.16a) to (6.16d) when web rotation is prevented, as for back-to-back "
            "channels. Picks the expression from the load case, the distance to a free end and s_s/t. For "
            "sheeting, liner trays and hat sections with two or more webs it gives R_w,Rd per web by (6.18), and "
            "for webs with folded longitudinal stiffeners it applies the factor κ_a,s of (6.22)."
        ),
        keywords=(
            "EN 1993-1-3",
            "cold-formed",
            "web crippling",
            "local transverse force",
            "support reaction",
            "bearing",
            "Rw,Rd",
            "single web",
            "multiple webs",
            "sheeting",
            "trapezoidal sheeting",
            "liner tray",
            "stiffened web",
            "channel",
            "Z section",
            "Eurocode 3",
            "欧标",
            "冷弯型钢",
            "冷弯薄壁",
            "腹板局部承压",
            "腹板压屈",
            "支座反力",
            "压型钢板",
            "多腹板",
        ),
        inputs=(
            Param(
                "webs",
                "one: channel, Z or similar single-web section (6.1.7.2); two_or_more: sheeting, liner trays and "
                "hat sections (6.1.7.3).",
                kind="choice",
                choices=WEBS,
                default="one",
                default_reason="single-web purlins and studs are the most common case",
            ),
            Param(
                "basic_yield_strength",
                "Basic yield strength f_yb.",
                unit="MPa",
                symbol="f_yb",
                soft_min=200.0,
                soft_max=550.0,
                range_reason="Steels for cold-formed members in EN 1993-1-3 table 3.1 run from about 220 to 550 MPa.",
                **_POS,
            ),
            Param(
                "thickness",
                "Design core thickness t.",
                unit="mm",
                symbol="t",
                soft_min=0.45,
                soft_max=8.0,
                range_reason="The k6, k9 and k11 terms are written for thin cold-formed webs.",
                **_POS,
            ),
            Param("web_height", "Web height h_w between flange midlines.", unit="mm", symbol="h_w", **_POS),
            Param("inner_radius", "Internal radius r of the web-flange corners.", unit="mm", symbol="r", hard_min=0.0),
            Param(
                "web_angle",
                "Angle φ of the web relative to the flanges.",
                unit="deg",
                symbol="φ",
                default=90.0,
                default_reason="webs perpendicular to the flanges",
                hard_min=0.0,
                hard_max=90.0,
            ),
            Param(
                "bearing_length",
                "Nominal length of stiff bearing s_s; for two opposing forces the smaller one.",
                unit="mm",
                symbol="s_s",
                **_POS,
            ),
            Param(
                "end_distance",
                "Clear distance c from the bearing to the free end of the member.",
                unit="mm",
                symbol="c",
                hard_min=0.0,
            ),
            Param(
                "loading",
                "single: one local load or reaction; opposing: two opposing forces closer together than 1.5h_w. "
                "Single webs only.",
                kind="choice",
                choices=LOADINGS,
                default="single",
                default_reason="one local load or support reaction",
            ),
            Param(
                "stiffened_flanges",
                "yes when the loaded flange has an edge stiffener (lip). Only used in (6.15a) to (6.15c).",
                kind="choice",
                choices=YES_NO,
                default="yes",
                default_reason="lipped channels and Z sections are the usual case",
            ),
            Param(
                "rotation_restrained",
                "yes when web rotation is prevented by restraint or by the section shape, e.g. back-to-back "
                "channels (6.1.7.2(4)).",
                kind="choice",
                choices=YES_NO,
                default="no",
                default_reason="a single channel or Z section can rotate",
            ),
            Param(
                "category",
                "Two or more webs only. category_1: local load within 1.5h_w of the nearest support, or load or end "
                "reaction within 1.5h_w of a free end; category_2: farther than 1.5h_w, or an internal support "
                "(figure 6.9).",
                kind="choice",
                choices=CATEGORIES,
                required=False,
            ),
            Param(
                "profile",
                "Two or more webs only: sheeting profile, or liner tray or hat section (6.20a to d).",
                kind="choice",
                choices=PROFILES,
                required=False,
            ),
            Param(
                "shear_larger",
                "Category 2 only: the larger absolute shear force |V_Ed,1| on one side of the load or reaction.",
                unit="kN",
                symbol="V_Ed,1",
                required=False,
            ),
            Param(
                "shear_smaller",
                "Category 2 only: the smaller absolute shear force |V_Ed,2| on the other side.",
                unit="kN",
                symbol="V_Ed,2",
                required=False,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity E, used in (6.18).",
                unit="MPa",
                symbol="E",
                default=210000.0,
                default_reason="EN 1993-1-3 3.2.6",
                **_POS,
            ),
            Param(
                "fold_eccentricity_max",
                "Stiffened web only: larger eccentricity e_max of the folds from the web system line (figure 6.10).",
                unit="mm",
                symbol="e_max",
                required=False,
                **_POS,
            ),
            Param(
                "fold_eccentricity_min",
                "Stiffened web only: smaller eccentricity e_min of the folds.",
                unit="mm",
                symbol="e_min",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "developed_flange_width",
                "Stiffened web only: developed width b_d of the loaded flange.",
                unit="mm",
                symbol="b_d",
                required=False,
                **_POS,
            ),
            Param(
                "slant_height",
                "Stiffened web only: slant height s_p of the plane web element nearest the loaded flange.",
                unit="mm",
                symbol="s_p",
                required=False,
                **_POS,
            ),
            Param(
                "gamma_m1",
                "Partial factor γM1.",
                symbol="γ_M1",
                default=1.0,
                default_reason="value recommended in EN 1993-1-3 2(3)",
                hard_min=1.0,
                soft_max=1.25,
            ),
            Param(
                "design_force",
                "Design transverse force F_Ed (optional).",
                unit="kN",
                symbol="F_Ed",
                required=False,
                hard_min=0.0,
            ),
        ),  # fmt: skip
        outputs=(
            Output("web_resistance", "R_w,Rd of one web.", "kN", "R_w,Rd"),
            Output("utilization", "F_Ed/R_w,Rd.", "1"),
            Output("resistance_factor", "R_w,Rd·γM1/(t²·f_yb).", "1", intermediate=True),
            Output(
                "expression",
                "Expression used: 1 to 7 = (6.15a) to (6.15g), 8 to 11 = (6.16a) to (6.16d), 12 = (6.18).",
                "1",
                intermediate=True,
            ),
            Output("near_free_end", "1 when c ≤ 1.5h_w.", "1", intermediate=True),
            Output("k", "f_yb/228.", "1", "k", intermediate=True),
            Output("k1", "1.33 − 0.33k.", "1", "k_1", intermediate=True),
            Output("k2", "1.15 − 0.15r/t, 0.50 to 1.0.", "1", "k_2", intermediate=True),
            Output("k3", "0.7 + 0.3(φ/90)².", "1", "k_3", intermediate=True),
            Output("k4", "1.22 − 0.22k.", "1", "k_4", intermediate=True),
            Output("k5", "1.06 − 0.06r/t ≤ 1.0.", "1", "k_5", intermediate=True),
            Output("effective_bearing_length", "l_a of (6.19), two or more webs.", "mm", "l_a", intermediate=True),
            Output("alpha", "α of (6.20), two or more webs.", "1", "α", intermediate=True),
            Output("shear_ratio", "β_V, category 2.", "1", "β_V", intermediate=True),
            Output("stiffened_web_factor", "κ_a,s of (6.22).", "1", "κ_a,s", intermediate=True),
        ),  # fmt: skip
        formulas=(
            "k = f_yb/228; k1 = 1.33 − 0.33k; k2 = 1.15 − 0.15r/t (0.50 to 1.0)",
            "k3 = 0.7 + 0.3(φ/90)²; k4 = 1.22 − 0.22k; k5 = 1.06 − 0.06r/t ≤ 1.0",
            "(6.15a) R_w,Rd = k1k2k3[9.04 − (h_w/t)/60][1 + 0.01s_s/t]t²f_yb/γM1",
            "(6.15b) k1k2k3[5.92 − (h_w/t)/132][1 + 0.01s_s/t]t²f_yb/γM1",
            "(6.15c) k1k2k3[5.92 − (h_w/t)/132][0.71 + 0.015s_s/t]t²f_yb/γM1",
            "(6.15d) k3k4k5[14.7 − (h_w/t)/49.5][1 + 0.007s_s/t]t²f_yb/γM1",
            "(6.15e) k3k4k5[14.7 − (h_w/t)/49.5][0.75 + 0.011s_s/t]t²f_yb/γM1",
            "(6.15f) k1k2k3[6.66 − (h_w/t)/64][1 + 0.01s_s/t]t²f_yb/γM1",
            "(6.15g) k3k4k5[21.0 − (h_w/t)/16.3][1 + 0.0013s_s/t]t²f_yb/γM1",
            "(6.16a) R_w,Rd = k7[8.8 + 1.1√(s_s/t)]t²f_yb/γM1",
            "(6.16b) k5*k6[13.2 + 2.87√(s_s/t)]t²f_yb/γM1",
            "(6.16c) k10k11[8.8 + 1.1√(s_s/t)]t²f_yb/γM1",
            "(6.16d) k8k9[13.2 + 2.87√(s_s/t)]t²f_yb/γM1",
            "k5* = 1.49 − 0.53k ≥ 0.6; k6 = 0.88 − 0.12t/1.9; k9 = 0.82 + 0.15t/1.9",
            "k7 = 1 + h_w/(750t) (s_s/t < 150), 1.20 otherwise",
            "k8 = 1/k (s_s/t < 66.5), (1.10 − h_w/(665t))/k otherwise",
            "k10 = (0.98 − h_w/(865t))/k; k11 = 0.64 + 0.31t/1.9",
            "(6.18) R_w,Rd = α t² √(f_yb E)(1 − 0.1√(r/t))[0.5 + √(0.02l_a/t)]",
            "    × [2.4 + (φ/90)²]/γM1 per web",
            "l_a = 10 mm (category 1); l_a ≤ 200 mm",
            "Category 2: l_a = s_s (β_V ≤ 0.2), 10 mm (β_V ≥ 0.3), linear between",
            "β_V = (|V_Ed,1| − |V_Ed,2|)/(|V_Ed,1| + |V_Ed,2|)",
            "α = 0.075, 0.057 (cat. 1); 0.15, 0.115 (cat. 2) for sheeting, liner trays",
            "(6.22) κ_a,s = 1.45 − 0.05e_max/t ≤ 0.95 + 35000t²e_min/(b_d²s_p)",
        ),
        assumptions=(
            "t in the k6, k9 and k11 terms is in millimetres, as in the code.",
            "At s_s/t = 150 exactly k7 = 1.20 is taken; the code leaves that point open.",
            "For two or more webs l_a, s_s and t are in millimetres, as in (6.18) and (6.19).",
        ),
        limitations=(
            "When the support is a cold-formed section with one web or a round tube, s_s = 10 mm is to be used "
            "(6.1.7.3(3)); this is left to the user.",
            "A cleat that prevents web distortion and carries the load removes the need for this check (6.1.7.1(3)).",
        ),
        sources=(EN_1993_1_3,),
        related=("mechanical/G-7007", "mechanical/G-7009"),
        formula=_formula,
    )
)

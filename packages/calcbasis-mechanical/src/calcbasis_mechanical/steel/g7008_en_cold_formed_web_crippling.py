"""mechanical/G-7008 — local transverse resistance of a single unstiffened web, EN 1993-1-3 6.1.7.2."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7008"
LOADINGS = ("single", "opposing")
YES_NO = ("no", "yes")
EXPRESSIONS = ("6.15a", "6.15b", "6.15c", "6.15d", "6.15e", "6.15f", "6.15g", "6.16a", "6.16b", "6.16c", "6.16d")
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN_1993_1_3 = Source(
    title="EN 1993-1-3, Eurocode 3: Design of steel structures — Part 1-3: Supplementary rules for cold-formed "
    "members and sheeting",
    publisher="CEN",
    license_status="method_cited",
    section="6.1.7.2, expressions (6.14a) to (6.16d) and figure 6.7 (2006 edition with AC:2009)",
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
    "k11 = 0.64 + 0.31t/1.9. Recommended γM1 = 1.00. Method cited; text not reproduced. Checked against a "
    "public copy of EN 1993-1-3:2006 (PDF pages 10, 49 to 53) on 2026-12-20.",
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


def _formula(v, ctx):
    t, hw, r, phi, ss, c = (
        v["thickness"],
        v["web_height"],
        v["inner_radius"],
        v["web_angle"],
        v["bearing_length"],
        v["end_distance"],
    )
    fyb, g1 = v["basic_yield_strength"], v["gamma_m1"]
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
    base = t**2 * fyb / g1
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
    if factor <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: expression ({eq}) gives no positive resistance. "
            "No result is returned.",
            hint="Check f_yb, h_w/t and the bearing length.",
        )
    rw = factor * base / 1000.0
    out.update({"web_resistance": rw, "resistance_factor": factor, "near_free_end": 1.0 if near else 0.0})
    out["expression"] = float(EXPRESSIONS.index(eq) + 1)
    if v["design_force"] is not None:
        out["utilization"] = v["design_force"] / rw
        if out["utilization"] > 1.0:
            ctx.warn("web_crippling_fails", "F_Ed exceeds R_w,Rd (6.13).")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Web crippling of cold-formed sections with a single web (EN 1993-1-3 6.1.7.2)",
        version="1.0.0",
        summary=(
            "Local transverse resistance R_w,Rd of a single unstiffened web of a cold-formed section (channel, "
            "Z and similar single-web sections) under a local load or support reaction, by expressions (6.15a) to "
            "(6.15g) of EN 1993-1-3, or (6.16a) to (6.16d) when web rotation is prevented, as for back-to-back "
            "channels. Picks the expression from the load case, the distance to a free end and s_s/t."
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
            "channel",
            "Z section",
            "Eurocode 3",
            "欧标",
            "冷弯型钢",
            "冷弯薄壁",
            "腹板局部承压",
            "腹板压屈",
            "支座反力",
        ),
        inputs=(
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
                "single: one local load or reaction; opposing: two opposing forces closer together than 1.5h_w.",
                kind="choice",
                choices=LOADINGS,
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
                "Expression used: 1 to 7 = (6.15a) to (6.15g), 8 to 11 = (6.16a) to (6.16d).",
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
        ),
        assumptions=(
            "t in the k6, k9 and k11 terms is in millimetres, as in the code.",
            "At s_s/t = 150 exactly k7 = 1.20 is taken; the code leaves that point open.",
        ),
        limitations=(
            "Sections with two or more webs (6.1.7.3) and stiffened webs (6.1.7.4) are not covered.",
            "A cleat that prevents web distortion and carries the load removes the need for this check (6.1.7.1(3)).",
        ),
        sources=(EN_1993_1_3,),
        related=("mechanical/G-7007", "mechanical/G-7009"),
        formula=_formula,
    )
)

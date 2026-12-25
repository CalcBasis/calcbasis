"""mechanical/G-7743 — concentrated force on a stainless steel I-shape, AISC 370-25 section J11."""

from __future__ import annotations

from math import sqrt

from calcbasis import CalcError, Calculation, Output, Param, Source, register

MODULUS = {"austenitic": 193000.0, "duplex": 200000.0}


CALC_ID = "mechanical/G-7743"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    modulus, fyf, fyw = (
        MODULUS[v["alloy_family"]],
        v["flange_yield_strength"],
        v["web_yield_strength"] or v["flange_yield_strength"],
    )
    depth, tf, tw = v["depth"], v["flange_thickness"], v["web_thickness"]
    if 2.0 * tf >= depth:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the flanges fill the depth. No result is returned.",
            hint="Check the depth and the flange thickness.",
        )
    root = tf if v["fillet_distance"] is None else v["fillet_distance"]
    clear = depth - 2.0 * root
    if root < tf or clear <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the distance k does not fit the section. No result is returned.",
            hint="k runs from the outer face of the flange to the web toe of the fillet.",
        )
    away, bearing = v["end_distance"], v["bearing_length"]
    inner = away is None
    checks = {}
    if v["force_type"] == "tension":
        if v["load_width"] is None or v["load_width"] >= 0.15 * v["flange_width"]:
            bend = 6.25 * fyf * tf**2 / 1e3
            checks["flange_bending"] = (bend if inner or away >= 10.0 * tf else 0.5 * bend, 0.90, 1.67)
    checks["web_yielding"] = (fyw * tw * ((5.0 if inner or away > depth else 2.5) * root + bearing) / 1e3, 1.0, 1.5)
    if v["force_type"] != "tension":
        slender = (tw / tf) ** 1.5
        common = tw**2 * sqrt(modulus * fyw * tf / tw) / 1e3
        if inner or away >= depth / 2.0:
            crippling = 0.80 * (1.0 + 3.0 * bearing / depth * slender) * common
        elif bearing / depth <= 0.2:
            crippling = 0.40 * (1.0 + 3.0 * bearing / depth * slender) * common
        else:
            crippling = 0.40 * (1.0 + (4.0 * bearing / depth - 0.2) * slender) * common
        checks["web_crippling"] = (crippling, 0.75, 2.0)
    if v["force_type"] == "compression_pair":
        buckling = 24.0 * tw**3 * sqrt(modulus * fyw) / clear / 1e3
        checks["web_buckling"] = (buckling if inner or away >= depth / 2.0 else 0.5 * buckling, 0.90, 1.67)
    if v["force_type"] == "compression" and v["lateral_length"] is not None:
        ratio = clear / tw / (v["lateral_length"] / v["flange_width"])
        held = v["flange_rotation"] == "restrained"
        out_ratio = ratio
        if ratio <= (2.3 if held else 1.7):
            constant = 3.3e6 if v["yielded"] == "yes" else 6.6e6
            sway = constant * tw**3 * tf / clear**2 * ((1.0 if held else 0.0) + 0.4 * ratio**3) / 1e3
            checks["web_sidesway"] = (sway, 0.85, 1.76)
    else:
        out_ratio = None
    out = {name: phi * value for name, (value, phi, _) in checks.items()}
    out["design_strength"] = min(out.values())
    out["allowable_strength"] = min(value / omega for value, _, omega in checks.values())
    if out_ratio is not None:
        out["sidesway_ratio"] = out_ratio
    if v["force"] is not None:
        out["use"] = v["force"] / out["design_strength"]
        out["stiffener_force"] = max(v["force"] - out["design_strength"], 0.0)
        if out["use"] > 1.0:
            ctx.warn(
                "stiffener_needed",
                "The force is above the strength of the flange or web. Add stiffeners or a doubler plate for the rest.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Concentrated force on a stainless steel beam or column (AISC 370-25)",
        version="1.0.0",
        summary="Strength of the flange and web of a stainless steel I-shape, channel or box under a concentrated force: flange bending, web yielding, crippling, sidesway buckling and compression buckling, ANSI/AISC 370-25 section J11.",
        keywords=(
            "AISC 370",
            "stainless steel connection",
            "不锈钢连接 美标",
            "stainless web crippling",
            "stainless web local yielding",
            "stainless flange local bending",
            "stainless bearing stiffener need",
            "stainless concentrated force",
            "AISC 370 J11",
            "stainless web sidesway buckling",
            "不锈钢 集中力 腹板",
            "不锈钢梁 腹板压皱",
            "不锈钢 加劲肋 是否需要",
        ),
        inputs=(
            Param(
                "alloy_family",
                "Family of the stainless steel. It sets the modulus of elasticity: 193,000 MPa for austenitic and 200,000 MPa for duplex steel.",
                kind="choice",
                choices=("austenitic", "duplex"),
            ),
            Param(
                "force_type",
                "tension: tensile force on the flange. compression: compressive force on one flange. compression_pair: compressive forces on both flanges at the same place.",
                kind="choice",
                choices=("tension", "compression", "compression_pair"),
            ),
            Param(
                "flange_yield_strength",
                "Specified minimum yield stress of the flange.",
                unit="MPa",
                symbol="F_yf",
                **_POS,
            ),
            Param(
                "web_yield_strength",
                "Specified minimum yield stress of the web, if it is different.",
                unit="MPa",
                symbol="F_yw",
                required=False,
                **_POS,
            ),
            Param("depth", "Depth of the member.", unit="mm", symbol="d", **_POS),
            Param("flange_width", "Width of the flange.", unit="mm", symbol="b_f", **_POS),
            Param("flange_thickness", "Design thickness of the flange.", unit="mm", symbol="t_f", **_POS),
            Param("web_thickness", "Design thickness of the web.", unit="mm", symbol="t_w", **_POS),
            Param(
                "fillet_distance",
                "Distance from the outer face of the flange to the web toe of the fillet. Leave out for a welded section: the flange thickness.",
                unit="mm",
                symbol="k",
                required=False,
                **_POS,
            ),
            Param("bearing_length", "Length of the bearing along the member.", unit="mm", symbol="l_b", **_POS),
            Param(
                "end_distance",
                "Distance from the force to the end of the member. Leave out for a force far from the end.",
                unit="mm",
                symbol="x",
                required=False,
                **_POS,
            ),
            Param(
                "load_width",
                "Tension: length of the load across the flange. Below 0.15 b_f the bending of the flange is not checked.",
                unit="mm",
                symbol="l_f",
                required=False,
                **_POS,
            ),
            Param(
                "lateral_length",
                "Largest unbraced length of either flange at the load. Enter it when the loaded flange can move sideways relative to the other.",
                unit="mm",
                symbol="L_b",
                required=False,
                **_POS,
            ),
            Param(
                "flange_rotation",
                "For sidesway buckling: is the loaded flange restrained against rotation?",
                kind="choice",
                choices=("not_restrained", "restrained"),
                default="not_restrained",
                default_reason="Safe.",
            ),
            Param(
                "yielded",
                "For sidesway buckling. yes: the moment at the load reaches the yield moment (with 1.5 M_a for ASD).",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="Elastic beam.",
            ),
            Param("force", "Factored force (LRFD).", unit="kN", symbol="R_u", required=False, hard_min=0.0),
        ),
        outputs=(
            Output("design_strength", "Least design strength, LRFD.", "kN", "φ·R_n"),
            Output("allowable_strength", "Least allowable strength, ASD.", "kN", "R_n/Ω"),
            Output("use", "Force over design strength.", "1", "U"),
            Output("stiffener_force", "Force left for stiffeners or a doubler plate.", "kN", "R_st"),
            Output("flange_bending", "Design strength for bending of the flange.", "kN", "R_fb"),
            Output("web_yielding", "Design strength for yielding of the web.", "kN", "R_wy"),
            Output("web_crippling", "Design strength for crippling of the web.", "kN", "R_wc"),
            Output("web_buckling", "Design strength for buckling of the web between two forces.", "kN", "R_wb"),
            Output("web_sidesway", "Design strength for sidesway buckling of the web.", "kN", "R_ws"),
            Output(
                "sidesway_ratio",
                "Ratio (h/t_w)/(L_b/b_f). Above 2.3 (restrained) or 1.7 sidesway buckling does not count.",
                "1",
                "q_s",
                intermediate=True,
            ),
        ),
        formulas=(
            "R_fb = 0.90·6.25·F_yf·t_f² (half for x < 10·t_f), Ω = 1.67",
            "R_wy = 1.00·F_yw·t_w·(5·k + l_b), 2.5·k for x ≤ d, Ω = 1.50",
            "c = t_w²·√(E·F_yw·t_f/t_w), r = (t_w/t_f)^1.5",
            "x ≥ d/2: R_wc = 0.75·0.80·(1 + 3·(l_b/d)·r)·c, Ω = 2.00",
            "x < d/2, l_b/d ≤ 0.2: R_wc = 0.75·0.40·(1 + 3·(l_b/d)·r)·c",
            "x < d/2, l_b/d > 0.2: R_wc = 0.75·0.40·(1 + (4·l_b/d − 0.2)·r)·c",
            "R_wb = 0.90·24·t_w³·√(E·F_yw)/h (half for x < d/2), Ω = 1.67, h = d − 2·k",
            "q_s = (h/t_w)/(L_b/b_f), C_r = 6.6·10⁶ MPa (3.3·10⁶ when yielded)",
            "restrained, q_s ≤ 2.3: R_ws = 0.85·C_r·t_w³·t_f/h²·(1 + 0.4·q_s³), Ω = 1.76",
            "not restrained, q_s ≤ 1.7: R_ws = 0.85·C_r·t_w³·t_f/h²·0.4·q_s³",
            "R_st = R_u − φ·R_n ≥ 0",
        ),
        assumptions=("The force acts at right angles to the flange, in the plane of the web.",),
        limitations=(
            "The strengths are for one web. For a box section enter one web and half of the force.",
            "The panel zone of a moment joint has its own check, see mechanical/G-7745.",
            "Beam ends without a frame need full-depth stiffeners in any case.",
            "Stiffeners and their welds need their own design.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="ANSI/AISC 370-25, Specification for Structural Stainless Steel Buildings, December 8, 2025",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Sections J11.1 to J11.5, equations J11-1 to J11-8",
                note="Concentrated forces on flanges and webs. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
        ),
        related=(
            "mechanical/G-7745",
            "mechanical/G-7744",
            "mechanical/G-7722",
            "mechanical/G-7736",
        ),
        formula=_formula,
    )
)

"""mechanical/G-7651 — first sizes and proportion limits of a bridge girder, after the FHWA superstructure manual 2.3.2.6.3, 6.3.3 and 6.3.4."""

from __future__ import annotations

from math import sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7651"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

# least depth over span: girder alone and girder with deck
_STRAIGHT = {"simple": (0.033, 0.040), "end": (0.027, 0.032), "interior": (0.027, 0.032)}
_GRADE_50 = 50.0 * 6.894757293168361  # MPa
_ARC = {"simple": 1.0, "end": 0.9, "interior": 0.8}


def _formula(v, ctx):
    span = v["span"] * 1000.0
    out = {}
    if v["curved"] == "yes":
        stronger = sqrt(max(1.0, v["tension_yield"] / _GRADE_50))
        out["least_depth"] = 0.04 * _ARC[v["position"]] * span * stronger
    else:
        girder, overall = _STRAIGHT[v["position"]]
        out["least_depth"] = girder * span
        out["least_overall_depth"] = overall * span
    depth = v["web_depth"] if v["web_depth"] is not None else out["least_depth"]
    if v["web_slope"] is not None:
        depth *= sqrt(1.0 + 1.0 / v["web_slope"] ** 2)
        if v["web_slope"] < 4.0:
            ctx.warn(
                "flat_web",
                "The web is flatter than 4 to 1. Then the top flanges bend sideways and the distribution factor does not apply.",
            )
    slim = 300.0 if v["longitudinal_stiffener"] == "yes" else 150.0
    out["depth_along_web"] = depth
    out["least_web_thickness"] = depth / slim
    out["least_flange_width"] = max(depth / 6.0, 304.8)
    if v["piece_length"] is not None:
        out["least_compression_width"] = max(out["least_flange_width"], v["piece_length"] * 1000.0 / 85.0)
    web = v["web_thickness"]
    if web is not None:
        out["least_flange_thickness"] = max(1.1 * web, 19.05)
        out["web_ratio"] = depth / web / slim
        if web < 12.7 * (1.0 - 1e-9):
            ctx.warn("thin_web", "Fabricators prefer webs of 12.7 mm (1/2 in) or more.")
    uses = [out["web_ratio"]] if web is not None else []
    lateral = {}
    for name in ("compression", "tension"):
        width, thick = v[f"{name}_width"], v[f"{name}_thickness"]
        if (width is None) != (thick is None):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the {name} flange needs width and thickness. No result is returned.",
                hint=f"Enter {name}_width and {name}_thickness, or leave out both.",
            )
        if width is None:
            continue
        least = out["least_flange_width"]
        if name == "compression":
            least = out.get("least_compression_width", least)
        parts = [least / width, width / thick / 24.0]
        if web is not None:
            parts.append(out["least_flange_thickness"] / thick)
        out[f"{name}_ratio"] = max(parts)
        uses.append(max(parts))
        lateral[name] = thick * width**3
    if len(lateral) == 2:
        out["inertia_ratio"] = lateral["compression"] / lateral["tension"]
        uses.append(max(out["inertia_ratio"], 1.0 / out["inertia_ratio"]) / 10.0)
    if v["web_depth"] is not None:
        out["depth_ratio"] = out["least_depth"] / v["web_depth"]
        if out["depth_ratio"] > 1.0 + 1e-9:
            ctx.warn(
                "shallow_girder", "The web is below the suggested depth. This is allowed, but check the deflection."
            )
    if uses and max(uses) > 1.0 + 1e-9:
        ctx.warn("proportions", "At least one plate is outside the limits. See the ratios above 1.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="First sizes of a steel bridge girder: least depth, web and flange proportions (AASHTO LRFD)",
        version="1.0.0",
        summary="Suggested least depth of straight and curved plate or tub girders from the span, with the least web thickness, flange width and flange thickness, and a check of chosen plates against the proportion limits.",
        keywords=(
            "span-to-depth ratio steel bridge girder least depth",
            "preliminary sizing plate girder bridge flange width D/6",
            "web slenderness limit D/tw 150 bridge",
            "curved girder least depth L/25",
            "钢桥 主梁 高跨比 初选尺寸",
            "钢板梁 翼缘宽度 腹板厚度 初步 桥梁",
            "曲线钢桥 最小梁高",
        ),
        inputs=(
            Param(
                "span",
                "Span between bearings. On a curve, take the arc length of the outer girder.",
                unit="m",
                symbol="L",
                **_POS,
            ),
            Param(
                "position",
                "Simple span, or end or interior span of a continuous girder.",
                kind="choice",
                choices=("simple", "end", "interior"),
            ),
            Param(
                "curved",
                "Whether the girder is curved in plan.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="Straight bridge.",
            ),
            Param(
                "tension_yield",
                "Yield strength of the bottom flange in the span. Used for curved girders.",
                unit="MPa",
                symbol="F_yt",
                default=344.7,
                default_reason="Grade 50 steel, 50 ksi.",
                **_POS,
            ),
            Param(
                "web_depth",
                "Chosen web depth, vertical. If it is left out, the suggested least depth is used.",
                unit="mm",
                symbol="D",
                required=False,
                **_POS,
            ),
            Param(
                "web_slope",
                "Slope of the inclined webs of a tub, vertical for 1 horizontal.",
                unit="1",
                symbol="s_w",
                required=False,
                **_POS,
            ),
            Param("web_thickness", "Chosen web thickness.", unit="mm", symbol="t_w", required=False, **_POS),
            Param(
                "longitudinal_stiffener",
                "Whether the web has a longitudinal stiffener.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="Usual web.",
            ),
            Param(
                "compression_width", "Width of the compression flange.", unit="mm", symbol="b_c", required=False, **_POS
            ),
            Param(
                "compression_thickness",
                "Thickness of the compression flange.",
                unit="mm",
                symbol="t_c",
                required=False,
                **_POS,
            ),
            Param("tension_width", "Width of the tension flange.", unit="mm", symbol="b_t", required=False, **_POS),
            Param(
                "tension_thickness", "Thickness of the tension flange.", unit="mm", symbol="t_t", required=False, **_POS
            ),
            Param(
                "piece_length", "Length of the longest shipping piece.", unit="m", symbol="L_p", required=False, **_POS
            ),
        ),
        outputs=(
            Output("least_depth", "Suggested least depth of the steel girder.", "mm", "D_min"),
            Output("least_overall_depth", "Suggested least depth with the deck, for straight girders.", "mm", "h_min"),
            Output("least_web_thickness", "Least web thickness.", "mm", "t_w,min"),
            Output("least_flange_width", "Least flange width.", "mm", "b_min"),
            Output(
                "least_compression_width", "Least compression flange width with the rule for handling.", "mm", "b_c,min"
            ),
            Output("least_flange_thickness", "Least flange thickness for the chosen web.", "mm", "t_f,min"),
            Output("depth_ratio", "Suggested least depth over the chosen depth.", "1", "η_D"),
            Output("web_ratio", "Web slenderness over its limit.", "1", "η_w"),
            Output("compression_ratio", "Compression flange: largest ratio to its limits.", "1", "η_c"),
            Output("tension_ratio", "Tension flange: largest ratio to its limits.", "1", "η_t"),
            Output(
                "inertia_ratio",
                "Lateral inertia of the compression flange over that of the tension flange.",
                "1",
                "r_I",
            ),
            Output("depth_along_web", "Depth along the web used for the limits.", "mm", "D_w", intermediate=True),
        ),
        formulas=(
            "Straight: D_min = 0.033·L simple, 0.027·L continuous",
            "Straight with deck: h_min = 0.040·L simple, 0.032·L continuous",
            "Curved: D_min = 0.04·L_as·√(F_yt/345) with F_yt ≥ 345 MPa",
            "L_as = L simple, 0.9·L end span, 0.8·L interior span",
            "D_w/t_w ≤ 150, or 300 with a longitudinal stiffener",
            "b_f ≥ D_w/6 and 305 mm (12 in), b_c ≥ L_p/85",
            "b_f/(2·t_f) ≤ 12, t_f ≥ 1.1·t_w and 19 mm (3/4 in)",
            "0.1 ≤ I_yc/I_yt ≤ 10, I_y = t_f·b_f³/12",
        ),
        assumptions=("The depth rule is applied to the web depth, as the manual suggests.",),
        limitations=(
            "These are starting values, not a strength check. The best depth is often larger than the least depth.",
            "The depth ratios, the 12 in width, the 3/4 in thickness and L_p/85 are advice. The other limits are rules.",
            "For a haunched girder, apply the least depth at a tenth of the span from the bearing.",
            "The rule L_p/85 is not needed for the top flanges of a tub with full lateral bracing. The bottom flange of a tub has other limits.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(
            fhwa(
                "superstructures",
                "2.3.2.6.3, 6.3.3.1, 6.3.4.3, 6.3.4.4 and 6.3.5 (pages 2.16, 6.114, 6.148 and 6.172)",
                "",
            ),
        ),
        related=(
            "mechanical/G-7644",
            "mechanical/G-7622",
        ),
        formula=_formula,
    )
)

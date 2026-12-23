"""mechanical/G-7716 — skin plate and intercostals of a steel water gate, after EM 1110-2-2105."""

from __future__ import annotations

from math import sqrt

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7716"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

ROOT_KSI = 6.894757293168**0.5  # turns a limit written for ksi into one for MPa


def _formula(v, ctx):
    clear, spacing, t = v["clear_height"], v["spacing"], v["plate_thickness"]
    if v["girder_spacing"] < clear:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the girder spacing is smaller than the clear height. No result is returned.",
            hint="The clear height runs between the girder flanges, the girder spacing between the girder webs.",
        )
    load = (v["load_factor"] * v["pressure"] + v["added_pressure"]) / 1e3
    service = v["pressure"] / 1e3
    limit = v["reliability_factor"] * v["resistance_factor"] * v["yield_strength"]
    short, ratio = min(clear, spacing), min(clear, spacing) / max(clear, spacing)
    needed = short * sqrt(0.5 * load / (limit * (1.0 + 0.623 * ratio**6)))
    bend = 0.0284 * service * short**4 / (v["elastic_modulus"] * t**3 * (1.0 + 1.056 * ratio**5))
    # Load of the intercostal: it grows from zero at the girder flange to its full width
    ramp = min(spacing, clear) / 2.0
    peak = 2.0 * ramp * load
    flat = clear / 2.0 - ramp
    reaction = peak * (ramp / 2.0 + flat)
    moment = reaction * v["girder_spacing"] / 2.0 - peak * ramp / 2.0 * (flat + ramp / 3.0) - peak * flat**2 / 2.0
    out = {
        "factored_pressure": load * 1e3,
        "needed_thickness": needed,
        "plate_use": (needed / t) ** 2,
        "plate_deflection": bend,
        "deflection_use": bend / (0.4 * t),
        "intercostal_moment": moment / 1e6,
        "intercostal_reaction": reaction / 1e3,
    }
    if (v["stem_depth"] is None) != (v["stem_thickness"] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the intercostal needs both sizes. No result is returned.",
            hint="Enter the depth and the thickness of the flat bar, or neither.",
        )
    if v["stem_depth"] is not None:
        depth, web = v["stem_depth"], v["stem_thickness"]
        root = ROOT_KSI / sqrt(v["yield_strength"])
        width = min(spacing, 2.0 * t * 95.0 * root)
        stem, plate = depth * web, width * t
        centre = (stem * depth / 2.0 + plate * (depth + t / 2.0)) / (stem + plate)
        inertia = web * depth**3 / 12.0 + stem * (centre - depth / 2.0) ** 2
        inertia += width * t**3 / 12.0 + plate * (depth + t / 2.0 - centre) ** 2
        modulus = inertia / max(centre, depth + t - centre)
        out["effective_width"], out["section_modulus"] = width, modulus
        out["intercostal_strength"] = limit * modulus / 1e6
        out["intercostal_use"] = out["intercostal_moment"] / out["intercostal_strength"]
        if depth / web > 127.0 * root:
            ctx.warn("slender_stem", "The flat bar is too slender for its yield moment. Take a thicker bar.")
        if out["intercostal_use"] > 1.0:
            ctx.warn("intercostal_too_weak", "The intercostal is too weak. Take a deeper bar or a closer spacing.")
    if needed > t:
        ctx.warn("plate_too_thin", "The skin plate is too thin. Take a thicker plate or a closer spacing.")
    if out["deflection_use"] > 1.0:
        ctx.warn(
            "plate_too_soft", "The plate bends more than 0.4 of its thickness, so the small deflection formula ends."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Skin plate and intercostals of a steel water gate: thickness, deflection and bending, EM 1110-2-2105",
        version="1.0.0",
        summary="Skin plate of a miter gate, bulkhead or flood closure gate under water pressure as a fixed panel, and the vertical ribs behind it with their trapezoidal load and the plate that works with them.",
        keywords=(
            "water gate skin plate thickness",
            "miter gate intercostal design",
            "EM 1110-2-2105 skin plate",
            "stoplog bulkhead skin plate",
            "水工 钢闸门 面板 厚度",
            "闸门 竖向次梁 弯矩",
            "平板闸门 面板 计算",
            "flood closure gate plate",
        ),
        inputs=(
            Param(
                "pressure",
                "Water pressure at the middle of the panel, without a factor.",
                unit="kPa",
                symbol="p",
                **_POS,
            ),
            Param(
                "load_factor",
                "Load factor of this pressure.",
                unit="1",
                symbol="γ",
                default=1.4,
                default_reason="Combination B-1 of the manual.",
                **_POS,
            ),
            Param(
                "added_pressure",
                "Pressure of waves and lock filling, with its factor.",
                unit="kPa",
                symbol="p_t",
                default=0.0,
                default_reason="Not entered. The manual uses 0.38 m of water for lock gates.",
                hard_min=0.0,
            ),
            Param(
                "clear_height", "Clear height of the panel between the girder flanges.", unit="mm", symbol="S", **_POS
            ),
            Param("spacing", "Spacing of the intercostals.", unit="mm", symbol="s", **_POS),
            Param(
                "girder_spacing",
                "Distance between the girder webs, the span of the intercostals.",
                unit="mm",
                symbol="G",
                **_POS,
            ),
            Param("plate_thickness", "Thickness of the skin plate.", unit="mm", symbol="t", **_POS),
            Param(
                "stem_depth",
                "Depth of a flat bar intercostal, without the plate.",
                unit="mm",
                symbol="h",
                required=False,
                **_POS,
            ),
            Param("stem_thickness", "Thickness of this flat bar.", unit="mm", symbol="t_s", required=False, **_POS),
            Param("yield_strength", "Yield strength.", unit="MPa", symbol="f_y", **_POS),
            Param(
                "reliability_factor",
                "Reliability factor: 0.9, or 0.85 for gates that stay under water or stand in salt water, 1.0 for flood closure gates.",
                unit="1",
                symbol="α",
                default=0.9,
                default_reason="Common value of the manual.",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "resistance_factor",
                "Resistance factor for bending.",
                unit="1",
                symbol="φ",
                default=0.9,
                default_reason="Value of the manual.",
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
            Output("needed_thickness", "Least thickness of the skin plate.", "mm", "t_n"),
            Output("plate_use", "Bending stress of the plate over the limit.", "1", "η_p"),
            Output("plate_deflection", "Deflection of the plate under the pressure without a factor.", "mm", "δ"),
            Output("deflection_use", "Deflection over 0.4 of the thickness.", "1", "η_d"),
            Output("intercostal_moment", "Bending moment of an intercostal with hinged ends.", "kN*m", "M_i"),
            Output("intercostal_reaction", "End force of an intercostal.", "kN", "V_i"),
            Output("intercostal_strength", "Bending strength of the intercostal.", "kN*m", "M_r"),
            Output("intercostal_use", "Moment over the strength.", "1", "η_i"),
            Output("factored_pressure", "Pressure with its factors.", "kPa", "p_u", intermediate=True),
            Output(
                "effective_width", "Width of plate that works with the intercostal.", "mm", "b_e", intermediate=True
            ),
            Output(
                "section_modulus",
                "Smaller section modulus of the intercostal with its plate.",
                "mm^3",
                "W",
                intermediate=True,
            ),
        ),
        formulas=(
            "p_u = γ·p + p_t; σ_L = α·φ·f_y",
            "b = min(S, s); a = max(S, s)",
            "t_n = b·√(0.5·p_u/(σ_L·(1 + 0.623·(b/a)^6))); η_p = (t_n/t)²",
            "δ = 0.0284·p·b⁴/(E·t³·(1 + 1.056·(b/a)^5)); η_d = δ/(0.4·t)",
            "c = b/2; q = 2·c·p_u; f = S/2 − c; V_i = q·(c/2 + f)",
            "M_i = V_i·G/2 − q·c/2·(f + c/3) − q·f²/2",
            "b_e = min(s, 2·t·95/√f_y), f_y in ksi",
            "M_r = α·φ·f_y·W; η_i = M_i/M_r",
        ),
        assumptions=(
            "The plate panel is fixed on all four sides and loaded evenly.",
            "The water load runs to the nearest edge at 45 degrees, so the intercostal gets a trapezoid or a triangle.",
            "The girder flanges carry the strip of load over them straight to the girder.",
        ),
        limitations=(
            "Fatigue is not checked. The manual limits the stress range of lock gates, which are filled and emptied many times.",
            "The two correction terms with powers of b/a are hard to read in the open copy. They were confirmed with three numbers of the worked example.",
            "Barge impact, ice and corrosion loss need their own check.",
            "The bar is taken as noncompact and works up to first yield.",
            "Early design aid. The gate also needs its hinges, seals, fatigue details and operating loads checked by its designer.",
        ),
        sources=(
            Source(
                title="EM 1110-2-2105, Design of Hydraulic Steel Structures, with Change 1",
                publisher="US Army Corps of Engineers, 1993",
                url="https://apps.dtic.mil/sti/pdfs/ADA402910.pdf",
                license_status="public_domain",
                section="Appendix B, paragraphs B-2, B-4 and B-7, equation B-5, pages B-4 and B-11 to B-13; Appendix H, pages H-1 and H-2",
                note="Approved for public release. The moment of the intercostal follows from statics and matches the worked example.",
            ),
        ),
        related=(
            "mechanical/G-7717",
            "mechanical/G-7634",
        ),
        formula=_formula,
    )
)

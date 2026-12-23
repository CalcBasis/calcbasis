"""mechanical/G-7693 — bracing distance and plate thickness for steel beams under blast, after UFC 3-340-02, Sections 5-24 and 5-26."""

from __future__ import annotations

from math import sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._blast import average_factor, blast_manual

CALC_ID = "mechanical/G-7693"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

KSI = 6.894757293168361  # MPa
# Greatest half width over thickness of a rolled flange, by yield strength in ksi (Section 5-24)
_FLANGE = ((36.0, 8.5), (42.0, 8.0), (45.0, 7.4), (50.0, 7.0), (55.0, 6.6), (60.0, 6.3), (65.0, 6.0))


def _flange_limit(strength: float) -> float:
    if strength <= _FLANGE[0][0]:
        return _FLANGE[0][1]
    for (low, first), (high, second) in zip(_FLANGE, _FLANGE[1:], strict=False):
        if strength <= high:
            return first + (second - first) * (strength - low) / (high - low)
    raise CalcError(
        "out_of_scope",
        f"{CALC_ID}: the yield strength is above 65 ksi (448 MPa). No result is returned.",
        hint="The manual gives flange limits for plastic design only up to this strength.",
    )


def _formula(v, ctx):
    static = v["yield_strength"] / KSI
    dynamic = static * v["dynamic_factor"] * average_factor(v["yield_strength"], v["average_strength_factor"])
    ductility, between = v["ductility"], v["brace_spacing"]
    flange_limit = _flange_limit(round(static, 2))
    share = v["axial_ratio"]
    web_limit = 412.0 / sqrt(static) * (1.0 - 1.4 * share) if share <= 0.27 else 257.0 / sqrt(static)
    out = {
        "flange_ratio": v["flange_width"] / (2.0 * v["flange_thickness"]),
        "flange_limit": flange_limit,
        "web_ratio": v["depth"] / v["web_thickness"],
        "web_limit": web_limit,
    }
    third = v["bending_coefficient"]
    if ductility <= 3.0 or v["rebound_stress"] is not None:
        if v["flange_radius"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: this case needs the radius of gyration of the compression flange. No result is returned.",
                hint="Take the flange with one third of the compressed web, about the axis in the plane of the web.",
            )
        elastic = v["flange_radius"] * sqrt(102.0e3 * third / dynamic)
    if ductility <= 3.0:
        allowed = elastic
    else:
        base = 1375.0 / dynamic + (25.0 if v["moment_ratio"] > -0.5 else 0.0)
        correction = 0.86 + 0.0974 * ductility
        allowed = base * v["weak_radius"] / correction
        out["length_correction"] = correction
    out |= {
        "greatest_spacing": allowed,
        "bracing_use": between / allowed,
        "flange_use": out["flange_ratio"] / flange_limit,
        "web_use": out["web_ratio"] / web_limit,
    }
    if v["rebound_stress"] is not None:
        term = dynamic * (between / v["flange_radius"]) ** 2 / (1530.0e3 * third)
        stress = max(0.0, min(1.0, 1.67 * (2.0 / 3.0 - term))) * dynamic * KSI
        out["rebound_stress_limit"] = stress
        if stress < v["rebound_stress"]:
            ctx.warn(
                "rebound_bracing", "In the rebound, the bending stress is above the limit for this brace distance."
            )
    if out["bracing_use"] > 1.0:
        ctx.warn("braces_too_far", "The braces are too far apart for this ductility.")
    if max(out["flange_use"], out["web_use"]) > 1.0:
        ctx.warn("local_buckling", "The flange or the web is too thin for plastic turning.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bracing distance and flange and web limits for a steel beam under blast",
        version="1.0.0",
        summary="Greatest distance between sideways braces of a plastically designed steel beam for a given ductility, with the thickness limits of flange and web and the bracing check for the rebound.",
        keywords=(
            "lateral bracing spacing blast steel beam",
            "unbraced length plastic hinge ductility",
            "width-thickness limit blast design",
            "rebound bracing steel beam blast",
            "抗爆 钢梁 侧向支撑 间距",
            "塑性铰 侧向支撑 最大间距 延性比",
            "爆炸荷载 翼缘 宽厚比 限值",
        ),
        inputs=(
            Param("brace_spacing", "Distance between braces of the compression flange.", unit="mm", symbol="l", **_POS),
            Param(
                "ductility", "Ductility ratio from the dynamic analysis.", unit="1", symbol="μ", hard_max=20.0, **_POS
            ),
            Param(
                "moment_ratio",
                "Smaller over greater end moment of the braced part, for ductility above 3. Negative if it bends in one direction, positive if it bends both ways.",
                unit="1",
                symbol="M/M_p",
                default=-1.0,
                default_reason="Worst case, constant moment.",
                hard_min=-1.0,
                hard_max=1.0,
            ),
            Param("weak_radius", "Radius of gyration about the weak axis.", unit="mm", symbol="r_y", **_POS),
            Param(
                "flange_radius",
                "Radius of gyration of the compression flange with one third of the compressed web. For ductility up to 3 and for the rebound.",
                unit="mm",
                symbol="r_T",
                required=False,
                **_POS,
            ),
            Param(
                "bending_coefficient",
                "Factor for the shape of the moment line.",
                unit="1",
                symbol="C_b",
                default=1.0,
                default_reason="Constant moment, the worst case.",
                hard_max=2.3,
                **_POS,
            ),
            Param(
                "rebound_stress",
                "Bending stress in the rebound. Entered: the brace distance is checked for it.",
                unit="MPa",
                symbol="f_r",
                required=False,
                **_POS,
            ),
            Param("yield_strength", "Minimum yield strength.", unit="MPa", symbol="f_y", **_POS),
            Param(
                "dynamic_factor",
                "Dynamic increase factor of the yield strength. The manual gives A36 steel in bending 1.29 at low and 1.36 at high pressure, and A588 1.19 and 1.24.",
                unit="1",
                symbol="c",
                hard_max=2.0,
                **_POS,
            ),
            Param(
                "average_strength_factor",
                "Average over minimum yield strength. Left out: 1.1 up to 345 MPa (50 ksi), else 1.0.",
                unit="1",
                symbol="a",
                required=False,
                hard_max=1.5,
                **_POS,
            ),
            Param("flange_width", "Flange width.", unit="mm", symbol="b_f", **_POS),
            Param("flange_thickness", "Flange thickness.", unit="mm", symbol="t_f", **_POS),
            Param("depth", "Depth of the section.", unit="mm", symbol="d", **_POS),
            Param("web_thickness", "Web thickness.", unit="mm", symbol="t_w", **_POS),
            Param(
                "axial_ratio",
                "Axial compression over area times the minimum yield strength.",
                unit="1",
                symbol="P/P_y",
                default=0.0,
                default_reason="Beam without axial load.",
                hard_min=0.0,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("greatest_spacing", "Greatest distance between braces.", "mm", "l_cr"),
            Output("bracing_use", "Brace distance over the greatest one. At most 1.", "1", "η_b"),
            Output("flange_use", "Flange ratio over its limit. At most 1.", "1", "η_f"),
            Output("web_use", "Web ratio over its limit. At most 1.", "1", "η_w"),
            Output("flange_ratio", "Half flange width over thickness.", "1", "λ_f"),
            Output("flange_limit", "Limit of the flange ratio.", "1", "λ_fm"),
            Output("web_ratio", "Depth over web thickness.", "1", "λ_w"),
            Output("web_limit", "Limit of the web ratio.", "1", "λ_wm"),
            Output("length_correction", "Correction of the brace distance for ductility.", "1", "β", intermediate=True),
            Output(
                "rebound_stress_limit", "Greatest bending stress in the rebound for this brace distance.", "MPa", "f"
            ),
        ),
        formulas=(
            "f_ds = c·a·f_y; stresses in ksi in the lines below",
            "μ ≤ 3: l_cr = r_T·√(102 000·C_b/f_ds)",
            "μ > 3, M/M_p > −0.5: l_cr = (1375/f_ds + 25)·r_y/β",
            "μ > 3, M/M_p ≤ −0.5: l_cr = 1375·r_y/(β·f_ds); β = 0.86 + 0.0974·μ",
            "b_f/(2·t_f) ≤ 8.5, 8.0, 7.4, 7.0, 6.6, 6.3, 6.0 for f_y = 36, 42, 45, 50, 55, 60, 65",
            "P/P_y ≤ 0.27: d/t_w ≤ 412·(1 − 1.4·P/P_y)/√f_y; above: d/t_w ≤ 257/√f_y",
            "Rebound: f = 1.67·(2/3 − f_ds·(l/r_T)²/(1 530 000·C_b))·f_ds ≤ f_ds",
        ),
        assumptions=(
            "Rolled or welded I-section, bent about its strong axis, with braces that hold the compression flange.",
            "A deck or siding fixed firmly to the flange, and points without moment, count as braces.",
        ),
        limitations=(
            "β is the straight line of Figure 5-8, read from the drawing. The text of the manual gives 39.7 in for a ductility of 20 where this line gives 37.0 in.",
            "The equations print the web limits without the root sign over f_y. The examples use the root, and so does this page.",
            "Flange limits between the listed yield strengths are interpolated.",
            "The strength and stiffness of the braces are not covered.",
            "This is the 2008 edition of the manual. A later change exists, so check the edition that your project uses.",
        ),
        sources=(
            blast_manual(
                "Sections 5-24 and 5-26 and Figure 5-8, pages 1466 to 1472; example 5A-2, pages 1556 and 1557"
            ),
        ),
        related=(
            "mechanical/G-7690",
            "mechanical/G-7692",
        ),
        formula=_formula,
    )
)

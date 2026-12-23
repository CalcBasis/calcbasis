"""mechanical/G-7654 — tension flange of a bridge girder with holes, after the FHWA superstructure manual 6.4.7.2."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7654"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    width, thick, hole = v["flange_width"], v["flange_thickness"], v["hole_diameter"]
    lost = v["holes"] * hole
    if lost >= width:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the holes are wider than the flange. No result is returned.",
            hint="Check flange_width, holes and hole_diameter.",
        )
    gross = width * thick
    net = (width - lost) * thick
    if v["hole_type"] == "access_hole":
        # a large hole reduces the gross area, and the stress is kept low
        limit = 0.33 * v["yield_strength"]
        out = {"stress_limit": limit, "working_area": net / 100.0, "net_ratio": net / gross}
        area = net
    else:
        fracture = 0.84 * net / gross * v["tensile_strength"]
        limit = min(fracture, v["yield_strength"])
        out = {
            "stress_limit": limit,
            "working_area": gross / 100.0,
            "net_ratio": net / gross,
            "fracture_limit": fracture,
            "harmless_net_ratio": v["yield_strength"] / (0.84 * v["tensile_strength"]),
        }
        out["harmless_hole_width"] = max(0.0, (1.0 - out["harmless_net_ratio"]) * width)
        if fracture < v["yield_strength"]:
            ctx.warn(
                "fracture_governs",
                "The holes reduce the bending stress that the flange can take below its yield strength.",
            )
        area = gross
    out["flange_force"] = limit * area / 1000.0
    if v["stress"] is not None:
        # the stress refers to the flange without holes
        acting = v["stress"] * gross / area
        out["acting_stress"] = acting
        out["stress_ratio"] = acting / limit
        if out["stress_ratio"] > 1.0:
            ctx.warn("overstressed", "The stress is above the limit. Use a thicker flange or move the holes.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Tension flange of a bridge girder with bolt holes or an access hole (AASHTO LRFD)",
        version="1.0.0",
        summary="Largest bending stress in a tension flange with holes for splice or bracing bolts from fracture of the net section, the hole width that does no harm, and the lower limit for a large access hole in a box flange.",
        keywords=(
            "tension flange with holes 0.84 An/Ag Fu bridge girder",
            "net section fracture flange flexure AASHTO 6.10.1.8",
            "access hole box girder flange stress limit",
            "bolt holes in girder tension flange lateral bracing",
            "受拉翼缘 螺栓孔 净截面 断裂 钢桥",
            "箱梁 底板 人孔 应力限值",
            "翼缘 开孔 受拉 桥梁 AASHTO",
        ),
        inputs=(
            Param("flange_width", "Width of the flange.", unit="mm", symbol="b_f", **_POS),
            Param("flange_thickness", "Thickness of the flange.", unit="mm", symbol="t_f", **_POS),
            Param(
                "holes",
                "Number of holes in the cross-section.",
                unit="1",
                symbol="n_h",
                whole=True,
                hard_min=0,
                hard_max=40,
            ),
            Param(
                "hole_diameter",
                "Width of one hole for the net section. For an access hole, its width across the flange.",
                unit="mm",
                symbol="d_h",
                **_POS,
            ),
            Param(
                "hole_type",
                "Bolt holes, or a large access hole in a box flange.",
                kind="choice",
                choices=("bolt_holes", "access_hole"),
                default="bolt_holes",
                default_reason="Splice or bracing bolts.",
            ),
            Param("yield_strength", "Yield strength of the flange.", unit="MPa", symbol="F_yt", **_POS),
            Param("tensile_strength", "Tensile strength of the flange.", unit="MPa", symbol="F_u", **_POS),
            Param(
                "stress",
                "Factored bending stress of the flange, computed without the holes.",
                unit="MPa",
                symbol="f_o",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("stress_limit", "Largest factored bending stress on the working area.", "MPa", "F_lim"),
            Output("stress_ratio", "Stress over its limit.", "1", "η"),
            Output("flange_force", "Largest factored flange force.", "kN", "P_f"),
            Output("acting_stress", "Stress on the working area.", "MPa", "f_t"),
            Output("harmless_hole_width", "Total width of holes that does not lower the limit.", "mm", "Σd_0"),
            Output("net_ratio", "Net area over gross area.", "1", "A_n/A_g"),
            Output("fracture_limit", "Stress limit from fracture of the net section.", "MPa", "F_n", intermediate=True),
            Output(
                "harmless_net_ratio",
                "Net area over gross area from which yielding governs.",
                "1",
                "r_0",
                intermediate=True,
            ),
            Output("working_area", "Flange area that the stress refers to.", "cm^2", "A_w", intermediate=True),
        ),
        formulas=(
            "A_g = b_f·t_f, A_n = (b_f − n_h·d_h)·t_f",
            "Bolt holes: F_lim = 0.84·(A_n/A_g)·F_u ≤ F_yt, f_t = f_o",
            "Access hole: F_lim = 0.33·F_yt, f_t = f_o·A_g/A_n",
            "Σd_0 = b_f·(1 − F_yt/(0.84·F_u))",
            "η = f_t/F_lim, P_f = F_lim·A_w",
        ),
        assumptions=("The bolts stand in one line across the flange.",),
        limitations=(
            "The limit for an access hole is advice of the manual, because there are no tests.",
            "Staggered holes and shear lag are not covered. See G-7197 for tension members.",
            "Fatigue at the holes is a separate check, category B for drilled holes with pretensioned bolts.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(fhwa("superstructures", "6.4.7.2 (pages 6.259 to 6.261)", ""),),
        related=(
            "mechanical/G-7181",
            "mechanical/G-7197",
        ),
        formula=_formula,
    )
)

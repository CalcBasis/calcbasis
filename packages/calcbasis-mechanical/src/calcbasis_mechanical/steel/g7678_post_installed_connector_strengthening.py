"""mechanical/G-7678 — steel bridge girder made partially composite with post-installed connectors, after FHWA/TX-16/5-6719-01-1."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import txdot_connectors

CALC_ID = "mechanical/G-7678"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    depth, flange, tf, web = v["depth"], v["flange_width"], v["flange_thickness"], v["web_thickness"]
    area, inertia, fy = v["steel_area"], v["steel_inertia"], v["yield_strength"]
    width, deck, fc = v["deck_width"], v["deck_thickness"], v["concrete_strength"]
    web_force = (area - 2.0 * flange * tf) * fy
    if web_force <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the two flanges alone are larger than the steel area. No result is returned.",
            hint="Enter the area of the whole section, and the flanges without cover plates that are not in it.",
        )
    rod = 0.8 * pi * v["rod_diameter"] ** 2 / 4.0
    each = 0.5 * rod * v["rod_strength"]
    full = min(0.85 * fc * width * deck, area * fy)
    count_full = full / each
    count = v["connectors"]
    ratio = min(count / count_full, 1.0)

    def moment(force):
        # About the interface of steel and deck; the steel is the sum of the plastic beam and a shifted axis
        block = force / (0.85 * fc * width)
        if force <= web_force:
            rise = force / (2.0 * fy * web)
            steel = v["plastic_modulus"] * fy + force * (depth - rise) / 2.0
        else:
            top = (area * fy - force) / (2.0 * fy * flange)
            steel = area * fy * depth / 2.0 - (area * fy - force) * top / 2.0
        return (steel + force * (deck - block / 2.0)) / 1.0e6

    modular = v["steel_modulus"] / v["concrete_modulus"]
    bare = 2.0 * inertia / depth

    def modulus(n):
        slab = width * deck / n
        axis = (area * depth / 2.0 - slab * deck / 2.0) / (area + slab)
        whole = inertia + area * (depth / 2.0 - axis) ** 2 + slab * deck**2 / 12.0 + slab * (deck / 2.0 + axis) ** 2
        return bare + sqrt(ratio) * (whole / (depth - axis) - bare)

    short, long = modulus(modular), modulus(3.0 * modular)
    capacity = moment(min(full, count * each))
    before, after, live = v["dead_moment_before"], v["dead_moment_after"], v["live_moment"]
    moved = v["redistribution_moment"]
    dead_stress = (before / bare + after / long) * 1.0e6
    live_stress = live / short * 1.0e6
    limit = 0.95 * fy
    overload = v["overload_live_factor"]
    dead_factor, live_factor = v["maximum_dead_factor"], v["maximum_live_factor"]
    demand = dead_factor * (before + after) + live_factor * live + moved
    if ratio < 0.3:
        ctx.warn("low_composite_ratio", "The composite ratio is below 0.3, the least value that the report recommends.")
    if count % 2:
        ctx.warn("odd_number", "The connectors are placed in pairs, one on each side of the web. Use an even number.")
    if count > count_full:
        ctx.warn("fully_composite", "More connectors than full composite action needs. The rest adds no strength.")
    out = {
        "plastic_moment": capacity,
        "maximum_load_moment": demand,
        "maximum_load_use": demand / capacity,
        "overload_stress": dead_stress + overload * live_stress,
        "overload_limit": limit,
        "overload_use": (dead_stress + overload * live_stress) / limit,
        "maximum_load_rating": (capacity - dead_factor * (before + after) - moved) / (live_factor * live),
        "overload_rating": (limit - dead_stress) / (overload * live_stress),
        "connector_strength": each / 1000.0,
        "full_connectors": count_full,
        "composite_ratio": ratio,
        "full_plastic_moment": moment(full),
        "bare_plastic_moment": v["plastic_modulus"] * fy / 1.0e6,
        "short_term_modulus": short,
        "long_term_modulus": long,
    }
    if max(out["maximum_load_use"], out["overload_use"]) > 1.0:
        ctx.warn(
            "girder_not_adequate",
            "The strengthened girder does not carry the factored loads. Add connectors or cut the load.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Steel bridge girder strengthened with post-installed shear connectors",
        version="1.0.0",
        summary="Moment strength, overload stress and rating factors of an old girder without shear connectors after bonded threaded rods make it partially composite.",
        keywords=(
            "post-installed shear connectors bridge girder strengthening",
            "adhesive anchor shear connector partially composite",
            "strengthen non-composite steel girder bridge",
            "partial composite ratio load rating",
            "后装抗剪连接件 加固 钢梁桥",
            "非组合梁 改造 部分组合 承载力",
            "植筋式 螺杆 抗剪连接件",
        ),
        inputs=(
            Param("depth", "Depth of the steel section.", unit="mm", symbol="d", **_POS),
            Param("flange_width", "Width of each flange.", unit="mm", symbol="b_f", **_POS),
            Param("flange_thickness", "Thickness of each flange.", unit="mm", symbol="t_f", **_POS),
            Param("web_thickness", "Thickness of the web.", unit="mm", symbol="t_w", **_POS),
            Param("steel_area", "Area of the steel section.", unit="mm^2", symbol="A_s", **_POS),
            Param("steel_inertia", "Moment of inertia of the steel section.", unit="mm^4", symbol="I_s", **_POS),
            Param("plastic_modulus", "Plastic modulus of the steel section.", unit="mm^3", symbol="Z_x", **_POS),
            Param("yield_strength", "Yield stress of the steel.", unit="MPa", symbol="F_y", **_POS),
            Param("deck_width", "Effective width of the deck.", unit="mm", symbol="b_eff", **_POS),
            Param("deck_thickness", "Thickness of the deck. It rests on the flange.", unit="mm", symbol="t_d", **_POS),
            Param("concrete_strength", "Compressive strength of the deck.", unit="MPa", symbol="f_c", **_POS),
            Param("concrete_modulus", "Elastic modulus of the deck concrete.", unit="MPa", symbol="E_c", **_POS),
            Param(
                "connectors",
                "Number of connectors between the points of zero and greatest moment.",
                unit="1",
                symbol="N",
                whole=True,
                **_POS,
            ),
            Param(
                "rod_diameter",
                "Nominal diameter of the threaded rods.",
                unit="mm",
                symbol="d_sc",
                default=22.225,
                default_reason="Rod of 7/8 in, the recommended size.",
                **_POS,
                metric_thread=True,
            ),
            Param(
                "rod_strength",
                "Tensile strength of the rods.",
                unit="MPa",
                symbol="F_u",
                default=862.0,
                default_reason="ASTM A193 B7, 125 ksi.",
                **_POS,
            ),
            Param(
                "dead_moment_before",
                "Moment of the dead load that acts before the connectors are installed.",
                unit="kN*m",
                symbol="M_D1",
                hard_min=0.0,
            ),
            Param(
                "dead_moment_after",
                "Moment of the dead load added later, such as an overlay.",
                unit="kN*m",
                symbol="M_D2",
                default=0.0,
                default_reason="No later dead load.",
                hard_min=0.0,
            ),
            Param("live_moment", "Moment of the live load with impact.", unit="kN*m", symbol="M_L", **_POS),
            Param(
                "redistribution_moment",
                "Moment moved here from the piers at the Maximum Load limit state.",
                unit="kN*m",
                symbol="M_rd",
                default=0.0,
                default_reason="No redistribution.",
                hard_min=0.0,
            ),
            Param(
                "overload_live_factor",
                "Live load factor of the Overload limit state.",
                unit="1",
                symbol="γ_LO",
                default=1.67,
                default_reason="Inventory level.",
                **_POS,
            ),
            Param(
                "maximum_dead_factor",
                "Dead load factor of the Maximum Load limit state.",
                unit="1",
                symbol="γ_D",
                default=1.3,
                default_reason="Load Factor Design.",
                **_POS,
            ),
            Param(
                "maximum_live_factor",
                "Live load factor of the Maximum Load limit state.",
                unit="1",
                symbol="γ_LM",
                default=2.17,
                default_reason="Inventory level.",
                **_POS,
            ),
            Param(
                "steel_modulus",
                "Elastic modulus of the steel.",
                unit="MPa",
                symbol="E_s",
                default=200000.0,
                default_reason="Structural steel.",
                **_POS,
            ),
        ),
        outputs=(
            Output("plastic_moment", "Moment strength with the chosen connectors.", "kN*m", "M_p"),
            Output("maximum_load_use", "Factored moment over the strength. At most 1.", "1", "η_M"),
            Output("overload_use", "Overload stress over its limit. At most 1.", "1", "η_O"),
            Output("maximum_load_rating", "Rating factor of the Maximum Load limit state.", "1", "RF_M"),
            Output("overload_rating", "Rating factor of the Overload limit state.", "1", "RF_O"),
            Output("maximum_load_moment", "Factored moment.", "kN*m", "M_u"),
            Output("overload_stress", "Stress in the bottom flange at overload.", "MPa", "f_O"),
            Output("overload_limit", "Greatest stress at overload.", "MPa", "f_lim"),
            Output("connector_strength", "Strength of one connector.", "kN", "Q_n"),
            Output("full_connectors", "Connectors for full composite action, not rounded.", "1", "N_full"),
            Output("composite_ratio", "Composite ratio, at most 1.", "1", "η"),
            Output("full_plastic_moment", "Moment strength with full composite action.", "kN*m", "M_pf"),
            Output("bare_plastic_moment", "Plastic moment of the steel section alone.", "kN*m", "M_ps"),
            Output("short_term_modulus", "Effective section modulus for live load.", "mm^3", "S_ST", intermediate=True),
            Output(
                "long_term_modulus", "Effective section modulus for later dead load.", "mm^3", "S_LT", intermediate=True
            ),
        ),
        formulas=(
            "Q_n = 0.5·(0.8·π·d_sc²/4)·F_u",
            "C_full = min(0.85·f_c·b_eff·t_d; A_s·F_y); N_full = C_full/Q_n; η = N/N_full ≤ 1",
            "C_f = min(C_full; N·Q_n); a = C_f/(0.85·f_c·b_eff)",
            "In the web: z = C_f/(2·F_y·t_w); M_p = Z_x·F_y + C_f·(d − z)/2 + C_f·(t_d − a/2)",
            "Axis in the flange: y = (A_s·F_y − C_f)/(2·F_y·b_f)",
            "M_p = A_s·F_y·d/2 − (A_s·F_y − C_f)·y/2 + C_f·(t_d − a/2)",
            "S_eff = S_x + √η·(S_tr − S_x); n = E_s/E_c (live), 3·n (later dead load)",
            "f_O = M_D1/S_x + M_D2/S_LT + γ_LO·M_L/S_ST ≤ 0.95·F_y",
            "M_u = γ_D·(M_D1 + M_D2) + γ_LM·M_L + M_rd ≤ M_p",
            "RF_O = (0.95·F_y − f_D)/(γ_LO·f_L)",
            "RF_M = (M_p − γ_D·(M_D1 + M_D2) − M_rd)/(γ_LM·M_L)",
        ),
        assumptions=(
            "The steel section has two equal flanges. The deck braces the top flange and lies directly on it.",
            "The section is compact and reaches its plastic moment.",
            "The earlier dead load stays on the bare steel section.",
        ),
        limitations=(
            "Positive moment regions only. The regions at the piers, shear, bracing and bearing stiffeners need their own checks.",
            "The AASHTO bridge specifications do not cover partially composite girders. The stress limit of 95 % of yield is a recommendation of the research.",
            "A redistribution moment at overload is not covered.",
            "Check the fatigue of the connectors with mechanical/G-7679.",
            "The report dates from 2016 and follows Load Factor Design of the AASHTO Standard Specifications of 2002. Check the rules that your project uses.",
        ),
        sources=(
            txdot_connectors(
                "2.2, 2.5, 3.1.5 and Appendix A", "Equations 2.1 to 2.4 and 3.1 with the design of Girder B."
            ),
        ),
        related=(
            "mechanical/G-7679",
            "mechanical/G-7192",
            "mechanical/G-7508",
        ),
        formula=_formula,
    )
)

"""mechanical/R-7603 — Prestressed beam in use: stresses and cracks (EN 1992-1-1)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive, zero
from ._abroad import (
    CYLINDER,
    ES,
    SCOPE_EN,
    check_range,
    en1992,
    en_mean_tension,
    en_modulus,
)

CALC_ID = "mechanical/R-7603"

# Table 6.2: bond of tendons over the bond of ribbed bars, pre-tensioned and post-tensioned up to C50/60
_BOND = {"strand": (0.6, 0.5), "indented_wire": (0.7, 0.6), "smooth": (None, 0.3), "ribbed_bar": (None, 0.7)}


def _formula(v, ctx):
    f, fy = v["concrete_strength"], v["yield_strength"]
    check_range("en1992", f, fy, CALC_ID)
    b, h, dp = v["width"], v["height"], v["tendon_depth"]
    wide, thick = v["flange_width"], v["flange_thickness"]
    if (wide is None) != (thick is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a flange needs flange_width and flange_thickness.",
            hint="Give both, or leave both out.",
        )
    if wide is None:
        wide, thick = b, 0.0
    elif wide < b or thick >= h:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the flange must be wider than the web and thinner than the height.",
            hint="flange_width is the whole width.",
        )
    bars, d = v["steel_area"], v["effective_depth"]
    if bars > 0.0 and d is None:
        raise CalcError("missing_input", f"{CALC_ID}: bars need effective_depth.", hint="Give the depth of the bars.")
    if dp >= h or (d is not None and d >= h):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: tendon_depth and effective_depth must be below height.",
            hint="Both are measured from the top.",
        )
    d = dp if d is None else d
    large, often, steady = v["rare_moment"], v["frequent_moment"], v["steady_moment"]
    if not steady <= often * (1.0 + 1e-9) <= large * (1.0 + 2e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the moments must grow from steady_moment to frequent_moment to rare_moment.",
            hint="Check the combinations.",
        )
    area = b * h + (wide - b) * thick
    centre = (b * h**2 / 2.0 + (wide - b) * thick**2 / 2.0) / area
    inertia = (
        b * h**3 / 12.0
        + b * h * (h / 2.0 - centre) ** 2
        + (wide - b) * thick**3 / 12.0
        + (wide - b) * thick * (centre - thick / 2.0) ** 2
    )
    e = dp - centre
    tendons = v["tendon_area"]
    force = v["tendon_stress"] * tendons
    modulus = en_modulus(f)
    n_bar, n_tendon = (v["modular_ratio"],) * 2 if v["modular_ratio"] else (ES / modulus, v["tendon_modulus"] / modulus)

    def whole(moment, y):
        """Pressure in the uncracked section at the depth y."""
        return force / area + (force * e - moment * 1e6) * (y - centre) / inertia

    # tendon stress when the concrete beside it has no stress
    level = v["tendon_stress"] + n_tendon * whole(steady, dp)

    def split(moment):
        """Top pressure, neutral axis, bar stress and tendon stress of the cracked section."""

        def solve(x):
            t, u = min(x, h), min(x, thick)
            flat = b * (x * t - t**2 / 2.0) + (wide - b) * (x * u - u**2 / 2.0)
            turn = b * (x * t**2 / 2.0 - t**3 / 3.0) + (wide - b) * (x * u**2 / 2.0 - u**3 / 3.0)
            net = flat - n_bar * bars * (d - x) - n_tendon * tendons * (dp - x)
            if net <= 0.0:
                return None
            k = level * tendons / net
            inner = n_bar * k * bars * (d - x) * d + tendons * (level + n_tendon * k * (dp - x)) * dp - k * turn
            return k, inner

        low, high = 0.0, 5.0 * h
        for _ in range(200):
            x = (low + high) / 2.0
            state = solve(x)
            if state is None or state[1] > moment * 1e6:
                low = x
            else:
                high = x
        k, _ = solve(high)
        return k * high, high, n_bar * k * (d - high), level + n_tendon * k * (dp - high)

    tension = en_mean_tension(f)
    cracks = -whole(large, h) > tension * (1.0 + 1e-9)

    def state(moment):
        if cracks and whole(moment, h) < 0.0:
            top, x, steel, strand = split(moment)
            return top, x, max(steel, 0.0), strand, True
        return whole(moment, 0.0), h, 0.0, level - n_tendon * whole(moment, dp), False

    rare_top, _, rare_bar, rare_tendon, _ = state(large)
    steady_top = max(state(steady)[0], whole(steady, h))
    _, x, bar, strand, open_now = state(often)
    result = {
        "rare_concrete": rare_top,
        "steady_concrete": steady_top,
        "rare_tendon": rare_tendon,
        "bottom_rare": whole(large, h),
        "section_cracked": 1.0 if cracks else 0.0,
        "zero_moment": (force / area * inertia / (h - centre) + force * e) / 1e6,
    }
    uses = [steady_top / (0.45 * f), rare_tendon / (0.75 * v["tendon_strength"])]
    if v["exposure"] == "xd_xs":
        uses.append(rare_top / (0.6 * f))
    if bars > 0.0:
        result["rare_bar"] = rare_bar
        uses.append(rare_bar / (0.8 * fy))
    result["stress_use"] = 100.0 * max(uses)
    if max(uses) > 1.0 + 1e-9:
        ctx.warn("stress_too_high", "At least one stress in use is above its limit.")
    # concrete that must stay pressed
    edge = min(dp + v["duct_diameter"] / 2.0 + 25.0, h)
    if v["exposure"] != "x0_xc1":
        moment = often if v["exposure"] == "xd_xs" else steady
        pressed = whole(moment, edge)
        result["edge_pressure"] = pressed
        if pressed < 0.0:
            ctx.warn(
                "not_pressed",
                "The concrete within 25 mm of the tendons is not pressed everywhere under the combination that the code asks for.",
            )
    if v["exposure"] == "xd_xs":
        return result
    width = 0.0
    if open_now and x < h:
        bond = _BOND[v["tendon_type"]][0 if v["method"] == "pre_tensioned" else 1]
        if bond is None:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the code gives no bond for these tendons when pre-tensioned.",
                hint="Use strand or indented wire.",
            )
        if v["method"] == "post_tensioned" and f > 50.0 * (1.0 + 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: for post-tensioned tendons this covers concrete up to C50/60.",
                hint="Above it the code has lower bond values.",
            )
        reach = min(2.5 * (h - (d if bars > 0.0 else dp)), (h - x) / 3.0, h / 2.0)
        zone = b * reach
        inside = tendons if h - dp <= reach * (1.0 + 1e-9) else 0.0
        if bars > 0.0:
            size, cover = v["bar_diameter"], v["cover"]
            if size is None or cover is None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: the crack width needs bar_diameter and cover.",
                    hint="Give both for the bars.",
                )
            ratio = (bars + bond * size / v["tendon_diameter"] * inside) / zone
            stress = bar
            gap = 3.4 * cover + 0.425 * 0.8 * 0.5 * size / ratio
        else:
            if inside == 0.0:
                raise CalcError(
                    "out_of_scope",
                    f"{CALC_ID}: without bars the tendons lie too far from the bottom to control the cracks.",
                    hint="Add bars near the bottom.",
                )
            ratio = bond * inside / zone
            stress = strand - level
            gap = 1.3 * (h - x)
        own = ES if bars > 0.0 else v["tendon_modulus"]
        strain = max(stress - 0.4 * tension / ratio * (1.0 + own / modulus * ratio), 0.6 * stress) / own
        width = gap * strain
        result.update({"neutral_axis": x, "crack_stress": stress, "crack_ratio": 100.0 * ratio, "crack_spacing": gap})
    result["crack_width"] = width
    result["crack_use"] = 100.0 * width / 0.2
    if width > 0.2 * (1.0 + 1e-9):
        ctx.warn("cracks_too_wide", "The crack width is above 0.2 mm.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Prestressed beam in use: stresses and cracks (EN 1992-1-1)",
        version="1.0.1",
        summary="Stresses in concrete, bars and bonded tendons of a prestressed beam under three load combinations, with or without cracks, the crack width and the check that the concrete around the tendons stays pressed.",
        keywords=(
            "serviceability",
            "prestressed beam",
            "decompression",
            "crack width",
            "stress limit",
            "bonded tendons",
            "EN 1992-1-1",
            "Eurocode 2",
            "欧标",
            "预应力梁",
            "消压",
            "裂缝宽度",
            "正常使用",
        ),
        inputs=(
            Param(
                "exposure",
                "Exposure class to EN 1992-1-1, Table 4.1: x0_xc1, xc2_xc4 for XC2 to XC4, or xd_xs for XD and XS.",
                kind="choice",
                choices=("x0_xc1", "xc2_xc4", "xd_xs"),
            ),
            Param(
                "method", "How the tendons are stressed.", kind="choice", choices=("post_tensioned", "pre_tensioned")
            ),
            Param(
                "tendon_type",
                "Kind of tendon.",
                kind="choice",
                choices=("strand", "indented_wire", "smooth", "ribbed_bar"),
                default="strand",
                default_reason="the most common tendon",
            ),
            positive("width", "Width of the web.", "mm", "b"),
            positive("height", "Height of the section.", "mm", "h"),
            positive("flange_width", "Whole width of the flange at the top.", "mm", "b_f", False),
            positive("flange_thickness", "Thickness of this flange.", "mm", "h_f", False),
            positive("tendon_depth", "Depth of the centroid of the tendons, from the top.", "mm", "d_p"),
            positive("tendon_area", "Area of the tendons.", "mm**2", "A_p"),
            positive("tendon_stress", "Tendon stress after losses, under the lasting loads.", "MPa", "σ_pm"),
            positive("tendon_strength", "Characteristic strength of the tendons.", "MPa", "f_pk"),
            Param(
                "tendon_modulus",
                "Elastic modulus of the tendons.",
                unit="MPa",
                symbol="E_p",
                default=195000.0,
                default_reason="strand, 3.3.6 (3)",
                hard_min=170000.0,
                hard_max=215000.0,
            ),
            positive(
                "tendon_diameter",
                "Equivalent diameter of a tendon: 1.75 times the wire diameter for a strand of seven wires, 1.6·√A for a bundle.",
                "mm",
                "φ_p",
            ),
            zero("duct_diameter", "Diameter of the duct or of the tendon.", "mm", "φ_d", "the tendon has no size"),
            zero("steel_area", "Area of the bars near the bottom.", "mm**2", "A_s", "no bars"),
            positive("effective_depth", "Depth of these bars.", "mm", "d", False),
            positive("bar_diameter", "Diameter of these bars.", "mm", "φ_s", False),
            positive("cover", "Clear cover of these bars.", "mm", "c", False),
            CYLINDER,
            Param(
                "yield_strength",
                "Characteristic yield strength of the bars.",
                unit="MPa",
                symbol="f_yk",
                default=500.0,
                default_reason="B500 bars",
                hard_min=250.0,
                hard_max=600.0,
            ),
            positive(
                "modular_ratio",
                "Modulus of the steel over that of the concrete. Left out: with the short-term modulus. A larger value allows for creep.",
                "1",
                "α_e",
                False,
            ),
            not_negative("rare_moment", "Moment under the characteristic combination.", "kN*m", "M_1"),
            not_negative("frequent_moment", "Moment under the frequent combination.", "kN*m", "M_2"),
            not_negative("steady_moment", "Moment under the quasi-permanent combination.", "kN*m", "M_3"),
        ),
        outputs=(
            Output("stress_use", "Largest stress over its limit.", "percent", "η"),
            Output("crack_width", "Crack width under the frequent combination.", "mm", "w_k"),
            Output("crack_use", "Crack width over 0.2 mm.", "percent", "η_w"),
            Output(
                "edge_pressure",
                "Pressure 25 mm below the tendons under the combination of the exposure class. It must not be negative.",
                "MPa",
                "σ_e",
            ),
            Output("rare_concrete", "Pressure at the top, characteristic combination.", "MPa", "σ_c1"),
            Output("steady_concrete", "Largest pressure, quasi-permanent combination.", "MPa", "σ_c3"),
            Output("rare_tendon", "Tendon stress, characteristic combination.", "MPa", "σ_p1"),
            Output("rare_bar", "Bar stress, characteristic combination.", "MPa", "σ_s1"),
            Output(
                "bottom_rare",
                "Stress at the bottom without cracks, characteristic combination, pressure positive.",
                "MPa",
                "σ_b1",
            ),
            Output("section_cracked", "1 if this stress is above the mean tensile strength, else 0.", "1", "k_c"),
            Output("zero_moment", "Moment that takes the pressure at the bottom away.", "kN*m", "M_0"),
            Output("neutral_axis", "Pressed depth under the frequent combination.", "mm", "x"),
            Output(
                "crack_stress", "Bar stress, or the growth of the tendon stress, for the crack width.", "MPa", "σ_s"
            ),
            Output(
                "crack_ratio",
                "Steel over the pulled concrete around it, with the bond of the tendons.",
                "percent",
                "ρ_e",
            ),
            Output("crack_spacing", "Largest distance between cracks.", "mm", "s_r"),
        ),
        formulas=(
            "σ_c = P/A_c + (P·e − M)·(y − y_c)/I, P = σ_pm·A_p",
            "No cracks if −σ_b1 ≤ f_ctm; M_0 = P·e + P·I/(A_c·(h − y_c))",
            "Cracked: σ_c = k·(x − y), σ_s = α_e·k·(d − x), σ_p = σ_p0 + α_p·k·(d_p − x), with no axial force and the moment M",
            "σ_p0 = σ_pm + α_p·σ_c at the tendon under M_3",
            "Limits: 0.6·f_ck under M_1 for XD and XS, 0.45·f_ck under M_3, 0.75·f_pk and 0.8·f_yk under M_1",
            "σ_e ≥ 0 at d_p + φ_d/2 + 25 mm: M_3 for XC2 to XC4, M_2 for XD and XS",
            "ρ_e = (A_s + ξ_1²·A_p)/(b·h_e), ξ_1² = ξ·φ_s/φ_p, or ξ without bars, h_e = min(2.5·(h − d), (h − x)/3, h/2)",
            "s_r = 3.4·c + 0.17·φ_s/ρ_e, or 1.3·(h − x) without bars",
            "w_k = s_r·max(σ_s − 0.4·f_ctm·(1 + α_e·ρ_e)/ρ_e, 0.6·σ_s)/E_s ≤ 0.2 mm",
        ),
        assumptions=(
            "Plane sections, elastic concrete and steel, no tension in cracked concrete.",
            "The uncracked stresses use the concrete section alone. Once the characteristic combination cracks the beam, all combinations count as cracked where they pull the bottom.",
            "The change of the bar stress from creep and shrinkage is left out.",
        ),
        limitations=(
            SCOPE_EN,
            "Bonded tendons only. Bars lie at most 5·(c + φ_s/2) apart, or the cracks are further apart.",
            "The top of the beam at the transfer and the ends of the beam need their own check, for example with mechanical/R-7201.",
            "The prestressing force should be the lower or the upper characteristic value (5.10.9), whichever is worse.",
            "With modular_ratio, bars and tendons use the same value.",
        ),
        sources=(
            en1992("7.2", "Stress limits."),
            en1992("7.3.1 and Table 7.1N", "Crack width and pressed concrete around tendons."),
            en1992("7.3.2 (3), 7.3.4 and Table 6.2", "Crack width with tendons."),
        ),
        related=(
            "mechanical/R-7601",
            "mechanical/R-7204",
            "mechanical/R-2506",
            "mechanical/R-7605",
        ),
        formula=_formula,
    )
)

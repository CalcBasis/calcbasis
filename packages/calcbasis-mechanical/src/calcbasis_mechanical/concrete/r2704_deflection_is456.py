"""mechanical/R-2704 — Span-to-depth ratio and deflection of a beam (IS 456)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive, zero
from ._abroad import (
    BAR_STRENGTH,
    ES,
    SCOPE_IS,
    TEE_WIDTHS,
    beam_section,
    check_range,
    cracked_section,
    is456,
    sp24,
    uncracked_section,
)

CALC_ID = "mechanical/R-2704"

_BASIC = {"cantilever": 7.0, "simple": 20.0, "one_end_continuous": 26.0, "continuous": 26.0}
_SHRINK = {"cantilever": 0.5, "simple": 0.125, "one_end_continuous": 0.086, "continuous": 0.063}
_EVEN = {"cantilever": 0.25, "simple": 5.0 / 48.0}


def _formula(v, ctx):
    fy, span, kind = v["yield_strength"], v["span"] * 1e3, v["support"]
    s = beam_section(v, CALC_ID)
    if s.steel <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: steel_area must be above zero.",
            hint="Give the tension bars at mid-span, or at the support of a cantilever.",
        )
    needed = s.steel if v["needed_steel"] is None else v["needed_steel"]
    area = s.flange * s.depth
    tension, pressed = 100.0 * s.steel / area, 100.0 * s.top / area
    stress = 0.58 * fy * needed / s.steel
    bottom = 0.225 + 0.00322 * stress + 0.625 * math.log10(tension)
    by_tension = 2.0 if bottom <= 0.5 else 1.0 / bottom
    by_compression = min(1.0 + pressed / (3.0 + pressed), 1.5)
    slim = s.web / s.flange
    by_flange = 0.8 + 0.2 * max(slim - 0.3, 0.0) / 0.7
    by_span = 1.0
    if span > 10000.0:
        if kind == "cantilever":
            ctx.warn(
                "calculate_the_deflection",
                "The ratio does not hold for a cantilever above 10 m. Calculate its deflection.",
            )
        else:
            by_span = 10000.0 / span
    allowed = _BASIC[kind] * by_span * by_tension * by_compression * by_flange
    result = {
        "allowed_ratio": allowed,
        "span_ratio": span / s.depth,
        "ratio_utilization": 100.0 * span / s.depth / allowed,
        "least_depth": span / allowed,
        "steel_stress": stress,
        "tension_factor": by_tension,
        "compression_factor": by_compression,
        "flange_factor": by_flange,
    }
    if span / s.depth > allowed * (1.0 + 1e-9):
        ctx.warn(
            "beam_too_shallow",
            "The span over the effective depth is above the allowed one. Use a deeper beam or more steel, or show by the deflection that the beam is stiff enough.",
        )
    total = v["service_moment"]
    if total is None:
        return result
    f, lasting = v["concrete_strength"], v["permanent_moment"]
    if f is None or lasting is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the deflection needs concrete_strength and permanent_moment.",
            hint="Give both, or leave service_moment out.",
        )
    check_range("is456", f, fy, CALC_ID)
    if lasting > total * (1.0 + 1e-12):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: permanent_moment must not be above service_moment.",
            hint="service_moment is from all service loads together.",
        )
    shape = v["deflection_factor"]
    if shape is None:
        if kind not in _EVEN:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a continuous beam needs deflection_factor.",
                hint="It is a·E·I/(M·l²) of an elastic beam with your loads and the moment at mid-span.",
            )
        shape = _EVEN[kind]
    modulus = 5000.0 * math.sqrt(f)
    centre, gross = uncracked_section(s, 1.0)
    # at the fixed end of a cantilever the pressed edge is at the bottom, so the depth still counts from the pressed edge
    crack = 0.7 * math.sqrt(f) * gross / (s.height - centre)

    def sag(moment, stiffness):
        """Deflection in mm for a moment in N·mm, and the effective second moment of area."""
        if moment <= 0.0:
            return 0.0, gross
        x, cracked = cracked_section(s, ES / stiffness)
        divisor = 1.2 - crack / moment * (1.0 - x / s.depth / 3.0) * (1.0 - x / s.depth) * s.web / s.flange
        inertia = gross if divisor <= 0.0 else min(max(cracked / divisor, cracked), gross)
        if cracked > gross:
            inertia = gross
        return shape * moment * span**2 / (stiffness * inertia), inertia

    at_once, inertia = sag(total * 1e6, modulus)
    lasting_now, _ = sag(lasting * 1e6, modulus)
    lasting_late, _ = sag(lasting * 1e6, modulus / (1.0 + v["creep_coefficient"]))
    gap = tension - pressed
    share = 0.0
    if gap >= 0.25:
        share = min((0.72 if gap < 1.0 else 0.65) * gap / math.sqrt(tension), 1.0)
    shrink = _SHRINK[kind] * share * v["shrinkage_strain"] / 1e3 / s.height * span**2
    creep = lasting_late - lasting_now
    whole = at_once + shrink + creep
    late = whole - lasting_now
    result.update(
        {
            "deflection": whole,
            "deflection_limit": span / 250.0,
            "late_deflection": late,
            "late_limit": min(span / 350.0, 20.0),
            "short_deflection": at_once,
            "shrinkage_deflection": shrink,
            "creep_deflection": creep,
            "cracking_moment": crack / 1e6,
            "effective_inertia": inertia / 1e4,
        }
    )
    if whole > span / 250.0 * (1.0 + 1e-9):
        ctx.warn(
            "deflection_too_large", "The final deflection is above span/250. Use a deeper beam, or give it a camber."
        )
    if late > min(span / 350.0, 20.0) * (1.0 + 1e-9):
        ctx.warn(
            "late_deflection_too_large",
            "The deflection after the walls and finishes are built is above span/350 or 20 mm.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Span-to-depth ratio and deflection of a beam (IS 456)",
        version="1.0.0",
        summary="Check of the span over effective depth of a beam or slab, and its deflection from loads, shrinkage and creep, to IS 456:2000, clause 23.2 and Annex C.",
        keywords=(
            "deflection",
            "span to depth ratio",
            "effective moment of inertia",
            "creep deflection",
            "shrinkage deflection",
            "serviceability",
            "IS 456",
            "印度规范",
            "挠度",
            "跨高比",
            "徐变挠度",
            "收缩挠度",
        ),
        inputs=(
            Param(
                "support",
                "How the beam is held.",
                kind="choice",
                choices=("cantilever", "simple", "one_end_continuous", "continuous"),
            ),
            positive("span", "Effective span.", "m", "l"),
            positive("width", "Width of the web, or of a rectangular beam.", "mm", "b_w"),
            positive("height", "Whole depth of the beam.", "mm", "D"),
            positive("effective_depth", "Effective depth of the beam.", "mm", "d"),
            *TEE_WIDTHS,
            positive("steel_area", "Tension bars at mid-span, or at the support of a cantilever.", "mm**2", "A_st"),
            positive(
                "needed_steel",
                "Tension steel that the design moment needs. Left out: the same as steel_area.",
                "mm**2",
                "A_req",
                False,
            ),
            zero(
                "compression_steel",
                "Bars in compression at the same place.",
                "mm**2",
                "A_sc",
                "no steel in compression",
            ),
            positive(
                "compression_cover",
                "Distance from the pressed edge to the centre of the compression bars.",
                "mm",
                "d_2",
                False,
            ),
            BAR_STRENGTH,
            positive(
                "service_moment",
                "For the deflection: moment at the same place from all service loads.",
                "kN*m",
                "M",
                False,
            ),
            not_negative(
                "permanent_moment",
                "For the deflection: the part of this moment from permanent loads.",
                "kN*m",
                "M_p",
                False,
            ),
            Param(
                "concrete_strength",
                "For the deflection: characteristic cube strength of the concrete.",
                unit="MPa",
                symbol="f_ck",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            positive(
                "deflection_factor",
                "Shape of the loads, a·E·I/(M·l²). Left out: 5/48 for a simple beam and 1/4 for a cantilever, both with an even load.",
                "1",
                "K",
                False,
            ),
            Param(
                "creep_coefficient",
                "Creep coefficient: 2.2 for loads from 7 days on, 1.6 from 28 days, 1.1 from one year.",
                unit="1",
                symbol="θ",
                default=1.6,
                default_reason="loads from 28 days on (6.2.5.1)",
                hard_min=0.0,
            ),
            Param(
                "shrinkage_strain",
                "Final shrinkage of the concrete.",
                unit="mm/m",
                symbol="ε_cs",
                default=0.3,
                default_reason="the value of 6.2.4.1 without tests",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("allowed_ratio", "Largest span over effective depth.", "1", "λ_max"),
            Output("span_ratio", "Span over effective depth of your beam.", "1", "λ"),
            Output("ratio_utilization", "This ratio over the allowed one.", "percent", "η"),
            Output("least_depth", "Effective depth that just passes, with the same factors.", "mm", "d_min"),
            Output("steel_stress", "Stress of the tension bars in service.", "MPa", "f_s"),
            Output("tension_factor", "Factor for the tension bars.", "1", "k_t"),
            Output("compression_factor", "Factor for the compression bars.", "1", "k_c"),
            Output("flange_factor", "Factor for a flange.", "1", "k_f"),
            Output("deflection", "Final deflection.", "mm", "a"),
            Output("deflection_limit", "Largest final deflection.", "mm", "a_max"),
            Output("late_deflection", "Part that comes after the permanent loads are on.", "mm", "a_2"),
            Output("late_limit", "Largest value of this part.", "mm", "a_2max"),
            Output("short_deflection", "Deflection at once from all service loads.", "mm", "a_s"),
            Output("shrinkage_deflection", "Part from shrinkage.", "mm", "a_cs"),
            Output("creep_deflection", "Part from creep.", "mm", "a_cc"),
            Output("cracking_moment", "Moment at which the beam cracks.", "kN*m", "M_r"),
            Output("effective_inertia", "Second moment of area for all service loads.", "cm**4", "I_eff"),
        ),
        formulas=(
            "λ_max = λ_0·k_t·k_c·k_f, times 10 m/l above 10 m, λ_0 = 7 for a cantilever, 20 for a simple beam, 26 for a continuous one",
            "λ = l/d, η = λ/λ_max, d_min = l/λ_max",
            "k_t = 1/(0.225 + 0.00322·f_s + 0.625·log10 p_t) ≤ 2, f_s = 0.58·f_yk·A_req/A_st in MPa",
            "k_c = 1 + p_c/(3 + p_c) ≤ 1.5",
            "k_f = 0.8 for b_w/b_f ≤ 0.3, then in a line to 1.0 for b_w = b_f",
            "p_t = 100·A_st/(b_f·d), p_c = 100·A_sc/(b_f·d)",
            "a = a_s + a_cs + a_cc, a_max = l/250",
            "a_2 = a − a_p, a_2max = min(l/350, 20 mm)",
            "a_s = K·M·l²/(E_c·I_eff), E_c = 5000·√f_ck",
            "I_eff = I_r/[1.2 − (M_r/M)·(z/d)·(1 − x/d)·(b_w/b_f)], I_r ≤ I_eff ≤ I_gr, z = d − x/3",
            "M_r = 0.7·√f_ck·I_gr/y_t",
            "a_cs = k_3·k_4·ε_cs·l²/D, k_3 = 0.5, 0.125, 0.086, 0.063 in the order of the supports",
            "k_4 = 0.72·(p_t − p_c)/√p_t for p_t − p_c from 0.25 to 1.0; 0.65·(p_t − p_c)/√p_t from 1.0; at most 1",
            "a_cc = a_pc − a_p, both from M_p; a_pc with E_c/(1 + θ), also in the cracked section",
        ),
        assumptions=(
            "The tension steel, the stiffness and the moment are those at mid-span, or at the support of a cantilever, for the whole beam.",
            "I_r is the cracked section with the ratio E_s/E of the bars, E_s = 200000 MPa, and I_gr the whole concrete section without bars.",
            "The walls and finishes are built right after the permanent loads are on.",
        ),
        limitations=(
            SCOPE_IS,
            "The factors for the bars follow formulas that fit Figures 4 and 5 of the code. The one for tension bars is printed in SP 24.",
            "For a continuous beam the code also mixes in the stiffness at the supports (Table 25). This is not done here, so the result is on the safe side for most beams.",
            "A flange at the pressed side counts. For a cantilever or a support with the flange in tension, enter a rectangle.",
            "Between a gap p_t − p_c of 0 and 0.25 the code gives no shrinkage factor, and zero is used.",
        ),
        sources=(
            is456("23.2", "Limits for the deflection, and span over effective depth."),
            is456("Annex C", "Deflection from loads, shrinkage and creep."),
            is456("6.2", "Tensile strength, modulus, shrinkage and creep of the concrete."),
            sp24("22.2", "Formula of the factor for the tension bars."),
        ),
        related=(
            "mechanical/R-2701",
            "mechanical/R-2509",
            "mechanical/R-2401",
        ),
        formula=_formula,
    )
)

"""mechanical/R-8001 — Topped precast beam or slab: moments and steel stress in two stages (GB/T 50010)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ..loads._gb_live_sources import gb55001
from ._beam import (
    BARS,
    CONCRETE,
    SCOPE,
    STEEL,
    gb50010,
    limit_depth,
    stress_block,
)

CALC_ID = "mechanical/R-8001"


def _strength(area, fy, stress, width, wide, thick, h0, limit):
    """Bending strength in N·mm for given steel; the depth stops at the limit."""
    pull = fy * area
    x = pull / (stress * wide)
    if x > thick and wide > width:
        x = (pull - stress * (wide - width) * thick) / (stress * width)
    capped = x > limit * h0
    x = min(x, limit * h0)
    if x <= thick or wide == width:
        return stress * wide * x * (h0 - x / 2.0), x, capped
    return stress * (width * x * (h0 - x / 2.0) + (wide - width) * thick * (h0 - thick / 2.0)), x, capped


def _formula(v, ctx):
    b, h1, h = v["width"], v["precast_depth"], v["depth"]
    if h1 >= h:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: precast_depth must be below depth.", hint="depth includes the topping."
        )
    first, second = h1 - v["bar_edge"], h - v["bar_edge"]
    if first <= 0.0:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: bar_edge must be below precast_depth.", hint="It is the cover and half a bar."
        )
    wide = v["flange_width"] if v["flange_width"] is not None else b
    if wide < b:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: flange_width must not be below width.",
            hint="It is the width of the topping that helps.",
        )
    steel, area = v["steel"], v["bars"]
    fy = STEEL[steel][1]
    kg, kq = v["dead_factor"], v["live_factor"]
    early = kg * v["first_dead"] + kq * v["first_live"]
    whole = kg * (v["first_dead"] + v["second_dead"]) + kq * v["second_live"]
    old, new = v["precast_concrete"], v["topping_concrete"]
    m1, x1, cap1 = _strength(
        area, fy, stress_block(old)[0] * CONCRETE[old][0], b, b, h1, first, limit_depth(old, steel)
    )
    m2, x2, cap2 = _strength(
        area, fy, stress_block(new)[0] * CONCRETE[new][0], b, wide, h - h1, second, limit_depth(new, steel)
    )
    m1, m2 = m1 / 1e6, m2 / 1e6
    part = v["first_dead"] * 1e6 / (0.87 * area * first)
    lasting = v["second_dead"] + v["quasi_factor"] * v["second_live"]
    share = 1.0 if v["first_dead"] < 0.35 * m1 else 0.5 * (1.0 + h1 / h)
    added = share * lasting * 1e6 / (0.87 * area * second)
    total, most = part + added, 0.9 * fy
    checks = (100.0 * early / m1, 100.0 * whole / m2, 100.0 * total / most)
    if checks[0] > 100.0 * (1.0 + 1e-9):
        ctx.warn(
            "first_stage",
            "The precast part alone is too weak for the first stage. Prop it, make it deeper or add steel.",
        )
    if checks[1] > 100.0 * (1.0 + 1e-9):
        ctx.warn("second_stage", "The whole section is too weak for the second stage.")
    if checks[2] > 100.0 * (1.0 + 1e-9):
        ctx.warn("steel_stress", "The steel stress in use is above 0.9·f_y. Prop the precast part, or add steel.")
    if cap1 or cap2:
        ctx.warn("much_steel", "The section has more steel than it can use. Its strength is taken at the limit depth.")
    if h1 / h < 0.4 * (1.0 - 1e-9):
        ctx.warn(
            "thin_precast", "The precast part is below 0.4 of the depth. GB/T 50010 then wants props during casting."
        )
    return {
        "utilization": max(checks),
        "first_moment": early,
        "first_strength": m1,
        "first_utilization": checks[0],
        "moment": whole,
        "strength": m2,
        "second_utilization": checks[1],
        "steel_stress": total,
        "stress_limit": most,
        "stress_utilization": checks[2],
        "first_stress": part,
        "added_stress": added,
        "share_factor": share,
        "first_depth": x1,
        "second_depth": x2,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Topped precast beam or slab: moments and steel stress in two stages (GB/T 50010)",
        version="1.0.0",
        summary="Moments of a precast beam or slab before and after the concrete topping hardens, bending strength of the precast part and of the whole section, and the steel stress that builds up over both stages, to GB/T 50010, annex H.",
        keywords=(
            "composite beam",
            "topped precast slab",
            "two-stage loading",
            "unpropped",
            "steel stress",
            "GB/T 50010",
            "叠合梁",
            "叠合板",
            "两阶段受力",
            "钢筋应力超前",
            "装配式",
        ),
        inputs=(
            positive("width", "Width of the section. For a slab use a strip of 1 m.", "mm", "b"),
            positive(
                "flange_width",
                "Width of the topping that helps in compression. Left out: the width of the section.",
                "mm",
                "b_f",
                False,
            ),
            positive("precast_depth", "Depth of the precast part.", "mm", "h_1"),
            positive("depth", "Depth with the topping.", "mm", "h"),
            positive("bar_edge", "Distance from the bottom to the centre of the steel.", "mm", "a_s"),
            positive("bars", "Bottom steel, all of it in the precast part.", "mm**2", "A_s"),
            BARS,
            Param(
                "precast_concrete", "Strength grade of the precast concrete.", kind="choice", choices=tuple(CONCRETE)
            ),
            Param("topping_concrete", "Strength grade of the topping.", kind="choice", choices=tuple(CONCRETE)),
            positive(
                "first_dead",
                "Moment of the weight of the precast part, the slabs on it and the topping, characteristic value.",
                "kN*m",
                "M_1G",
            ),
            not_negative(
                "first_live",
                "Moment of the building work before the topping hardens, characteristic value.",
                "kN*m",
                "M_1Q",
            ),
            not_negative(
                "second_dead",
                "Moment of finish, ceiling and other dead load put on later, characteristic value.",
                "kN*m",
                "M_2G",
            ),
            not_negative(
                "second_live",
                "Moment of the live load after hardening, characteristic value. Take the larger one of building work and use.",
                "kN*m",
                "M_2Q",
            ),
            Param(
                "dead_factor",
                "Partial factor for dead load.",
                unit="1",
                symbol="γ_G",
                default=1.3,
                default_reason="GB 55001",
                hard_min=1.0,
            ),
            Param(
                "live_factor",
                "Partial factor for live load.",
                unit="1",
                symbol="γ_Q",
                default=1.5,
                default_reason="GB 55001",
                hard_min=1.0,
            ),
            Param(
                "quasi_factor",
                "Share of the live load that acts most of the time.",
                unit="1",
                symbol="ψ_q",
                default=0.4,
                default_reason="homes and offices",
                hard_min=0.0,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("utilization", "Largest of the three checks.", "percent", "η"),
            Output("first_moment", "Design moment of the first stage.", "kN*m", "M_1"),
            Output("first_strength", "Bending strength of the precast part.", "kN*m", "M_1u"),
            Output("first_utilization", "Check of the first stage.", "percent", "η_1"),
            Output("moment", "Design moment of the second stage.", "kN*m", "M"),
            Output("strength", "Bending strength of the whole section.", "kN*m", "M_u"),
            Output("second_utilization", "Check of the second stage.", "percent", "η_2"),
            Output("steel_stress", "Steel stress in use.", "MPa", "σ_sq"),
            Output("stress_limit", "Its limit.", "MPa", "σ_l"),
            Output("stress_utilization", "Check of the steel stress.", "percent", "η_s"),
            Output("first_stress", "Steel stress from the first stage.", "MPa", "σ_s1"),
            Output("added_stress", "Steel stress added in the second stage.", "MPa", "σ_s2"),
            Output("share_factor", "Factor for the added stress.", "1", "k_2"),
            Output("first_depth", "Depth of the stress block of the precast part.", "mm", "x_1"),
            Output("second_depth", "Depth of the stress block of the whole section.", "mm", "x_2"),
        ),
        formulas=(
            "M_1 = γ_G·M_1G + γ_Q·M_1Q ≤ M_1u",
            "M = γ_G·(M_1G + M_2G) + γ_Q·M_2Q ≤ M_u",
            "M_u = α_1·f_c·b·x·(h_0 − x/2), α_1·f_c·b·x = f_y·A_s, x ≤ ξ_b·h_0, with h_0 = h_1 − a_s or h − a_s",
            "σ_s1 = M_1G/(0.87·A_s·h_01)",
            "σ_s2 = k_2·(M_2G + ψ_q·M_2Q)/(0.87·A_s·h_0)",
            "k_2 = 0.5·(1 + h_1/h); k_2 = 1 if M_1G < 0.35·M_1u",
            "σ_sq = σ_s1 + σ_s2 ≤ σ_l = 0.9·f_y",
        ),
        assumptions=(
            "The precast part rests on two supports without props, and the whole section works together after the topping hardens.",
            "The whole section uses the strength of the topping in compression.",
        ),
        limitations=(
            SCOPE,
            "It covers bottom steel in the span. Over supports only the loads of the second stage bend the beam.",
            "The joint between precast part and topping must hold too (mechanical/R-8002).",
            "Shear, crack width and deflection are separate checks (H.0.3, H.0.8 and H.0.9).",
            "A member with props until the topping hardens is designed like one cast in one piece.",
        ),
        sources=(
            gb50010("H.0.1, H.0.2, H.0.7", "Two stages, design moments and steel stress."),
            gb55001("3.1.13", "Partial factors."),
        ),
        related=(
            "mechanical/R-8002",
            "mechanical/R-2001",
            "mechanical/R-8303",
            "mechanical/R-2401",
        ),
        formula=_formula,
    )
)

"""mechanical/M-4003 — dimensions of an external spur or helical gear."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gear import (
    ADDENDUM,
    HELIX,
    INVOLUTE,
    IS_3756,
    ISO_53,
    MODULE,
    PRESSURE,
    SHORTENING,
    STRAIGHT,
    TEETH,
    gear,
    least_shift,
    shift,
    virtual_teeth,
)

CALC_ID = "mechanical/M-4003"


def _formula(v, ctx):
    g = gear(CALC_ID, v)
    tip = g.d + 2.0 * g.m_n * (v["addendum_coefficient"] + g.x - v["tip_shortening"])
    root = g.d - 2.0 * g.m_n * (v["dedendum_coefficient"] - g.x)
    if root <= 0.0 or tip <= max(root, g.d_b):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: root diameter {root:.6g} mm, base diameter {g.d_b:.6g} mm and tip diameter {tip:.6g} mm do "
            "not make a gear.",
            hint="Take more teeth or a larger profile shift coefficient.",
        )
    top = g.thickness(tip) * math.cos(g.helix_at(tip))
    if top <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the flanks of the tooth meet below the tip circle.",
            hint="Take a smaller profile shift coefficient or shorten the tip (tip_shortening).",
        )
    if top < 0.2 * g.m_n * (1.0 - 1e-9):
        ctx.warn("thin_tip", f"The tooth is {top / g.m_n:.3g}·m_n thick at the tip, less than 0.2·m_n (IS 3756, 7.4).")
    least = least_shift(g, v["straight_dedendum_coefficient"])
    if g.x < least - 1e-9:
        ctx.warn("undercut", f"A rack-shaped cutter undercuts this gear; it needs x of at least {least:.4g}.")
    return {
        "reference_diameter": g.d,
        "tip_diameter": tip,
        "root_diameter": root,
        "base_diameter": g.d_b,
        "tooth_depth": (tip - root) / 2.0,
        "transverse_pressure_angle": math.degrees(g.alpha_t),
        "base_helix_angle": math.degrees(g.beta_b),
        "transverse_pitch": math.pi * g.m_n / math.cos(g.beta),
        "tooth_thickness": g.s_t * math.cos(g.beta),
        "tip_thickness": top,
        "least_profile_shift": least,
        "virtual_teeth": virtual_teeth(g),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Spur and helical gear dimensions",
        version="1.0.0",
        summary=(
            "Reference, tip, root and base diameter of an external cylindrical gear with or without profile shift, tooth "
            "thickness on the reference circle and at the tip, and a check for undercut and thin tips."
        ),
        keywords=(
            "gear dimensions",
            "spur gear geometry",
            "helical gear geometry",
            "pitch diameter of gear",
            "outside diameter of gear",
            "tip diameter",
            "root diameter",
            "base circle diameter",
            "profile shift",
            "齿轮尺寸",
            "分度圆直径",
            "齿顶圆",
            "齿根圆",
            "基圆",
            "斜齿轮",
            "直齿轮",
        ),
        inputs=(
            MODULE,
            TEETH,
            HELIX,
            PRESSURE,
            shift(),
            ADDENDUM,
            Param(
                "dedendum_coefficient",
                "Dedendum of the basic rack over the module.",
                unit="1",
                symbol="h_f*",
                default=1.25,
                default_reason="standard basic rack of ISO 53",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2.5,
            ),
            SHORTENING,
            STRAIGHT,
        ),
        outputs=(
            Output("reference_diameter", "Reference diameter.", "mm", "d"),
            Output("tip_diameter", "Tip diameter.", "mm", "d_a"),
            Output("root_diameter", "Root diameter.", "mm", "d_f"),
            Output("base_diameter", "Base diameter.", "mm", "d_b"),
            Output("tooth_depth", "Tooth depth.", "mm", "h"),
            Output("transverse_pressure_angle", "Transverse pressure angle.", "deg", "α_t"),
            Output("base_helix_angle", "Helix angle on the base cylinder.", "deg", "β_b"),
            Output("transverse_pitch", "Transverse pitch on the reference circle.", "mm", "p_t"),
            Output("tooth_thickness", "Normal tooth thickness on the reference circle, without backlash.", "mm", "s_n"),
            Output("tip_thickness", "Normal tooth thickness at the tip.", "mm", "s_an"),
            Output("least_profile_shift", "Least profile shift coefficient without undercut.", "1", "x_min"),
            Output("virtual_teeth", "Virtual number of teeth.", "1", "z_v", intermediate=True),
        ),
        formulas=(
            "d = z·m_n/cos β, d_b = d·cos α_t, tan α_t = tan α_n/cos β",
            "d_a = d + 2·m_n·(h_a* + x − k)",
            "d_f = d − 2·m_n·(h_f* − x)",
            "s_n = m_n·(π/2 + 2·x·tan α_n)",
            "s_at = d_a·(s_t/d + inv α_t − inv α_at), s_an = s_at·cos β_a",
            "x_min = h_Ff* − z·sin²α_t/(2·cos β)",
        ),
        assumptions=(
            "The gear is generated by a rack-shaped cutter (hob) with the basic rack given.",
            "Tooth thickness without the allowance that gives the backlash.",
        ),
        limitations=(
            "The root diameter of a finished gear follows from the real cutter and from the tooth thickness allowance.",
            "Undercut is judged for a rack-shaped cutter; a pinion-shaped cutter behaves differently.",
            "External gears only.",
        ),
        sources=(ISO_53, IS_3756, INVOLUTE),
        related=("mechanical/M-4005", "mechanical/M-4008", "mechanical/M-4007", "mechanical/M-4101"),
        formula=_formula,
    )
)

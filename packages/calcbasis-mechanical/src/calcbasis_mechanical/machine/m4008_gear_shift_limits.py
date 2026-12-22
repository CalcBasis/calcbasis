"""mechanical/M-4008 — limits of the profile shift: undercut and pointed teeth."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gear import ADDENDUM, HELIX, INVOLUTE, IS_3756, ISO_53, PRESSURE, STRAIGHT, TEETH, gear, least_shift, shift

CALC_ID = "mechanical/M-4008"


def _tip(v: dict, x: float) -> float:
    """Normal tip thickness over the module for a profile shift x; infinite where the tip lies inside the base circle."""
    g = gear(CALC_ID, {**v, "module": 1.0, "profile_shift": x})
    tip = g.d + 2.0 * (v["addendum_coefficient"] + x)
    return g.thickness(tip) * math.cos(g.helix_at(tip)) if tip > g.d_b else math.inf


def _largest(v: dict, wanted: float) -> float:
    """Largest shift with at least the wanted tip thickness; the tip gets thinner as x grows."""
    low, high = -3.0, 10.0
    if _tip(v, low) < wanted or _tip(v, high) > wanted:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: no profile shift between −3 and 10 gives a tip thickness of {wanted:g}·m_n.",
            hint="Give a smaller min_tip_thickness.",
        )
    for _ in range(200):
        middle = 0.5 * (low + high)
        if middle in (low, high):
            break
        low, high = (middle, high) if _tip(v, middle) >= wanted else (low, middle)
    return 0.5 * (low + high)


def _formula(v, ctx):
    g = gear(CALC_ID, {**v, "module": 1.0})
    least = least_shift(g, v["straight_dedendum_coefficient"])
    most = _largest(v, v["min_tip_thickness"])
    thickness = _tip(v, g.x)
    if least > most:
        ctx.warn("no_room", "So few teeth cannot be cut without undercut and keep the tip thickness wanted.")
    if g.x < least - 1e-9:
        ctx.warn("undercut", f"x = {g.x:g} gives undercut; at least {least:.4g} is needed.")
    if g.x > most + 1e-9:
        ctx.warn("thin_tip", f"x = {g.x:g} makes the tip thinner than wanted; at most {most:.4g} is possible.")
    teeth = 2.0 * (v["straight_dedendum_coefficient"] - g.x) * math.cos(g.beta) / math.sin(g.alpha_t) ** 2
    result = {
        "least_teeth": float(max(1, math.ceil(teeth - 1e-9))),
        "least_profile_shift": least,
        "largest_profile_shift": most,
        "pointed_profile_shift": _largest(v, 0.0),
        "least_teeth_exact": max(teeth, 0.0),
    }
    if math.isfinite(thickness) and thickness > 0.0:
        result["tip_thickness"] = thickness
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Undercut, least number of teeth and pointed teeth",
        version="1.0.0",
        summary=(
            "Least number of teeth without undercut, the least profile shift for a given number of teeth, and the largest "
            "one before the tooth gets too thin at the tip or pointed."
        ),
        keywords=(
            "undercut",
            "minimum number of teeth",
            "17 teeth",
            "pointed tooth",
            "tip thickness",
            "profile shift limits",
            "根切",
            "最小齿数",
            "齿顶变尖",
            "齿顶厚",
        ),
        inputs=(
            TEETH,
            shift(),
            HELIX,
            PRESSURE,
            ADDENDUM,
            STRAIGHT,
            Param(
                "min_tip_thickness",
                "Least normal tooth thickness at the tip, over the module.",
                unit="1",
                symbol="s_an*",
                default=0.2,
                default_reason="value named in IS 3756, 7.4",
                hard_min=0.0,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("least_teeth", "Least whole number of teeth without undercut at the shift x.", "1", "z_min"),
            Output("least_profile_shift", "Least profile shift coefficient without undercut.", "1", "x_min"),
            Output("largest_profile_shift", "Largest coefficient that keeps the tip thickness.", "1", "x_max"),
            Output("pointed_profile_shift", "Coefficient at which the tooth gets pointed.", "1", "x_sp"),
            Output("tip_thickness", "Normal tip thickness at the shift x, over the module.", "1", "s_an/m_n"),
            Output("least_teeth_exact", "Least number of teeth before rounding.", "1", "z_0", intermediate=True),
        ),
        formulas=(
            "x_min = h_Ff* − z·sin²α_t/(2·cos β)",
            "z_min = 2·(h_Ff* − x)·cos β/sin²α_t, rounded up",
            "s_an = d_a·(s_t/d + inv α_t − inv α_at)·cos β_a, d_a = d + 2·m_n·(h_a* + x)",
            "x_max from s_an = s_an*·m_n, x_sp from s_an = 0",
        ),
        assumptions=("Rack-shaped cutter; its straight flank ends h_Ff*·m_n below the datum line.",),
        limitations=(
            "A little undercut is often accepted in practice; whether it does harm is not judged.",
            "A pinion-shaped cutter allows fewer teeth.",
            "External gears.",
        ),
        sources=(INVOLUTE, ISO_53, IS_3756),
        related=("mechanical/M-4003", "mechanical/M-4006"),
        formula=_formula,
    )
)

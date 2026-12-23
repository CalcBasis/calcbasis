"""mechanical/K-6306 — track rope of a cable crane."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import GRAVITY, STATICS, positive

CALC_ID = "mechanical/K-6306"


def _formula(v, ctx):
    span, rise = v["span"], v["height_difference"]
    slope = rise / span
    stretch = math.hypot(1.0, slope)  # chord length over span
    weight = v["rope_mass"] * GRAVITY / 1e3 * stretch  # kN for each metre of span
    load = v["load"]
    place = v["load_position"] if v["load_position"] is not None else span / 2.0
    if place >= span:
        raise CalcError("invalid_value", f"{CALC_ID}: the load lies beyond the span.", hint="Check load_position.")
    rest = span - place
    stiffness = v["elastic_modulus"] * v["rope_area"]  # GPa·mm² = kN
    start = v["empty_tension"]

    def length(tension: float, force: float) -> float:
        """Unstretched length of the rope minus the chord, m."""
        squares = weight**2 * span**3 / 12.0 + force**2 * place * rest / span + force * weight * place * rest
        return squares / (2.0 * tension**2 * stretch**3) - tension * span * stretch**2 / stiffness

    goal = length(start, 0.0) + v["temperature_rise"] * v["expansion"] * span * stretch
    low, high = start, 2.0 * start
    if length(low, load) < goal:
        low = 1e-6 * start
    while length(high, load) > goal:
        high *= 2.0
    for _ in range(200):
        middle = (low + high) / 2.0
        if length(middle, load) > goal:
            low = middle
        else:
            high = middle
    tension = (low + high) / 2.0
    sag = (load * place * rest / span + weight * place * rest / 2.0) / tension
    ends = (
        weight * span / 2.0 + load * rest / span - tension * slope,
        weight * span / 2.0 + load * place / span + tension * slope,
    )
    largest = max(math.hypot(tension, end) for end in ends)
    if sag > 0.12 * span:
        ctx.warn("large_sag", "The sag is above 12 % of the span. The parabola is then not close to the true curve.")
    result = {
        "horizontal_tension": tension,
        "sag": sag,
        "sag_ratio": 100.0 * sag / span,
        "largest_tension": largest,
        "left_vertical": ends[0],
        "right_vertical": ends[1],
        "left_angle": math.degrees(math.atan2(ends[0], tension)),
        "right_angle": math.degrees(math.atan2(ends[1], tension)),
        "empty_sag": weight * span**2 / (8.0 * start),
        "tension_ratio": tension / start,
    }
    if v["breaking_force"] is not None:
        result["safety"] = v["breaking_force"] / largest
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Cable crane track rope: tension and sag under load",
        version="1.0.0",
        summary="Tension and sag of the track rope of a cable crane or cableway with a load at any place, from the tension of the empty rope, with stretch, temperature, a height difference of the supports and the safety against breaking.",
        keywords=(
            "cable crane track rope",
            "cableway rope tension",
            "blondin rope sag load",
            "skyline rope tension point load",
            "缆索起重机 承载索",
            "缆索吊 垂度 张力",
            "主索 张力 计算",
        ),
        inputs=(
            positive("span", "Horizontal distance between the supports.", "m", "l"),
            Param(
                "height_difference",
                "Right support above the left one.",
                unit="m",
                symbol="h",
                default=0.0,
                default_reason="both at one height",
            ),
            positive("rope_mass", "Mass of the rope for each metre.", "kg/m", "m_r"),
            positive("rope_area", "Metal area of the rope.", "mm**2", "A"),
            positive("elastic_modulus", "Modulus of elasticity of the rope, from its maker.", "GPa", "E"),
            positive("empty_tension", "Horizontal tension of the empty rope.", "kN", "H_0"),
            positive("load", "Load on the rope: carriage, hook block, load and dynamic effect.", "kN", "P"),
            positive(
                "load_position",
                "Load from the left support.",
                "m",
                "x",
                required=False,
                default_reason="middle of the span",
            ),
            Param(
                "temperature_rise",
                "Temperature now minus temperature at the empty tension.",
                unit="delta_degC",
                symbol="Δt",
                default=0.0,
                default_reason="no change",
                hard_min=-100.0,
                hard_max=100.0,
            ),
            Param(
                "expansion",
                "Thermal expansion of the rope.",
                unit="1/delta_degC",
                symbol="α",
                default=1.2e-5,
                default_reason="steel",
                hard_min=0.0,
                hard_max=1e-4,
            ),
            positive("breaking_force", "Breaking force of the rope.", "kN", "F_b", required=False),
        ),
        outputs=(
            Output("horizontal_tension", "Horizontal tension with the load.", "kN", "H"),
            Output("sag", "Sag at the load, below the straight line between the supports.", "m", "f"),
            Output("sag_ratio", "This sag over the span.", "percent", "f_r"),
            Output("largest_tension", "Largest rope tension, at a support.", "kN", "S_max"),
            Output("left_vertical", "Vertical force of the rope on the left support, down.", "kN", "V_1"),
            Output("right_vertical", "Vertical force of the rope on the right support, down.", "kN", "V_2"),
            Output("left_angle", "Rope below the horizontal at the left support.", "deg", "φ_1"),
            Output("right_angle", "Rope below the horizontal at the right support.", "deg", "φ_2"),
            Output("empty_sag", "Sag of the empty rope in the middle.", "m", "f_0"),
            Output("tension_ratio", "Tension with the load over the empty tension.", "1", "κ"),
            Output("safety", "Breaking force over the largest tension.", "1", "ν"),
        ),
        formulas=(
            "λ = √(1 + (h/l)²), w = m_r·g·λ",
            "D(P) = w²·l³/12 + P²·x·(l − x)/l + P·w·x·(l − x)",
            "D(P)/(2·H²·λ³) − H·l·λ²/(E·A) = D(0)/(2·H_0²·λ³) − H_0·l·λ²/(E·A) + α·Δt·l·λ",
            "f = (P·x·(l − x)/l + w·x·(l − x)/2)/H, f_r = f/l, f_0 = w·l²/(8·H_0)",
            "V_1 = w·l/2 + P·(l − x)/l − H·h/l, V_2 = w·l/2 + P·x/l + H·h/l",
            "S_max = max(√(H² + V_1²), √(H² + V_2²)), φ_1 = arctan(V_1/H), φ_2 = arctan(V_2/H)",
            "κ = H/H_0, ν = F_b/S_max",
        ),
        assumptions=(
            "The rope hangs as a parabola between the points, its slope against the chord is small, and it carries no bending.",
            "Both ends are fixed and do not move. One point load.",
        ),
        limitations=(
            "Not for a rope that a counterweight keeps at a constant tension.",
            "Towers that give way and back stays that stretch lower the tension. Use a full model for them.",
            "Bending of the rope below the wheels, wind, hauling rope pull and fatigue are left out.",
            "The needed safety comes from the rules for your machine. Lifting people needs special rules.",
        ),
        sources=(
            Source(
                title="Length of a parabola with a point load",
                license_status="own_derivation",
                note="Equal rope length before and after loading, derived for this page and compared with the exact elastic catenary.",
            ),
            STATICS,
        ),
        related=("mechanical/G-9504", "mechanical/G-9502", "mechanical/K-4001"),
        formula=_formula,
    )
)

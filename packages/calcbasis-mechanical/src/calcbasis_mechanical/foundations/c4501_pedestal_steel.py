"""mechanical/C-4501 — Bars of a rectangular or round pedestal (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._concrete import CONCRETE, STEEL, cube, gb50010, limit_depth, stress_block, weak_concrete
from ._concrete import SCOPE_CONCRETE as SCOPE
from ._gb import gb50007, positive, zero

CALC_ID = "mechanical/C-4501"


def _rectangle(n, e, b, h, a, fc, fy, grade, steel):
    """Area on one side in mm2 and the depth of the pressed zone, for equal bars on both sides (6.2.17)."""
    alpha, beta = stress_block(grade)
    d, force, bound = h - a, alpha * fc * b, limit_depth(grade, steel)
    arm = d - a
    x = n / force
    if x <= bound * d:
        if x < 2.0 * a:
            return n * (e - h / 2.0 + a) / (fy * arm), x
        return (n * (e + h / 2.0 - a) - force * x * (d - x / 2.0)) / (fy * arm), x
    total = n * (e + h / 2.0 - a)
    ratio = (n - bound * force * d) / ((total - 0.43 * force * d * d) / ((beta - bound) * arm) + force * d) + bound
    return (total - ratio * (1.0 - 0.5 * ratio) * force * d * d) / (fy * arm), ratio * d


def _solve(f, low, high):
    """Root of a rising function."""
    for _ in range(100):
        mid = (low + high) / 2.0
        low, high = (low, mid) if f(mid) >= 0.0 else (mid, high)
    return (low + high) / 2.0


def _circle(n, e, r, a, fc, fy, grade):
    """Area of all bars in mm2 and the share of the pressed zone (E.0.4)."""
    concrete, rs = stress_block(grade)[0] * fc * math.pi * r**2, r - a

    def pull(share):
        return max(1.25 - 2.0 * share, 0.0)

    def zone(area):
        def gap(s):
            return concrete * (s - math.sin(2.0 * math.pi * s) / (2.0 * math.pi)) + (s - pull(s)) * fy * area - n

        return _solve(gap, 0.0, 1.0)

    def spare(area):
        s = zone(area)
        if s > 1.0 - 1e-12 and concrete + fy * area < n:
            return -1.0
        sines = math.sin(math.pi * s) + math.sin(math.pi * pull(s))
        moment = 2.0 / 3.0 * concrete * r * math.sin(math.pi * s) ** 3 / math.pi + fy * area * rs * sines / math.pi
        return moment - n * e

    if spare(0.0) >= 0.0:
        return 0.0, zone(0.0)
    area = _solve(spare, 0.0, math.pi * r**2)
    return area, zone(area)


def _formula(v, ctx):
    n, a = v["load"] * 1e3, v["steel_cover"]
    grade, steel = v["concrete"], v["steel"]
    fc, fy = CONCRETE[grade][0], STEEL[steel][1]
    h, b = v["depth"], v["width"]
    round_one = v["shape"] == "circle"
    if round_one != (b is None):
        raise CalcError(
            "invalid_value" if round_one else "missing_input",
            f"{CALC_ID}: a rectangle needs depth and width, a circle only depth as its diameter.",
            hint="depth is measured along the moment.",
        )
    if a >= 0.3 * h:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: steel_cover is too large for the pedestal.",
            hint="It goes from the edge to the middle of the bars.",
        )
    small = h if round_one else min(b, h)
    gross = math.pi * h**2 / 4.0 if round_one else b * h
    extra = max(20.0, h / 30.0)
    e = v["moment"] * 1e6 / n + extra
    if round_one:
        need, zone = _circle(n, e, h / 2.0, a, fc, fy, grade)
        zone *= 2.0 * math.pi  # angle of the pressed zone
        kind = 0.0
    else:
        side, x = _rectangle(n, e, b, h, a, fc, fy, grade, steel)
        need, zone = 2.0 * max(side, 0.0), x
        kind = 1.0 if x <= limit_depth(grade, steel) * (h - a) else 2.0
    short_of, squash = n / 0.9 - fc * gross, min(fy, 400.0)
    axial = short_of / squash
    if axial > 0.03 * gross:
        axial = short_of / (squash - fc)
    by_force = max(need, axial, 0.0)
    share = {"HPB300": 0.60, "HRB400": 0.55, "HRB500": 0.50}[steel] + (0.10 if cube(grade) > 60.0 else 0.0)
    least = share / 100.0 * gross
    area = max(by_force, least)
    ratio = 100.0 * area / gross
    if ratio > 5.0:
        ctx.warn(
            "too_much_steel",
            f"The bars fill {ratio:.3g} % of the section; more than 5 % is not advised (9.3.1). Make the pedestal larger.",
        )
    if by_force < least:
        ctx.warn("minimum_steel_governs", "The smallest steel decides.")
    weak_concrete(grade, steel, ctx)
    result = {
        "steel_area": area,
        "steel_by_force": by_force,
        "minimum_steel": least,
        "steel_ratio": ratio,
        "initial_eccentricity": e,
    }
    if not round_one:
        result |= {"steel_per_side": area / 2.0, "pressed_depth": zone, "failure_type": kind}
    else:
        result["pressed_angle"] = zone
    bar = v["bar_diameter"]
    if bar is not None:
        one = math.pi * bar**2 / 4.0
        count = max(math.ceil(area / one - 1e-9), 6 if round_one else 4)
        if not round_one:
            count += count % 2
        heavy = ratio > 3.0
        result |= {
            "bar_count": float(count),
            "tie_diameter": max(bar / 4.0, 8.0 if heavy else 6.0),
            "tie_spacing": min(10.0 * bar, 200.0, small) if heavy else min(15.0 * bar, 400.0, small),
        }
        if bar < 12.0:
            ctx.warn("thin_bars", "Bars of a column should be at least 12 mm thick (9.3.1).")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Bars of a rectangular or round pedestal (GB/T 50010)",
        version="1.0.0",
        summary="Upright bars and ties of a short pedestal that carries an axial load and a moment, with equal bars on both sides or evenly around a circle, to GB/T 50010.",
        keywords=(
            "pedestal",
            "short concrete pedestal under load and moment",
            "short column",
            "eccentric compression",
            "symmetric reinforcement",
            "circular column",
            "基础短柱",
            "墩柱",
            "偏心受压",
            "对称配筋",
            "圆形截面",
            "短柱配筋",
            "GB/T 50010",
        ),
        inputs=(
            Param(
                "shape",
                "Section of the pedestal.",
                kind="choice",
                choices=("rectangle", "circle"),
                default="rectangle",
                default_reason="the usual shape",
            ),
            positive("load", "Design axial load, compression.", "kN", "N"),
            zero(
                "moment",
                "Design moment at the foot of the pedestal, with the shear times the height.",
                "kN*m",
                "M",
                "no moment acts",
            ),
            positive("depth", "Side along the moment, or the diameter of a circle.", "mm", "h"),
            positive("width", "Side across the moment, for a rectangle.", "mm", "b", False),
            positive("steel_cover", "Distance from the edge to the middle of the bars.", "mm", "a_s"),
            Param("concrete", "Strength grade of the concrete.", kind="choice", choices=tuple(CONCRETE)),
            Param(
                "steel",
                "Grade of the bars.",
                kind="choice",
                choices=tuple(STEEL),
                default="HRB400",
                default_reason="the usual grade",
            ),
            positive("bar_diameter", "Diameter of the upright bars, for their number and the ties.", "mm", "d", False),
        ),
        outputs=(
            Output("steel_area", "Area of all upright bars.", "mm**2", "A_s"),
            Output("steel_per_side", "Bars on each of the two sides across the moment.", "mm**2", "A_s1"),
            Output("steel_by_force", "Area that load and moment need.", "mm**2", "A_n"),
            Output("minimum_steel", "Smallest area of all bars.", "mm**2", "A_min"),
            Output("steel_ratio", "Bars over the section.", "percent", "ρ"),
            Output("initial_eccentricity", "Eccentricity with the allowance for errors.", "mm", "e_i"),
            Output("pressed_depth", "Depth of the pressed zone of a rectangle.", "mm", "x"),
            Output(
                "failure_type", "1: the bars on the far side yield in tension. 2: the concrete fails first.", "1", "m_e"
            ),
            Output("pressed_angle", "Angle at the centre over the pressed zone of a circle.", "rad", "θ_c"),
            Output("bar_count", "Smallest number of bars.", "1", "n"),
            Output("tie_diameter", "Smallest diameter of the ties.", "mm", "d_v"),
            Output("tie_spacing", "Largest spacing of the ties.", "mm", "s"),
        ),
        formulas=(
            "e_i = M/N + max(20 mm, h/30), h_0 = h − a_s, e = e_i + h/2 − a_s",
            "x = N/(α_1·f_c·b), z_s = h_0 − a_s",
            "x ≤ ξ_b·h_0: A_s1 = (N·e − N·(h_0 − x/2))/(f_y·z_s)",
            "x < 2·a_s: A_s1 = N·(e_i − h/2 + a_s)/(f_y·z_s)",
            "x > ξ_b·h_0: A_s1 = (N·e − ξ·(1 − 0.5·ξ)·α_1·f_c·b·h_0²)/(f_y·z_s)",
            "ξ = (N − ξ_b·F)/((N·e − 0.43·F·h_0)/((β_1 − ξ_b)·z_s) + F) + ξ_b",
            "F = α_1·f_c·b·h_0",
            "circle: N = α·α_1·f_c·A·(1 − sin(2πα)/(2πα)) + (α − α_t)·f_y·A_n",
            "circle: N·e_i = 2/3·α_1·f_c·A·r·sin³(πα)/π + f_y·A_n·r_s·(sin πα + sin πα_t)/π",
            "circle: α_t = 1.25 − 2·α ≥ 0, θ_c = 2πα, r_s = r − a_s",
            "axial: A_n ≥ (N/0.9 − f_c·A)/f_y', with f_y' − f_c above 3 % steel",
            "A_min = 0.55 % of A for HRB400, 0.50 % HRB500, 0.60 % HPB300",
            "d_v ≥ d/4, 6 mm; s ≤ 15·d, 400 mm, short side; for ρ > 3 % 8 mm and 10·d, 200 mm",
        ),
        assumptions=(
            "The pedestal is short, so it does not bend out sideways (length up to 8 times the short side).",
            "Bars on the two other sides of a rectangle are not counted.",
            "A circle has at least 6 bars, evenly spaced.",
        ),
        limitations=(
            SCOPE,
            "Moment about one axis only.",
            "A slender pedestal needs the larger moment of GB/T 50010, 6.2.4.",
            "Shear needs its own check. In earthquake areas the ties follow stricter rules.",
            "High sockets have more rules for their bars, see GB 50007, 8.2.5.",
            "The bars must be anchored in the footing, see mechanical/C-4507.",
        ),
        sources=(
            gb50010(
                "6.2.5, 6.2.6, 6.2.15, 6.2.17, 8.5.1, 9.3.1, 9.3.2 and E.0.4",
                "Eccentric compression, smallest steel and ties.",
            ),
            gb50007("8.2.5", "Rules for high sockets, for comparison."),
        ),
        related=(
            "mechanical/C-4507",
            "mechanical/C-4502",
            "mechanical/C-4105",
            "mechanical/C-1403",
        ),
        formula=_formula,
    )
)

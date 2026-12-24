"""mechanical/R-4506 — Axial force and moment strength of a column (EN 1992-1-1)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._abroad import (
    ALPHA_CC,
    BAR_STRENGTH,
    COLUMN_SHAPE,
    CYLINDER,
    ES,
    SAFETY,
    SCOPE_EN,
    block,
    check_range,
    column_shape,
    en1992,
    en_strains,
)

CALC_ID = "mechanical/R-4506"


def _slice(shape, h, b, depth):
    """Area of the concrete down to depth from the pressed edge, and its moment about the middle."""
    if shape == "rectangular":
        return b * depth, b * depth * (h - depth) / 2.0
    radius = h / 2.0
    half = math.acos(max(min(1.0 - depth / radius, 1.0), -1.0))
    return radius**2 * (half - math.sin(half) * math.cos(half)), 2.0 / 3.0 * (radius * math.sin(half)) ** 3


def _root(function, low, high):
    """Root of a function that rises between low and high, by bisection."""
    for _ in range(80):
        middle = (low + high) / 2.0
        if function(middle) < 0.0:
            low = middle
        else:
            high = middle
    return (low + high) / 2.0


def _formula(v, ctx):
    f, fy, h, b, cover = v["concrete_strength"], v["yield_strength"], v["height"], v["width"], v["bar_distance"]
    check_range("en1992", f, fy, CALC_ID)
    shape = v["shape"]
    area, _ = column_shape(v, CALC_ID)
    if cover >= h / 2.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: bar_distance must be below half of height.",
            hint="It goes from the edge to the centre of the bars.",
        )
    if shape == "circular":
        count = None if v["bars"] is None else int(v["bars"])
        if count is None or count < 4:
            raise CalcError(
                "missing_input" if count is None else "out_of_scope",
                f"{CALC_ID}: a circular column needs bars, at least 4.",
                hint="Give the number of bars around the circle.",
            )
        ring = h / 2.0 - cover
        rows = [(1, h / 2.0 - ring * math.cos(2.0 * math.pi * (k + 0.5) / count)) for k in range(count)]
        cut = 0.9
    else:
        face, side = v["face_bars"], v["side_bars"]
        if face is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a rectangular column needs face_bars.",
                hint="Give the number of bars at each of the two faces that the moment presses or pulls.",
            )
        rows = [(face, cover), (face, h - cover)]
        rows += [(2, cover + (h - 2.0 * cover) * (k + 1) / (side + 1)) for k in range(int(side))]
        cut = 1.0
    one = math.pi * v["bar_diameter"] ** 2 / 4.0
    steel_area = one * sum(number for number, _ in rows)
    rules, strains = block("en1992", f, fy, 1.0), en_strains(f)
    eta = 1.0 - max(f - 50.0, 0.0) / 200.0
    pressure = cut * eta * v["long_term_factor"] * f / v["concrete_factor"]
    yield_stress = fy / v["steel_factor"]
    crush, flat = strains.ultimate, strains.bilinear
    pivot = (1.0 - flat / crush) * h

    def strength(x, scale=1.0):
        """Axial force in N and moment in N·mm for a neutral axis at x from the pressed edge."""
        force, moment = (pressure * part for part in _slice(shape, h, b, min(rules.depth * x, h)))
        for number, at in rows:
            strain = crush * (x - at) / x if x <= h else flat * (x - at) / (x - pivot)
            pull = scale * number * one * max(min(ES * strain, yield_stress), -yield_stress)
            force += pull
            moment += pull * (h / 2.0 - at)
        return force, moment

    deepest = max(at for _, at in rows)
    low, high = 1e-6 * h, 1e6 * h
    pushed = strength(high)[0]
    load, wanted = v["axial_force"] * 1e3, v["moment"] * 1e6
    if load >= pushed:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the axial force is above the strength of {pushed / 1e3:.4g} kN.",
            hint="Use a larger section, stronger concrete or more steel.",
        )
    least = load * max(h / 30.0, 20.0)
    needed = max(wanted, least)
    if least > wanted:
        ctx.warn("least_eccentricity_governs", "The least eccentricity gives more moment than you entered.")
    x = _root(lambda t: strength(t)[0] - load, low, high)
    capacity = strength(x)[1]
    balanced = crush / (crush + yield_stress / ES) * deepest
    force_b, moment_b = strength(balanced)
    bent = strength(_root(lambda t: strength(t)[0], low, high))[1]
    result = {
        "moment_strength": capacity / 1e6,
        "utilization": 100.0 * needed / capacity,
        "design_moment": needed / 1e6,
        "neutral_axis": x,
        "axial_strength": pushed / 1e3,
        "pull_strength": steel_area * yield_stress / 1e3,
        "balanced_force": force_b / 1e3,
        "balanced_moment": moment_b / 1e6,
        "bending_strength": bent / 1e6,
        "steel_area": steel_area,
        "steel_ratio": 100.0 * steel_area / area,
    }

    def spare(scale):
        """Moment strength for the axial force with the bars scaled, minus the moment that is needed."""
        if strength(high, scale)[0] <= load:
            return -needed
        return strength(_root(lambda t: strength(t, scale)[0] - load, low, high), scale)[1] - needed

    top = 0.08 * area / steel_area
    if spare(top) >= 0.0:
        result["needed_steel"] = steel_area * (_root(spare, 0.0, top) if spare(0.0) < 0.0 else 0.0)
    if needed > capacity * (1.0 + 1e-9):
        ctx.warn(
            "too_weak",
            "The column does not carry the axial force and the moment together."
            + ("" if "needed_steel" in result else " Even 8 % steel is not enough, so use a larger section."),
        )
    if steel_area > 0.04 * area * (1.0 + 1e-9):
        ctx.warn("too_much_steel", "The steel is above 4 % of the section, the most that the code allows outside laps.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Axial force and moment strength of a column (EN 1992-1-1)",
        version="1.0.0",
        summary="Points of the N-M curve of a rectangular or round column, its moment strength for your axial force, and the steel that you need, to EN 1992-1-1, 6.1.",
        keywords=(
            "柱子轴力和弯矩",
            "柱要配多少钢筋",
            "欧洲规范柱配筋",
            "interaction diagram",
            "N-M curve",
            "column design",
            "balanced point",
            "circular column",
            "column reinforcement",
            "EN 1992",
            "Eurocode 2",
            "N-M曲线",
            "偏心受压",
            "圆形柱",
            "欧标柱配筋",
        ),
        inputs=(
            *COLUMN_SHAPE,
            not_negative("axial_force", "Design axial force, positive in compression.", "kN", "N_Ed"),
            not_negative("moment", "Design moment, with imperfections and second-order parts.", "kN*m", "M_in"),
            positive("bar_distance", "Distance from the edge of the concrete to the centre of the bars.", "mm", "a"),
            positive("bar_diameter", "Diameter of the long bars.", "mm", "φ"),
            Param(
                "face_bars",
                "Rectangle: number of bars at each of the two faces across the depth, with the corner bars.",
                whole=True,
                unit="1",
                symbol="n_f",
                required=False,
                hard_min=2,
            ),
            Param(
                "side_bars",
                "Rectangle: number of bars between the corners on each of the other two sides.",
                whole=True,
                unit="1",
                symbol="n_s",
                default=0,
                default_reason="bars at two faces only",
                hard_min=0,
            ),
            Param(
                "bars",
                "Circle: number of bars around it.",
                whole=True,
                unit="1",
                symbol="n_b",
                required=False,
                hard_min=1,
            ),
            CYLINDER,
            BAR_STRENGTH,
            ALPHA_CC,
            SAFETY,
            Param(
                "steel_factor",
                "Partial factor of the bars: 1.15 for normal design cases, 1.0 for accidents.",
                unit="1",
                symbol="γ_s",
                default=1.15,
                default_reason="normal design cases (2.4.2.4)",
                hard_min=1.0,
                hard_max=2.0,
            ),
        ),
        outputs=(
            Output("moment_strength", "Moment that the section carries together with the axial force.", "kN*m", "M_Rd"),
            Output("utilization", "Needed moment over this strength.", "percent", "η"),
            Output(
                "design_moment", "Moment that counts, not below the one from the least eccentricity.", "kN*m", "M_Ed"
            ),
            Output(
                "needed_steel",
                "Area of all bars that is just enough, with the same arrangement. Not given if 8 % is not enough.",
                "mm**2",
                "A_req",
            ),
            Output("neutral_axis", "Depth of the neutral axis for the axial force.", "mm", "x"),
            Output("axial_strength", "Largest axial force, without a moment.", "kN", "N_max"),
            Output("pull_strength", "Largest pull, without a moment.", "kN", "N_t"),
            Output(
                "balanced_force",
                "Axial force at the balanced point, where the concrete crushes as the outer bars yield.",
                "kN",
                "N_bal",
            ),
            Output("balanced_moment", "Moment at the balanced point, close to the largest one.", "kN*m", "M_bal"),
            Output("bending_strength", "Moment strength without axial force.", "kN*m", "M_00"),
            Output("steel_area", "Area of all bars.", "mm**2", "A_s"),
            Output("steel_ratio", "This area over the section.", "percent", "ρ"),
        ),
        formulas=(
            "N_Ed = σ_c·A_y + Σ A_i·σ_i, which gives x",
            "M_Rd = σ_c·S_y + Σ A_i·σ_i·(h/2 − d_i)",
            "σ_c = c·η_c·f_cd, y = min(λ·x, h), f_cd = α_cc·f_ck/γ_c, c = 1.0 for a rectangle, 0.9 for a circle",
            "λ = 0.8, η_c = 1.0 for f_ck ≤ 50 MPa; λ = 0.8 − (f_ck − 50)/400, η_c = 1.0 − (f_ck − 50)/200 above",
            "σ_i = E_s·ε_i, not beyond ±f_yk/γ_s, E_s = 200000 MPa",
            "x ≤ h: ε_i = ε_cu3·(x − d_i)/x",
            "x > h: ε_i = ε_c3·(x − d_i)/[x − (1 − ε_c3/ε_cu3)·h]",
            "M_Ed = max[M_in, N_Ed·max(h/30, 20 mm)], η = M_Ed/M_Rd",
            "x_bal = ε_cu3/(ε_cu3 + f_yd/E_s)·d_max",
            "A_y and S_y are the area of the pressed zone of depth y and its moment about the middle of the section",
        ),
        assumptions=(
            "Plane sections stay plane, and the concrete takes no tension.",
            "The bars stay at their yield strength after they yield, without a limit of their strain.",
            "A round column has its bars evenly around a circle, with the pressed edge between two bars.",
        ),
        limitations=(
            SCOPE_EN,
            "The hole that a bar makes in the pressed concrete is not taken off, the same as in the axial strength of 5.8.9 (4).",
            "Second-order effects are not in the results. Add them to the moment first, see mechanical/R-4501 to mechanical/R-4504.",
            "For moments about both axes see mechanical/R-4505.",
            "Few bars in a circle make its strength depend on the direction of the moment. The code asks for at least 4.",
        ),
        sources=(
            en1992("6.1", "Bending with axial force, with the strain limits of Figure 6.1."),
            en1992("3.1.7 (3)", "Rectangular stress block, with 10 % less for a zone that gets narrower."),
        ),
        related=(
            "mechanical/R-4505",
            "mechanical/R-4504",
            "mechanical/R-4508",
            "mechanical/R-1008",
        ),
        formula=_formula,
    )
)

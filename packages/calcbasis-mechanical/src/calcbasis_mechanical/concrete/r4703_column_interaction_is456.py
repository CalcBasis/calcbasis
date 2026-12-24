"""mechanical/R-4703 — Column with axial force and moment: N-M curve (IS 456)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._abroad import (
    BAR_STRENGTH,
    COLUMN_SHAPE,
    CUBE_STRENGTH,
    SCOPE_IS,
    block,
    check_range,
    column_shape,
    is456,
    sp16,
    steel_stress,
)

CALC_ID = "mechanical/R-4703"

_PEAK = 0.002


def _root(function, low, high):
    """Root of a function that rises between low and high, by bisection."""
    for _ in range(80):
        middle = (low + high) / 2.0
        if function(middle) < 0.0:
            low = middle
        else:
            high = middle
    return (low + high) / 2.0


def _curve(strain):
    """Stress of the concrete over its largest design stress."""
    part = min(max(strain, 0.0) / _PEAK, 1.0)
    return part * (2.0 - part)


def _formula(v, ctx):
    f, fy, h, b, cover = v["concrete_strength"], v["yield_strength"], v["height"], v["width"], v["bar_distance"]
    check_range("is456", f, fy, CALC_ID)
    shape = v["shape"]
    area, _ = column_shape(v, CALC_ID)
    if cover >= h / 2.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: bar_distance must be below half of height.",
            hint="It goes from the edge to the centre of the bars.",
        )
    if shape == "circular":
        if v["bars"] is None or v["bars"] < 6:
            raise CalcError(
                "missing_input" if v["bars"] is None else "out_of_scope",
                f"{CALC_ID}: a circular column needs bars, at least 6.",
                hint="Give the number of bars around the circle.",
            )
        count, ring = int(v["bars"]), h / 2.0 - cover
        rows = [(1, h / 2.0 - ring * math.cos(2.0 * math.pi * (k + 0.5) / count)) for k in range(count)]
    else:
        if v["face_bars"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a rectangular column needs face_bars.",
                hint="Give the number of bars at each of the two faces that the moment presses or pulls.",
            )
        face, side = int(v["face_bars"]), int(v["side_bars"])
        rows = [(face, cover), (face, h - cover)]
        rows += [(2, cover + (h - 2.0 * cover) * (k + 1) / (side + 1)) for k in range(side)]
    one = math.pi * v["bar_diameter"] ** 2 / 4.0
    steel_area = one * sum(number for number, _ in rows)
    rules, peak = block("is456", f, fy), 0.67 * f / 1.5
    # strips across the section: depth of the middle and area. Equal angles make them thin near the edges of a circle
    strips = []
    for k in range(120):
        if shape == "circular":
            low, high = math.pi * k / 120.0, math.pi * (k + 1) / 120.0
            middle = (low + high) / 2.0
            part = h**2 / 4.0 * ((high - low) / 2.0 - (math.sin(2.0 * high) - math.sin(2.0 * low)) / 4.0) * 2.0
            strips.append((h / 2.0 * (1.0 - math.cos(middle)), part))
        else:
            strips.append((h * (k + 0.5) / 120.0, area / 120.0))
    known = {}

    def plane(x):
        """Strain at a depth, for a neutral axis at x from the pressed edge."""
        if x <= h:
            return lambda y: 0.0035 * (x - y) / x
        return lambda y: _PEAK * (x - y) / (x - 3.0 * h / 7.0)

    def pressed(x):
        """Force in N and moment about the middle in N·mm of the concrete."""
        if x not in known:
            strain = plane(x)
            if shape == "rectangular" and x <= h:
                flat = x * (1.0 - _PEAK / 0.0035)
                full, rest = peak * b * flat, x - flat
                bow = peak * b * rest * 2.0 / 3.0
                known[x] = full + bow, full * (h - flat) / 2.0 + bow * (h / 2.0 - flat - 0.375 * rest)
            else:
                force = moment = 0.0
                for at, part in strips:
                    push = peak * part * _curve(strain(at))
                    force += push
                    moment += push * (h / 2.0 - at)
                known[x] = force, moment
        return known[x]

    def strength(x, scale=1.0):
        """Axial force in N and moment in N·mm for a neutral axis at x from the pressed edge."""
        force, moment = pressed(x)
        strain = plane(x)
        for number, at in rows:
            bend = strain(at)
            stress = math.copysign(steel_stress("is456", fy, rules, abs(bend)), bend) - peak * _curve(bend)
            pull = scale * number * one * stress
            force += pull
            moment += pull * (h / 2.0 - at)
        return force, moment

    deepest = max(at for _, at in rows)
    low, high = 1e-4 * h, 1e5 * h
    pushed = strength(high)[0]
    load, wanted = v["axial_force"] * 1e3, v["moment"] * 1e6
    if load >= pushed:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the axial force is above the strength of {pushed / 1e3:.4g} kN.",
            hint="Use a larger section, stronger concrete or more steel.",
        )

    def moment_for(force, scale=1.0):
        # the depth runs on a scale of ratios, because it goes from near zero to far outside the section
        x = math.exp(_root(lambda t: strength(math.exp(t), scale)[0] - force, math.log(low), math.log(high)))
        return x, strength(x, scale)[1]

    ecc = max(v["length"] * 1e3 / 500.0 + h / 30.0, 20.0)
    needed = max(wanted, load * ecc)
    if load * ecc > wanted * (1.0 + 1e-12):
        ctx.warn("least_eccentricity_governs", "The least eccentricity gives more moment than you entered.")
    x, capacity = moment_for(load)
    force_b, moment_b = strength(0.0035 / 0.0055 * deepest)
    result = {
        "moment_strength": capacity / 1e6,
        "utilization": 100.0 * needed / capacity,
        "design_moment": needed / 1e6,
        "least_eccentricity": ecc,
        "neutral_axis": x,
        "axial_strength": pushed / 1e3,
        "balanced_force": force_b / 1e3,
        "balanced_moment": moment_b / 1e6,
        "bending_strength": moment_for(0.0)[1] / 1e6,
        "steel_area": steel_area,
        "steel_ratio": 100.0 * steel_area / area,
    }

    def spare(scale):
        """Moment strength for the axial force with the bars scaled, minus the moment that is needed."""
        if strength(high, scale)[0] <= load:
            return -needed
        return moment_for(load, scale)[1] - needed

    top = 0.06 * area / steel_area
    if spare(top) >= 0.0:
        low_scale, high_scale = 0.0, top
        if spare(0.0) >= 0.0:
            high_scale = 0.0
        for _ in range(40 if high_scale > 0.0 else 0):
            middle = (low_scale + high_scale) / 2.0
            if spare(middle) < 0.0:
                low_scale = middle
            else:
                high_scale = middle
        result["needed_steel"] = max(steel_area * high_scale, 0.008 * area)
    if needed > capacity * (1.0 + 1e-9):
        ctx.warn(
            "too_weak",
            "The column does not carry the axial force and the moment together."
            + ("" if "needed_steel" in result else " Even 6 % steel is not enough, so use a larger section."),
        )
    if not 0.008 * (1.0 - 1e-9) <= steel_area / area <= 0.06 * (1.0 + 1e-9):
        ctx.warn(
            "steel_ratio_out_of_range",
            "The long bars must be 0.8 to 6 % of the section, and better not above 4 % where bars lap.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Column with axial force and moment: N-M curve (IS 456)",
        version="1.0.0",
        summary="Moment strength of a rectangular or round column for its axial force, the balanced point, the strength in pure compression and pure bending, and the steel that you need, to IS 456:2000, clause 39.5.",
        keywords=(
            "interaction diagram",
            "N-M curve",
            "uniaxial bending",
            "balanced point",
            "circular column",
            "SP 16 charts",
            "IS 456",
            "印度规范",
            "N-M曲线",
            "偏心受压柱",
            "柱配筋",
        ),
        inputs=(
            *COLUMN_SHAPE,
            not_negative("axial_force", "Design axial force, positive in compression.", "kN", "P_u"),
            not_negative(
                "moment",
                "Design moment in the direction of height, with the added moments of a slender column.",
                "kN*m",
                "M_in",
            ),
            positive("length", "Clear length of the column, for the least eccentricity.", "m", "l"),
            positive("bar_distance", "Distance from the edge of the concrete to the centre of the bars.", "mm", "d_1"),
            positive("bar_diameter", "Diameter of the long bars.", "mm", "φ"),
            Param(
                "face_bars",
                "Rectangle: number of bars at each of the two faces across the depth, with the corner bars.",
                whole=True,
                unit="1",
                symbol="n_f",
                hard_min=2,
                required=False,
            ),
            Param(
                "side_bars",
                "Rectangle: number of bars between the corners on each of the other two sides.",
                whole=True,
                unit="1",
                symbol="n_s",
                hard_min=0,
                default=0,
                default_reason="bars at two faces only",
            ),
            Param(
                "bars",
                "Circle: number of bars around it.",
                whole=True,
                unit="1",
                symbol="n_b",
                hard_min=1,
                required=False,
            ),
            CUBE_STRENGTH,
            BAR_STRENGTH,
        ),
        outputs=(
            Output("moment_strength", "Moment that the section carries together with the axial force.", "kN*m", "M_R"),
            Output("utilization", "Needed moment over this strength.", "percent", "η"),
            Output(
                "design_moment", "Moment that counts, not below the one from the least eccentricity.", "kN*m", "M_u"
            ),
            Output("least_eccentricity", "Least eccentricity.", "mm", "e_min"),
            Output(
                "needed_steel",
                "Area of all bars that is just enough, with the same arrangement and at least 0.8 %. Not given if 6 % is not enough.",
                "mm**2",
                "A_req",
            ),
            Output("neutral_axis", "Depth of the neutral axis for the axial force.", "mm", "x_u"),
            Output("axial_strength", "Axial force that the section carries without any eccentricity.", "kN", "P_o"),
            Output(
                "balanced_force",
                "Axial force at which the outer bars reach a strain of 0.002 as the concrete crushes. For mechanical/R-4705.",
                "kN",
                "P_b",
            ),
            Output("balanced_moment", "Moment strength at this force.", "kN*m", "M_b"),
            Output("bending_strength", "Moment strength without axial force.", "kN*m", "M_00"),
            Output("steel_area", "Area of all bars.", "mm**2", "A_sc"),
            Output("steel_ratio", "This area over the section.", "percent", "p"),
        ),
        formulas=(
            "P_u = ∫σ_c dA + Σ A_i·(σ_i − σ_ci), which gives x_u",
            "M_R = ∫σ_c·(h/2 − y) dA + Σ A_i·(σ_i − σ_ci)·(h/2 − y_i)",
            "σ_c = f_cd·(2·e − e²), e = min(ε/0.002, 1), f_cd = 0.67·f_ck/1.5",
            "x_u ≤ h: ε = 0.0035·(x_u − y)/x_u",
            "x_u > h: ε = 0.002·(x_u − y)/(x_u − 3·h/7)",
            "σ_i is the stress of the bar from Figure 23 of the code, at most 0.87·f_yk; σ_ci is the stress of the concrete at the same place",
            "e_min = max(l/500 + h/30, 20 mm), M_u = max(M_in, P_u·e_min), η = M_u/M_R",
            "P_b and M_b at x_u = 0.0035/0.0055·y_max, y_max is the depth of the outer bars",
            "y is the depth from the pressed edge, p = A_sc/A_g",
        ),
        assumptions=(
            "Plane sections stay plane, and the concrete takes no tension.",
            "A round column has its bars evenly around a circle, with the pressed edge between two bars.",
        ),
        limitations=(
            SCOPE_IS,
            "The stress of the concrete that the bars replace is taken off. SP 16 does this with a fixed value for M20, so its charts differ a little.",
            "A column with a proper helix may carry 5 % more (39.4). This is not counted.",
            "If the column is slender, first add the moments of mechanical/R-4705. For moments about both axes see mechanical/R-4704.",
            "The axial strength here has no least eccentricity. For design use the formula in mechanical/R-4701.",
        ),
        sources=(
            is456("39.1, 39.5", "Strains and strength with axial force and moment."),
            is456("38.1", "Stress curves of the concrete and the bars."),
            is456("25.4", "Least eccentricity."),
            sp16("3.2", "Way to work out the curves, with examples."),
        ),
        related=(
            "mechanical/R-4701",
            "mechanical/R-4704",
            "mechanical/R-4705",
            "mechanical/R-4506",
        ),
        formula=_formula,
    )
)

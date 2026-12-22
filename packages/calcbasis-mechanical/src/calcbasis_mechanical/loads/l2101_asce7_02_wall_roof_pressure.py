"""mechanical/L-2101 — external pressure coefficients of walls and flat roofs, ASCE 7-02 Figure 6-6."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._asce7_02 import asce7_02, warn_edition

CALC_ID = "mechanical/L-2101"

WINDWARD, SIDE, ROOF_LOW = 0.8, -0.7, -0.18


def line(x, points):
    """Straight lines between points, constant outside."""
    if x <= points[0][0]:
        return points[0][1]
    for (x1, y1), (x2, y2) in zip(points, points[1:], strict=False):
        if x <= x2:
            return y1 + (y2 - y1) * (x - x1) / (x2 - x1)
    return points[-1][1]


def leeward_wall(ratio):
    """C_p of the leeward wall for L/B."""
    return line(ratio, ((1.0, -0.5), (2.0, -0.3), (4.0, -0.2)))


def area_factor(area):
    """Reduction of the value 1.3 with the area it acts on, m²."""
    return line(area, ((9.3, 1.0), (23.2, 0.9), (92.9, 0.8)))


def roof_suction(ratio, distance, area=0.0):
    """C_p of a roof below 10°, or with wind along the ridge; ratio = h/L, distance = x/h."""
    low = -0.9 if distance <= 1.0 else -0.5 if distance <= 2.0 else -0.3
    high = -1.3 * area_factor(area) if distance <= 0.5 else -0.7
    return line(ratio, ((0.5, low), (1.0, high)))


def _formula(v, ctx):
    warn_edition(ctx)
    length, width, h, x = v["length"], v["width"], v["height"], v["distance"]
    if x > length:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the point on the roof lies {x:g} m from the windward edge, but the building is {length:g} m long.",
            hint="Give a distance of at most the length along the wind.",
        )
    qh, g = v["velocity_pressure"], v["gust_factor"]
    qz = v["windward_velocity_pressure"] or qh
    qi = v["internal_velocity_pressure"] or qh
    inner = qi * v["internal_coefficient"]
    lee = leeward_wall(length / width)
    roof = roof_suction(h / length, x / h, v["roof_area"] or 0.0)
    front, back, side = qz * g * WINDWARD, qh * g * lee, qh * g * SIDE
    return {
        "leeward_coefficient": lee,
        "roof_coefficient": roof,
        "windward_pressure": front,
        "leeward_pressure": back,
        "side_pressure": side,
        "roof_pressure": qh * g * roof,
        "roof_pressure_low": qh * g * ROOF_LOW,
        "along_wind_pressure": front - back,
        "windward_net": front + inner,
        "leeward_net": back - inner,
        "side_net": side - inner,
        "roof_net": qh * g * roof - inner,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Wind pressure on walls and flat roofs, main frame (ASCE 7-02)",
        version="1.0.0",
        summary="External pressure coefficients C_p of the windward, leeward and side walls and of roofs below 10 degrees or with wind along the ridge to ASCE 7-02 Figure 6-6, and the pressures with and without internal pressure.",
        keywords=(
            "ASCE 7-02",
            "external pressure coefficient Cp",
            "MWFRS directional",
            "windward wall",
            "leeward wall",
            "flat roof wind suction",
            "美标风荷载",
            "外压系数",
            "墙面风压",
            "平屋面风吸力",
        ),
        inputs=(
            Param(
                "velocity_pressure",
                "Velocity pressure at the mean roof height (mechanical/L-2007).",
                unit="kN/m^2",
                symbol="q_h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "windward_velocity_pressure",
                "Velocity pressure at the height considered on the windward wall; q_h when left out.",
                unit="kN/m^2",
                symbol="q_z",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "gust_factor",
                "Gust effect factor (mechanical/L-2008 or L-2009).",
                symbol="G",
                default=0.85,
                default_reason="Value of 6.5.8.1 for rigid structures.",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=3.0,
            ),
            Param(
                "length",
                "Plan dimension of the building along the wind.",
                unit="m",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "width",
                "Plan dimension of the building across the wind.",
                unit="m",
                symbol="B",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "height",
                "Mean roof height; eave height for slopes up to 10 degrees.",
                unit="m",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "distance",
                "Distance of the point on the roof from the windward edge.",
                unit="m",
                symbol="x",
                default=0.0,
                default_reason="The windward edge has the largest suction.",
                hard_min=0.0,
            ),
            Param(
                "roof_area",
                "Area over which the roof coefficient of 1.3 acts, for its reduction; no reduction when left out.",
                unit="m^2",
                symbol="A",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "internal_coefficient",
                "Internal pressure coefficient, without sign (mechanical/L-2012).",
                symbol="GC_pi",
                default=0.18,
                default_reason="Enclosed building.",
                hard_min=0.0,
                hard_max=0.55,
            ),
            Param(
                "internal_velocity_pressure",
                "Velocity pressure for the internal pressure; q_h when left out.",
                unit="kN/m^2",
                symbol="q_i",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output(
                "along_wind_pressure",
                "Pressure on the windward and leeward wall together, for the horizontal force.",
                "kN/m^2",
                "p_w-p_l",
            ),
            Output("windward_pressure", "External pressure on the windward wall.", "kN/m^2", "p_w"),
            Output("leeward_pressure", "External pressure on the leeward wall.", "kN/m^2", "p_l"),
            Output("side_pressure", "External pressure on the side walls.", "kN/m^2", "p_s"),
            Output("roof_pressure", "External pressure on the roof at the point, suction case.", "kN/m^2", "p_r"),
            Output(
                "roof_pressure_low",
                "External pressure on the roof with the second coefficient, -0.18.",
                "kN/m^2",
                "p_r2",
            ),
            Output("leeward_coefficient", "External pressure coefficient of the leeward wall.", "1", "C_p,l"),
            Output("roof_coefficient", "External pressure coefficient of the roof at the point.", "1", "C_p,r"),
            Output("windward_net", "Net pressure on the windward wall with internal suction.", "kN/m^2", "p_w,net"),
            Output("leeward_net", "Net pressure on the leeward wall with internal pressure.", "kN/m^2", "p_l,net"),
            Output("side_net", "Net pressure on the side walls with internal pressure.", "kN/m^2", "p_s,net"),
            Output("roof_net", "Net pressure on the roof with internal pressure.", "kN/m^2", "p_r,net"),
        ),
        formulas=(
            "p = q G C_p − q_i GC_pi",
            "C_p = 0.8 (windward), −0.7 (side walls), −0.5, −0.3, −0.2 (leeward, L/B ≤ 1, 2, ≥ 4)",
            "h/L ≤ 0.5: C_p = −0.9 (x ≤ h), −0.5 (x ≤ 2h), −0.3 (beyond)",
            "h/L ≥ 1: C_p = −1.3 (x ≤ h/2), −0.7 (beyond); straight line between h/L = 0.5 and 1",
        ),
        assumptions=(
            "Positive pressure acts towards the surface.",
            "The internal pressure acts on all inner surfaces at once, with either sign.",
        ),
        limitations=(
            "Windward and leeward slopes of roofs of 10 degrees and more with wind normal to the ridge are not covered; take their C_p from Figure 6-6.",
            "The area reduction uses the metric areas of the figure (9.3, 23.2 and 92.9 m²). The figure prints 200 ft² beside 23.2 m², which is 250 ft²; the larger area gives the larger suction and is on the safe side.",
            "The horizontal force must reach the minimum of mechanical/L-2108.",
            "This follows the 2002 edition; compare the rules of the edition your building code adopts.",
        ),
        sources=(
            asce7_02(
                "6.5.11.2, 6.5.12.2, Eq. 6-17 and 6-19, Figure 6-6",
                "Wall coefficients, coefficients of flat roofs and roofs with wind along the ridge, and the area reduction of the value 1.3.",
            ),
        ),
        related=(
            "mechanical/L-2007",
            "mechanical/L-2008",
            "mechanical/L-2012",
            "mechanical/L-2105",
            "mechanical/L-2108",
        ),
        formula=_formula,
    )
)

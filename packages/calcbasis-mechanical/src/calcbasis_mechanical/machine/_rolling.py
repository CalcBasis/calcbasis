"""Contact geometry and shared sources of the load ratings of rolling bearings (M-3003, M-3004, M-3105)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Param, Source

from ._contact import hertz_ellipse
from ._drive import positive

ZARETSKY = Source(
    title="Zaretsky, E. V.: Rolling Bearing Life Prediction, Theory, and Application (NASA/TP-2013-215305/REV1)",
    publisher="NASA, 2016",
    license_status="public_domain",
    section="equations 53a to 53i, tables I and II",
    url="https://ntrs.nasa.gov/api/citations/20160013905/downloads/20160013905.pdf",
    note="Read for the formulas of the dynamic load rating and for the values of f_cm in the standards of 1990.",
)
MORALES = Source(
    title="Morales-Espejel, G. E.; Gabelli, A.: Rolling Bearings: Ratings (C, C_0 and P_u), Power Transmission Engineering",
    publisher="Power Transmission Engineering, December 2020",
    license_status="cite_only",
    section="Fatigue load limit and table 3",
    url="https://ik.imagekit.io/agmamedia/issues/1220/bearings-rating.pdf",
    note="Gives the factors of ISO 281:2007, annex B, which itself was not read, and the ratings of three bearings that "
    "serve as verification cases.",
)
STEEL = 207000.0 / (1.0 - 0.3**2)  # E' in MPa for E = 2.07·10⁵ MPa and ν = 0.3, the values behind ISO 76


def ball_loads(pressure: float, ball: float, gamma: float, inner: float, outer: float | None) -> tuple[float, float]:
    """Loads (N) of one ball at which the inner and the outer contact reach the pressure (MPa).

    inner and outer are groove radii over the ball diameter; outer None is the sphere of a self-aligning bearing.
    """
    loads = []
    for side, groove in ((-1.0, inner), (1.0, outer)):
        rolling = 2.0 / ball - side * 2.0 * gamma / (ball * (1.0 + side * gamma))
        across = rolling if groove is None else 2.0 / ball - 1.0 / (groove * ball)
        peak = hertz_ellipse(1000.0, STEEL, min(across, rolling), max(across, rolling))[2]
        loads.append(1000.0 * (pressure / peak) ** 3)
    return loads[0], loads[1]


def roller_loads(pressure: float, roller: float, gamma: float, length: float) -> tuple[float, float]:
    """The same for a roller in line contact with the inner and the outer ring."""
    return tuple(
        2.0 * math.pi * length * pressure**2 * roller * (1.0 + side * gamma) / (2.0 * STEEL) for side in (-1.0, 1.0)
    )


def geometry_ratio(calc_id: str, v) -> float:
    """γ = D·cos α/d_m, or D/d_m of a thrust bearing with 90°."""
    angle = v["contact_angle"]
    gamma = v["element_diameter"] * (1.0 if angle == 90.0 else math.cos(math.radians(angle))) / v["pitch_diameter"]
    if v["pitch_diameter"] <= v["element_diameter"] or gamma >= 0.9:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: rolling elements of {v['element_diameter']:g} mm do not fit on a pitch circle of "
            f"{v['pitch_diameter']:g} mm.",
            hint="pitch_diameter is the diameter of the circle through the middles of the rolling elements, about the "
            "mean of bore and outside diameter.",
        )
    return gamma


def elements_fit(calc_id: str, v) -> None:
    room = math.pi / math.asin(v["element_diameter"] / v["pitch_diameter"])
    if v["elements"] > room * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{calc_id}: {v['elements']:g} rolling elements do not fit in one row; there is room for {int(room)}.",
            hint="elements is the number in one row. Give the rows separately.",
        )


def groove(name: str, text: str, symbol: str, default: float, reason: str) -> Param:
    return Param(
        name,
        text,
        symbol=symbol,
        default=default,
        default_reason=reason,
        hard_min=0.505,
        hard_max=0.7,
        range_reason="the groove has to be a little wider than the ball",
    )


ELEMENT = positive("element_diameter", "Diameter of the balls, or the mean diameter of the rollers.", "mm", "D_w")
PITCH = positive("pitch_diameter", "Diameter of the circle through the middles of the rolling elements.", "mm", "d_m")
ELEMENTS = Param(
    "elements",
    "Number of rolling elements in one row; for a thrust bearing those that carry in one direction.",
    symbol="Z",
    required=True,
    hard_min=3.0,
    whole=True,
)
ROWS = Param(
    "rows",
    "Number of rows.",
    symbol="i",
    default=1.0,
    default_reason="single-row bearing",
    hard_min=1.0,
    hard_max=8.0,
    whole=True,
)
ANGLE = Param(
    "contact_angle",
    "Nominal contact angle: 0° for deep groove ball and cylindrical roller bearings, 90° for flat thrust bearings.",
    unit="deg",
    symbol="α",
    default=0.0,
    default_reason="radial contact",
    hard_min=0.0,
    hard_max=90.0,
)
ROLLER_LENGTH = positive(
    "roller_length",
    "Length of the roller that touches the raceway, without the chamfers.",
    "mm",
    "L_we",
    required=False,
)

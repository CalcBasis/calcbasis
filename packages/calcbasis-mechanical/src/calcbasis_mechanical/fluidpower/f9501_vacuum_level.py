"""mechanical/F-9501 — vacuum level in percent, bar below the atmosphere and absolute pressure."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import MECHANICS, exactly_one

CALC_ID = "mechanical/F-9501"

SCHMALZ_UNITS = Source(
    title="Vacuum knowledge: measurement units for vacuum data",
    publisher="J. Schmalz GmbH",
    license_status="method_cited",
    url="https://www.schmalz.com/en/vacuum-knowledge/basic-knowledge/measurement-units-for-vacuum-data",
    note="Read for the units in use: absolute pressure in mbar and the relative value in percent, and "
    "1 bar = 750.06 mm Hg.",
)
OC_TABLE = Source(
    title="Vacuum conversion table",
    publisher="Orange Coast Pneumatics",
    license_status="method_cited",
    url="https://www.ocpneumatics.com/vacuum-conversion-table",
    note="Read for the rows used as verification cases, such as 60 % = 17.95 inHg = 405.2 mbar = 304 Torr.",
)
TORR_PER_BAR = 760.0 / 1.01325
INHG_PER_BAR = 1.0e5 / 3386.389  # inch of mercury at 0 °C
_WAYS = ("vacuum", "vacuum_percent", "absolute_pressure")


def _formula(v, ctx):
    given = exactly_one(CALC_ID, v, _WAYS, "Read off which kind of value your gauge or data sheet shows.")
    ambient = v["ambient_pressure"]
    if given == "vacuum":
        below = v["vacuum"]
    elif given == "vacuum_percent":
        below = v["vacuum_percent"] * ambient
    else:
        below = ambient - v["absolute_pressure"]
    if below > ambient * (1.0 + 1e-12) or below < 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the value lies outside the range from the atmosphere to a full vacuum. No result is returned.",
            hint="At altitude give the real ambient pressure; check the unit and whether the value is absolute.",
        )
    absolute = max(ambient - below, 0.0)
    return {
        "vacuum_level": below,
        "vacuum_share": below / ambient,
        "absolute": 1000.0 * absolute,
        "vacuum_mercury": below * INHG_PER_BAR,
        "absolute_torr": absolute * TORR_PER_BAR,
        "holding_pressure": 10.0 * below,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Vacuum level conversion: percent, gauge vacuum and absolute pressure",
        version="1.0.0",
        summary=(
            "Converts a vacuum between percent, the pressure below the atmosphere that a gauge shows, and the absolute "
            "pressure, also in inches of mercury and Torr, at sea level or at the air pressure of your site."
        ),
        keywords=(
            "vacuum percent",
            "vacuum conversion",
            "inHg to mbar",
            "Torr",
            "absolute pressure",
            "gauge vacuum",
            "vacuum at altitude",
            "真空度",
            "真空度百分比",
            "绝对压力",
            "相对真空度",
            "英寸汞柱",
            "负压",
        ),
        inputs=(
            Param(
                "vacuum",
                "Pressure below the atmosphere, as a positive number: 0.6 bar for -0.6 bar on the gauge. 18 inHg "
                "works as well.",
                unit="bar",
                symbol="p_v",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "vacuum_percent",
                "Vacuum as a share of the ambient pressure, 0 to 1, or in percent with the unit %.",
                symbol="x_v",
                required=False,
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "absolute_pressure",
                "Pressure that is left, counted from a full vacuum.",
                unit="bar",
                symbol="p_abs",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "ambient_pressure",
                "Air pressure at the site, absolute.",
                unit="bar",
                symbol="p_atm",
                required=False,
                default=1.01325,
                default_reason="standard atmosphere at sea level",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=0.5,
                soft_max=1.1,
                range_reason="the air pressure lies between about 0.54 bar at 5000 m and 1.05 bar",
            ),
        ),
        outputs=(
            Output("vacuum_level", "Pressure below the atmosphere.", "bar", "p_v"),
            Output("vacuum_share", "Vacuum as a share of the ambient pressure.", "1", "x_v"),
            Output("absolute", "Absolute pressure.", "mbar", "p_abs"),
            Output("vacuum_mercury", "Pressure below the atmosphere in inches of mercury.", "inHg", "p_Hg"),
            Output("absolute_torr", "Absolute pressure in Torr (mm of mercury).", "torr", "p_T"),
            Output("holding_pressure", "Force the vacuum gives on each square centimetre.", "N/cm**2", "f"),
        ),
        formulas=("p_v = p_atm − p_abs", "x_v = p_v/p_atm", "p_abs = p_atm·(1 − x_v)"),
        assumptions=("The gauge shows the difference to the ambient pressure of the site.",),
        limitations=(
            "The same percentage holds less at altitude, because less air pressure is there to push.",
            "Some makers count percent from 1 bar instead of the real ambient pressure.",
        ),
        sources=(SCHMALZ_UNITS, OC_TABLE, MECHANICS),
        related=("mechanical/F-9502", "mechanical/F-9503", "mechanical/F-9504"),
        formula=_formula,
    )
)

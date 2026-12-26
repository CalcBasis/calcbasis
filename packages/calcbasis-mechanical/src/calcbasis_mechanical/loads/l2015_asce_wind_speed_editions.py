"""mechanical/L-2015 — wind speed of older and newer editions of ASCE 7: V_ult and V_asd."""

from __future__ import annotations

from math import sqrt

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._asce7_02 import asce7_02

CALC_ID = "mechanical/L-2015"


def _formula(v, ctx):
    speed, importance = v["wind_speed"], v["importance"]
    if v["basis"] == "ultimate":
        if importance is not None:
            raise CalcError(
                "conflicting_inputs",
                "An ultimate wind speed already holds the risk category of the building.",
                hint="Leave the importance factor out, or choose the basis nominal.",
            )
        ultimate, nominal = speed, speed * sqrt(0.6)
        equal = speed / sqrt(1.6)
    else:
        nominal, ultimate = speed, speed / sqrt(0.6)
        equal = speed * sqrt(1.6 * (importance or 1.0))
    return {
        "ultimate_speed": ultimate,
        "nominal_speed": nominal,
        "equal_strength_speed": equal,
        "nominal_pressure_ratio": 0.6,
        "strength_load_ratio": (ultimate**2 / (1.6 * nominal**2 * (importance or 1.0))),
    }


register(
    Calculation(
        id=CALC_ID,
        name="ASCE 7 wind speeds of old and new editions",
        version="1.0.0",
        summary="Converts between the ultimate wind speed of ASCE 7-10 and later (load factor 1.0) and the nominal speed of ASCE 7-05 and earlier (load factor 1.6), with the code formula V_asd = V_ult √0.6 and with equal factored loads.",
        keywords=(
            "ultimate wind speed to nominal wind speed",
            "Vult to Vasd",
            "ASCE 7-10 ASCE 7-05 wind speed conversion",
            "allowable stress design wind speed",
            "strength level wind speed",
            "wind load factor 1.0W 0.6W 1.6W",
            "美标 新旧风速换算",
            "极限风速 名义风速",
            "ASCE 7 版本 风速",
        ),
        inputs=(
            Param(
                "wind_speed",
                "Basic wind speed, 3-second gust at 33 ft in open country.",
                unit="mph",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "basis",
                "ultimate: from the maps of ASCE 7-10 and later. nominal: from the map of ASCE 7-05 and earlier, or an allowable stress speed.",
                kind="choice",
                choices=("ultimate", "nominal"),
            ),
            Param(
                "importance",
                "Importance factor for wind of the old edition, for a nominal speed only. Taken as 1.0 when left out.",
                symbol="I",
                required=False,
                hard_min=0.5,
                hard_max=1.5,
            ),
        ),
        outputs=(
            Output("ultimate_speed", "Ultimate wind speed by the code formula.", "mph", "V_ult"),
            Output("nominal_speed", "Nominal (allowable stress) wind speed by the code formula.", "mph", "V_asd"),
            Output(
                "equal_strength_speed",
                "Speed of the other kind that gives the same factored load as the speed entered.",
                "mph",
                "V_eq",
            ),
            Output(
                "nominal_pressure_ratio",
                "Pressure at the nominal speed divided by that at the ultimate speed.",
                "1",
                "r_p",
            ),
            Output(
                "strength_load_ratio",
                "Factored load of the new edition at V_ult divided by that of the old edition at V_asd.",
                "1",
                "r_w",
            ),
        ),
        formulas=(
            "V_asd = V_ult √0.6",
            "V_eq = V_ult/√1.6, or V_asd √(1.6 I)",
            "r_p = (V_asd/V_ult)² = 0.6",
            "r_w = 1.0 V_ult² / (1.6 I V_asd²)",
        ),
        assumptions=("Pressure grows with the square of the wind speed, with all other factors the same.",),
        limitations=(
            "The maps differ between editions. For a design, read the speed from the map of the edition in force; use this to compare or to choose products rated by the other speed.",
            "Changes of the pressure coefficients between editions are not covered.",
        ),
        sources=(
            Source(
                title="Florida Building Code 2010, wind load provisions (information sheet, January 2012)",
                publisher="Florida Building Commission",
                license_status="method_cited",
                year=2012,
                section="Equation 16-32 and the load combinations",
                note="V_asd = V_ult √0.6; wind enters with 1.0W for strength design and 0.6W for allowable stress design. Read from the sheet on floridabuilding.org.",
            ),
            asce7_02("2.3.2", "Load factor of 1.6 on wind in strength design with the nominal speed."),
            Source(
                title="Equal factored loads",
                publisher="CalcBasis",
                license_status="public_domain",
                note="V_eq follows from 1.0 V_ult² = 1.6 I V²: own derivation.",
            ),
        ),
        related=("mechanical/L-2007", "mechanical/L-2013", "mechanical/L-1001"),
        formula=_formula,
    )
)

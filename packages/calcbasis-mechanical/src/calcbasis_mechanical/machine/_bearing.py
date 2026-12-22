"""Shared source, inputs and life arithmetic of the rolling bearing calculations (M-30xx, M-31xx)."""

from __future__ import annotations

import math

from calcbasis import Param, Source


def iso_281(section: str, note: str) -> Source:
    return Source(
        title="ISO 281:1990 with amendments 1 and 2, Rolling bearings - Dynamic load ratings and rating life",
        publisher="ISO; read as the identical Indian Standard IS 3824:2002",
        license_status="method_cited",
        section=section,
        url="https://law.resource.org/pub/in/bis/S01/is.3824.2002.pdf",
        note=note + " ISO 281:2007 replaced this edition and was not read.",
    )


# life exponent p of L_10 = (C/P)^p
EXPONENT = {"ball": 3.0, "roller": 10.0 / 3.0}
WEIBULL_SLOPE = 1.5

BEARING_TYPE = Param(
    "bearing_type",
    "ball: ball bearings (exponent 3). roller: cylindrical, tapered, spherical and needle roller bearings "
    "(exponent 10/3).",
    kind="choice",
    choices=("ball", "roller"),
)
EQUIVALENT_LOAD = Param(
    "equivalent_load",
    "Dynamic equivalent load of the bearing, P = X·F_r + Y·F_a (the radial load itself when there is no axial load).",
    unit="kN",
    symbol="P",
    hard_min=0.0,
    hard_min_exclusive=True,
)


def positive(name: str, text: str, unit: str, symbol: str, required: bool = False) -> Param:
    return Param(
        name, text, unit=unit, symbol=symbol, required=required, hard_min=0.0, hard_min_exclusive=True
    )  # fmt: skip


def life_hours(million_revolutions: float, speed: float) -> float:
    return million_revolutions * 1e6 / (60.0 * speed)


def reliability_factor(reliability: float) -> float:
    """Life adjustment factor a_1 for a reliability in percent (ISO 281:1990/Amd 2, equation A.1)."""
    return (math.log(100.0 / reliability) / math.log(100.0 / 90.0)) ** (1.0 / WEIBULL_SLOPE)


def heavy_load_warning(ctx, load: float, rating: float) -> None:
    if load > 0.5 * rating:
        ctx.warn(
            "heavy_load",
            f"The load is {load / rating * 100:.0f} % of the dynamic load rating. Above 50 % (or above the static "
            "rating C_0, if that is lower) plastic deformation at the contacts can make the life formula "
            "invalid; ask the bearing maker.",
        )

"""Shared pieces for the calculations that follow ASCE 7-02 (the 2002 edition)."""

from __future__ import annotations

from math import atan, degrees

from calcbasis import CalcError, Source

FT = 0.3048  # m
PSF = 0.45359237 * 9.80665 / FT**2 / 1000.0  # kN/m²
PCF = PSF / FT  # kN/m³

OCCUPANCY = {"I": 0.8, "II": 1.0, "III": 1.1, "IV": 1.2}  # Table 7-4, snow importance factor
THERMAL = {  # Table 7-3
    "heated": 1.0,
    "just_above_freezing_or_cold_ventilated": 1.1,
    "unheated_or_below_freezing": 1.2,
    "heated_greenhouse": 0.85,
}
SURFACES = ("slippery", "other")


def asce7_02(section: str, note: str) -> Source:
    return Source(
        title="SEI/ASCE 7-02, Minimum Design Loads for Buildings and Other Structures (2002 edition)",
        publisher="American Society of Civil Engineers",
        license_status="method_cited",
        section=section,
        note=note + " Read from a copy of the 2002 edition; later editions were not read.",
    )


def warn_edition(ctx) -> None:
    ctx.warn(
        "edition_2002",
        "This follows ASCE 7-02. Later editions changed parts of these rules and their numbering; check the "
        "edition that your building code adopts.",
    )


def ridge_limit(eave_to_ridge: float) -> float:
    """Slope 70/W + 0.5 in degrees, W in ft (7.3.4, 7.5.1 and 7.6.1); the argument is in m."""
    return 70.0 / (eave_to_ridge / FT) + 0.5


HALF_ON_12 = degrees(atan(0.5 / 12.0))  # 1/2 in. per ft, 2.38°


def snow_density(ground: float) -> float:
    """Eq. 7-4: γ = 0.13 p_g + 14 ≤ 30 lb/ft³; in and out in kN/m² and kN/m³."""
    return min(0.13 * ground / PSF + 14.0, 30.0) * PCF


def drift_height(fetch: float, ground: float) -> float:
    """Equation in Figure 7-9, with l_u of at least 25 ft; m and kN/m² in, m out."""
    length = max(fetch / FT, 25.0)
    return max(0.43 * length ** (1.0 / 3.0) * (ground / PSF + 10.0) ** 0.25 - 1.5, 0.0) * FT


def slope_break(thermal: str, surface: str, ventilated: bool, r_value: float | None) -> float:
    """Slope in degrees up to which C_s = 1 (Figure 7-2)."""
    ct = THERMAL[thermal]
    slippery = surface == "slippery"
    if ct > 1.15:
        return 15.0 if slippery else 45.0
    if ct > 1.0:
        return 10.0 if slippery else 37.5
    if slippery and r_value is not None and r_value >= (3.5 if ventilated else 5.3):
        return 5.0
    return 30.0


def slope_factor(slope: float, start: float) -> float:
    """C_s: 1 up to the break, straight line to 0 at 70°."""
    if slope <= start:
        return 1.0
    return max(0.0, 1.0 - (slope - start) / (70.0 - start))


def check_flat_load(calc_id: str, flat: float, ground: float) -> None:
    if ground == 0.0 and flat > 0.0:
        raise CalcError(
            "conflicting_inputs",
            f"{calc_id}: there is roof snow but the ground snow load is zero.",
            hint="Give the ground snow load p_g of the site.",
        )

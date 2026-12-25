"""mechanical/H-9109 — thin film heater."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from ._common import own, positive, scope_error

CALC_ID = "mechanical/H-9109"


FILM_GUIDE = Source(
    title="NASA Passive Thermal Control Engineering Guidebook, revision 5.1",
    publisher="National Aeronautics and Space Administration",
    year=2024,
    license_status="public_domain",
    section="Section 5.2, table 7",
    url="https://ntrs.nasa.gov/api/citations/20220006584/downloads/NASAPassiveThermalGuidebookv5%201Public.pdf",
    note="Read for the duty cycles of 70 % and 80 %, for the choice of voltage and tolerance and for the guidance on watt "
    "density; the limits by mounting are those that the table gives from Boeing and, over voids, from JPL.",
)
OHM = own("Ohm's law with tolerances", "The worst combinations of voltage and resistance are taken for each result.")
INCH = 6.4516  # cm²/in²
ALLOWED = {"thin_or_curved": 2.25 / INCH, "thick_plate": 4.5 / INCH, "heat_pipe": 9.0 / INCH, "over_voids": 0.5}


def _formula(v, ctx):
    low, high = v["lowest_voltage"], v["highest_voltage"]
    high = low if high is None else high
    if high < low:
        raise scope_error(CALC_ID, "the highest voltage is below the lowest.", "Exchange them.")
    spread = v["resistance_tolerance"]
    resistance = v["resistance"]
    if resistance is None:
        resistance = low**2 * v["duty_cycle"] / v["needed_power"] / (1.0 + spread)
    least = low**2 / (resistance * (1.0 + spread))
    largest = high**2 / (resistance * (1.0 - spread))
    duty, density, allowed = v["needed_power"] / least, largest / v["heater_area"], ALLOWED[v["mounting"]]
    if duty > 1.0 + 1e-9:
        ctx.warn("too_weak", "At the lowest voltage the heater gives less than the heat needed, even when always on.")
    elif duty > v["duty_cycle"] + 1e-9:
        ctx.warn("little_margin", "The heater is on for longer than the duty cycle allows.")
    if density > allowed * (1.0 + 1e-9):
        ctx.warn("dense", "The watt density is above the guidance for this mounting: take a larger film.")
    elif density > 3.5 / INCH:
        ctx.warn("above_practice", "The watt density is above the general advice of 3.5 W/in² (0.54 W/cm²).")
    return {
        "nominal_resistance": resistance,
        "least_power": least,
        "largest_power": largest,
        "largest_duty_cycle": duty,
        "largest_current": high / (resistance * (1.0 - spread)),
        "watt_density": density,
        "allowed_density": allowed,
        "utilization": density / allowed,
        "needed_area": largest / allowed,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Film heater: power, resistance and watt density",
        version="1.0.0",
        summary=(
            "Resistance and power of a thin film heater for a needed heat, with a margin on its duty cycle and "
            "over the range of the supply voltage, and its watt density against the guidance for the way it is "
            "mounted."
        ),
        keywords=(
            "Kapton film heater sizing",
            "polyimide heater watt density",
            "thin film heater resistance",
            "heater duty cycle margin",
            "flexible heater power density",
            "spacecraft heater sizing",
            "薄膜加热片功率",
            "聚酰亚胺加热片",
            "加热片功率密度",
            "加热膜电阻计算",
            "加热占空比",
        ),
        inputs=(
            positive("needed_power", "Heat needed on average to hold the temperature.", "W", "P_n"),
            positive("heater_area", "Heated area of the film.", "cm**2", "A"),
            positive("lowest_voltage", "Lowest supply voltage.", "V", "V_1"),
            positive(
                "highest_voltage", "Highest supply voltage; the lowest one when left out.", "V", "V_2", required=False
            ),
            Param(
                "duty_cycle",
                "Largest share of the time that the heater may be on.",
                unit="1",
                symbol="d",
                hard_min=0.05,
                hard_max=1.0,
                default=0.7,
                default_reason="70 %, the rule of NASA Goddard; MIL-STD-1540 allows 80 %",
            ),
            Param(
                "resistance_tolerance",
                "Tolerance of the resistance.",
                unit="1",
                symbol="e",
                hard_min=0.0,
                hard_max=0.5,
                default=0.0,
                default_reason="none",
            ),
            positive(
                "resistance",
                "Resistance of a heater at hand; without it the largest suitable one is worked out.",
                "ohm",
                "R_g",
                required=False,
            ),
            Param(
                "mounting",
                "Thin or curved: plate below 0.76 mm, honeycomb with a face sheet below 0.25 mm, curved parts or strong temperature cycles. Thick: plate or face sheet above that. Heat pipe: bonded to one, without strong cycles. Voids: film over gaps.",
                kind="choice",
                choices=("thin_or_curved", "thick_plate", "heat_pipe", "over_voids"),
            ),
        ),
        outputs=(
            Output("nominal_resistance", "Resistance of the heater.", "ohm", "R"),
            Output("least_power", "Power at the lowest voltage and the highest resistance.", "W", "P_1"),
            Output("largest_power", "Power at the highest voltage and the lowest resistance.", "W", "P_2"),
            Output("largest_duty_cycle", "Share of the time that it is on at the least power.", "1", "d_1"),
            Output("largest_current", "Highest current.", "A", "I"),
            Output("watt_density", "Largest power over the heated area.", "W/cm**2", "w"),
            Output("allowed_density", "Guidance for the mounting.", "W/cm**2", "w_a"),
            Output("utilization", "Watt density over the guidance.", "1", "u"),
            Output("needed_area", "Heated area at which the guidance is met.", "cm**2", "A_n"),
        ),
        formulas=(
            "R = V_1²·d/[P_n·(1 + e)], or R = R_g",
            "P_1 = V_1²/[R·(1 + e)], d_1 = P_n/P_1",
            "P_2 = V_2²/[R·(1 − e)], I = V_2/[R·(1 − e)]",
            "w = P_2/A, u = w/w_a, A_n = P_2/w_a",
            ("w_a = 2.25 W/in² (thin_or_curved), 4.5 W/in² (thick_plate), 9 W/in² (heat_pipe), 0.5 W/cm² (over_voids)"),
        ),
        assumptions=(
            (
                "The supply is direct current or the root mean square of alternating current; the resistance does not "
                "change with the temperature."
            ),
            "The heat needed is known, for example from a balance of losses.",
        ),
        limitations=(
            (
                "The guidance comes from makers and users and is not a limit of a standard: the data sheet of the "
                "heater decides."
            ),
            (
                "General advice of the same source: below 3.5 W/in² (0.54 W/cm²) where possible; above 5 W/in² (0.78 "
                "W/cm²) glue around the edge and aluminum tape over the film; above 7 W/in² (1.1 W/cm²) heat sink "
                "plates on both sides."
            ),
            "The adhesive limits the temperature, and a bubble under the film can burn it out.",
        ),
        sources=(
            FILM_GUIDE,
            OHM,
        ),
        related=(
            "mechanical/H-1401",
            "mechanical/H-5101",
            "mechanical/H-8203",
            "mechanical/H-9104",
        ),
        formula=_formula,
    )
)

"""mechanical/N-7010 — length and spacing of a heating cable."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import JGJ_142_CABLE

CALC_ID = "mechanical/N-7010"


def _formula(v, ctx):
    length = (1.0 + v["downward_share"]) * v["safety_factor"] * v["upward_heat"] / v["linear_power"]
    spacing = 1000.0 * v["cable_area"] / length
    power = length * v["linear_power"]
    current = power / v["voltage"]
    if spacing < 100.0:
        ctx.warn(
            "close_spacing",
            "The spacing is under the 100 mm that clause 3.7.1 sets; take a cable of a smaller linear power.",
        )
    if spacing > 300.0:
        ctx.warn("wide_spacing", "The spacing is over 300 mm, which leaves the floor uneven in temperature.")
    out = {
        "cable_length": length,
        "spacing": spacing,
        "total_power": power,
        "power_per_area": power / v["cable_area"],
        "current": current,
    }
    if v["rated_current"] is not None:
        out["loops"] = math.ceil(current / v["rated_current"])
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Length and spacing of a heating cable in a floor (JGJ 142)",
        version="1.0.0",
        summary=(
            "Length a heating cable has to have and the spacing it is laid at, after clause 3.7.2 of JGJ 142: the "
            "heat the floor gives upwards raised by the share that goes downwards and by the factor for furniture "
            "that stands on the floor, over the power of a metre of the cable, with the spacing that this length "
            "makes on the area that carries it."
        ),
        keywords=(
            "heating cable length",
            "cable spacing",
            "electric floor heating",
            "downward heat of a heated floor",
            "linear power of a cable",
            "加热电缆长度",
            "布线间距",
            "发热电缆",
            "向下传热比例",
            "线功率",
        ),
        inputs=(
            Param(
                "upward_heat",
                "Heat the floor has to give upwards into the room, from clause 3.4.5.",
                unit="W",
                symbol="Q_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "downward_share",
                "Share of the power of the cable that goes downwards, from table 3.7.2. With a board of expanded polystyrene: 0.16 under tiles, 0.21 under a plastic covering, 0.23 under a wooden floor, 0.27 under a carpet. With foamed cement: 0.15, 0.21, 0.23 and 0.26.",
                unit="1",
                symbol="δ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.6,
                default=0.16,
                default_reason="a board of expanded polystyrene under tiles",
            ),
            Param(
                "safety_factor",
                "Factor for the furniture and the other things that stand on the floor and cover part of it.",
                unit="1",
                symbol="β",
                hard_min=1.0,
                hard_max=2.0,
                default=1.1,
                default_reason="a floor that is mostly free",
            ),
            Param(
                "linear_power",
                "Power of a metre of the cable at its rated resistance, from the product.",
                unit="W/m",
                symbol="P_x",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=60.0,
            ),
            Param(
                "cable_area",
                "Area of the floor that carries the cable.",
                unit="m**2",
                symbol="F_r",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "voltage",
                "Voltage the cable runs on, to report the current.",
                unit="V",
                symbol="U",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1000.0,
                default=220.0,
                default_reason="a single phase supply",
            ),
            Param(
                "rated_current",
                "Rated current of the thermostat, to report how many loops the room needs.",
                unit="A",
                symbol="I_n",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
                required=False,
            ),
        ),
        outputs=(
            Output("cable_length", "Length of cable the room needs.", "m", "L"),
            Output("spacing", "Spacing the cable is laid at.", "mm", "S"),
            Output("total_power", "Power of the cable.", "W", "P"),
            Output("power_per_area", "Power per m² of the floor that carries the cable.", "W/m**2", "p_a"),
            Output("current", "Current the cable draws.", "A", "I"),
            Output(
                "loops",
                "Loops the room needs so that none of them passes the rated current of the thermostat.",
                "1",
                "n",
            ),
        ),
        formulas=(
            "L ≥ (1 + δ)·β·Q_1/P_x",
            "S ≈ 1000·F_r/L",
            "P = L·P_x",
            "I = P/U",
        ),
        assumptions=(
            "The cable gives its rated linear power along the whole of its length.",
            (
                "The spacing follows from the length laid out over the area, so the cable is laid in parallel runs of "
                "the same spacing, as clause 3.7.4 advises."
            ),
            (
                "The heat that goes downwards is the share of table 3.7.2, which was measured with the cable at 45 °C "
                "and a spacing of 200 mm."
            ),
        ),
        limitations=(
            (
                "The spacing must not fall under 100 mm, which clause 3.7.1 sets so that the runs do not touch. Where "
                "it does, a cable of a smaller linear power is needed."
            ),
            (
                "The cable keeps 100 mm from the inside face of an outside wall and 200 to 300 mm from an inside "
                "wall, which this calculation does not check."
            ),
            (
                "The shares of table 3.7.2 hold for the thicknesses the note of the table names: 20 mm of insulation "
                "with 40 mm of filling for expanded polystyrene, 40 mm with 35 mm for foamed cement. Another build-up "
                "sends another share downwards."
            ),
            (
                "The length that comes out has to be rounded to a length the product is made in, and the spacing "
                "worked out again from it."
            ),
            (
                "The loops only follow from the current. The largest power and the largest length of one cable of the "
                "product also hold, as clause 3.7.3 says."
            ),
        ),
        sources=(JGJ_142_CABLE,),
        related=(
            "mechanical/N-7001",
            "mechanical/N-2007",
            "mechanical/N-2008",
            "mechanical/N-7002",
        ),
        formula=_formula,
    )
)

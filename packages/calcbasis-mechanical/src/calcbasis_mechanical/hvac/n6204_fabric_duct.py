"""mechanical/N-6204 — holes of a fabric duct."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import NPTEL_JETS, own

CALC_ID = "mechanical/N-6204"


def _formula(v, ctx):
    pressure, density = v["static_pressure"], v["density"]
    velocity = v["discharge"] * math.sqrt(2.0 * pressure / density)
    flow = v["flow"]
    free = flow / (3600.0 * velocity)
    hole = math.pi * (v["hole_diameter"] / 1000.0) ** 2 / 4.0
    holes = free / hole
    duct_area = math.pi * v["diameter"] ** 2 / 4.0
    duct_velocity = flow / (3600.0 * duct_area)
    end = pressure + density * duct_velocity**2 / 2.0
    out = {
        "hole_velocity": velocity,
        "free_area": free,
        "holes": holes,
        "pitch": 1000.0 * v["rows"] * v["length"] / holes,
        "duct_velocity": duct_velocity,
        "throw": 7.41 * velocity * math.sqrt(hole) / 0.5,
        "end_excess": math.sqrt(end / pressure),
        "end_pressure": end,
        "flow_per_length": flow / v["length"],
    }
    if duct_velocity > 10.0:
        ctx.warn(
            "fast_duct",
            "The air goes down the duct faster than 10 m/s, so much velocity pressure turns back into static "
            "pressure at the end and the far holes give far more air than the near ones.",
        )
    if out["pitch"] < 2.0 * v["hole_diameter"]:
        ctx.warn(
            "holes_touch",
            "The holes come closer together than twice their own diameter, so they no longer act as separate "
            "holes and the fabric is weakened.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Fabric duct supply: the holes along it, the static pressure it needs and how even the air comes out",
        version="1.0.1",
        summary=(
            "Fabric duct that gives its air out through rows of small holes: the free area the holes have to make "
            "up for the static pressure the duct is held at, the number and the spacing of the holes along its "
            "length, the throw of the row of jets, and how much more air the far end gives than the near end when "
            "the static pressure rises along the duct as the air slows down."
        ),
        keywords=(
            "fabric duct",
            "textile duct",
            "air sock",
            "orifice flow from a duct",
            "even supply along a duct",
            "织物风管",
            "布风管",
            "孔口送风",
            "静压均匀性",
            "条缝送风",
        ),
        inputs=(
            Param(
                "flow",
                "Air the duct supplies in all.",
                unit="m**3/h",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1e6,
            ),
            Param(
                "length",
                "Length of the duct that has holes in it.",
                unit="m",
                symbol="l",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=200.0,
            ),
            Param(
                "diameter",
                "Diameter of the duct.",
                unit="m",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=3.0,
            ),
            Param(
                "static_pressure",
                "Static pressure the duct is held at where the air comes in.",
                unit="Pa",
                symbol="p_s",
                hard_min=20.0,
                hard_max=10000.0,
                default=120.0,
                default_reason="a usual fabric duct",
            ),
            Param(
                "hole_diameter",
                "Diameter of one hole.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
                default=8.0,
                default_reason="a usual fabric duct",
            ),
            Param(
                "discharge",
                "Discharge coefficient of a hole in the fabric.",
                unit="1",
                symbol="μ",
                hard_min=0.3,
                hard_max=1.0,
                default=0.65,
                default_reason="a hole cut in woven fabric",
            ),
            Param(
                "rows",
                "Rows of holes along the duct.",
                symbol="m",
                hard_min=1.0,
                hard_max=12.0,
                whole=True,
                default=2.0,
                default_reason="the two rows that a duct over an aisle usually has",
            ),
            Param(
                "density",
                "Density of the air.",
                unit="kg/m**3",
                symbol="ρ",
                hard_min=0.5,
                hard_max=2.0,
                default=1.2,
                default_reason="air at about 20 °C at sea level",
            ),
        ),
        outputs=(
            Output("hole_velocity", "Velocity of the air in a hole.", "m/s", "v_0"),
            Output("free_area", "Free area the holes make up in all.", "m**2", "A_0"),
            Output("holes", "Holes that are needed in all.", "1", "n"),
            Output("pitch", "Spacing of the holes along one row.", "mm", "s"),
            Output("duct_velocity", "Velocity in the duct where the air comes in.", "m/s", "v_d"),
            Output("throw", "How far one jet carries before it falls to 0.5 m/s.", "m", "x"),
            Output("end_excess", "How much more air a hole at the far end gives than one at the near end.", "1", "k_e"),
            Output(
                "end_pressure",
                "Static pressure at the far end, with the velocity pressure turned back into static pressure.",
                "Pa",
                "p_e",
            ),
            Output("flow_per_length", "Air the duct gives out for every metre of its length.", "m**3/(h*m)", "q_l"),
        ),
        formulas=(
            "v_0 = μ·√(2·p_s/ρ), A_0 = L/(3600·v_0)",
            "n = A_0/(π·d²/4), s = 1000·m·l/n",
            "p_e = p_s + ρ·v_d²/2, k_e = √(p_e/p_s)",
            "x = 7.41·v_0·√(π·d²/4)/0.5",
        ),
        assumptions=(
            (
                "The whole static pressure in the duct drives the air through the holes, with the discharge "
                "coefficient of the fabric."
            ),
            (
                "At the far end the duct is closed and the air has stopped, so all the velocity pressure of the inlet "
                "has turned back into static pressure, less what friction takes. The excess at the end is the most it "
                "can be."
            ),
            "Every hole is the same size and the rows are spread evenly along the duct.",
            "The fabric itself lets no air through, so a porous fabric gives out more than this says.",
        ),
        limitations=(
            (
                "The excess at the far end is the upper bound. Friction along the fabric takes part of the velocity "
                "pressure away, so a long duct evens out more than this shows. Where the excess matters, the holes "
                "are made smaller at the far end."
            ),
            (
                "A static pressure below about 60 Pa leaves the duct limp and the air uneven; above about 250 Pa the "
                "fabric stretches and the seams are loaded."
            ),
            (
                "The throw is for one jet on its own, with the constant 7.41 of a round jet as in mechanical/N-6001. The "
                "constant of a real hole can be lower. Rows of jets "
                "that lie close together join and carry further."
            ),
            (
                "This is a duct that gives its air out through holes. A duct whose fabric is porous all over, or one "
                "with a long slot, follows another rule."
            ),
        ),
        sources=(
            NPTEL_JETS,
            own(
                "Supply through the holes of a fabric duct",
                "The static pressure of the duct drives the air out through the holes; what the holes have to add up to follows from the flow and the velocity the pressure gives, and the velocity pressure that turns back into static pressure at the closed end sets how uneven the duct is.",
            ),
        ),
        related=(
            "mechanical/N-6008",
            "mechanical/N-6106",
            "mechanical/N-6001",
            "mechanical/N-6003",
        ),
        formula=_formula,
    )
)

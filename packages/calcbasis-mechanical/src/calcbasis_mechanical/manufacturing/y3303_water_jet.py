"""mechanical/Y-3303 — water jet: speed, flow and pump power."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import NPTEL_JET, need, one_of, reject_unused, scope_error

CALC_ID = "mechanical/Y-3303"


def _formula(v, ctx):
    if one_of(CALC_ID, v, ("pressure", "oil_pressure")) == "pressure":
        reject_unused(CALC_ID, v, ("area_ratio",), "a given water pressure")
        pressure = v["pressure"]
    else:
        need(CALC_ID, v, ("area_ratio",), "the oil pressure")
        pressure = v["oil_pressure"] * v["area_ratio"]
    if v["discharge_coefficient"] > v["velocity_coefficient"] * (1.0 + 1e-12):
        raise scope_error(
            CALC_ID,
            "the discharge coefficient cannot be more than the velocity coefficient.",
            "It is the velocity coefficient times the contraction of the jet.",
        )
    ideal = math.sqrt(2.0e6 * pressure / v["density"])
    speed = v["velocity_coefficient"] * ideal
    bore = v["orifices"] * math.pi * (v["orifice_diameter"] / 1000.0) ** 2 / 4.0
    flow = v["discharge_coefficient"] * bore * ideal
    if pressure > 100.0:
        ctx.warn(
            "water_compressed", "Above 100 MPa water is noticeably compressed; speed and flow come out a little high."
        )
    out = {
        "pressure": pressure,
        "jet_speed": speed,
        "flow": 60000.0 * flow,
        "mass_flow": 60.0 * v["density"] * flow,
        "power": 1000.0 * pressure * flow,
        "thrust": v["density"] * flow * speed,
    }
    if v["efficiency"] is not None:
        out["motor_power"] = out["power"] / v["efficiency"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Water jet: speed, flow and pump power",
        version="1.0.0",
        summary="Speed of a cutting water jet from the pressure, flow through the orifice, hydraulic power, power of the motor, and the thrust on the cutting head.",
        keywords=(
            "water jet cutting",
            "waterjet",
            "jet velocity",
            "intensifier pump",
            "水射流",
            "水刀",
            "射流速度",
            "增压器",
        ),
        inputs=(
            Param(
                "pressure",
                "Pressure before the orifice. Give this or oil_pressure.",
                unit="MPa",
                symbol="p",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "oil_pressure",
                "Oil pressure of an intensifier. Give this or pressure.",
                unit="MPa",
                symbol="p_h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "area_ratio",
                "Large over small piston area of the intensifier.",
                symbol="i",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "orifice_diameter",
                "Diameter of the orifice.",
                unit="mm",
                symbol="d_o",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "orifices",
                "Number of orifices fed by the pump.",
                symbol="N",
                required=False,
                default=1.0,
                default_reason="one cutting head",
                hard_min=1.0,
                whole=True,
                hard_max=1000.0,
            ),
            Param(
                "velocity_coefficient",
                "Real over ideal speed of the jet.",
                symbol="φ",
                required=False,
                default=1.0,
                default_reason="no loss",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "discharge_coefficient",
                "Real over ideal flow; contraction times speed coefficient.",
                symbol="c_d",
                required=False,
                default=1.0,
                default_reason="no contraction; sharp orifices have about 0.6 to 0.7",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "density",
                "Density of the water.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                default=1000.0,
                default_reason="cold water",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "efficiency",
                "Efficiency from motor to water.",
                symbol="η",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("pressure", "Pressure before the orifice.", "MPa", "p"),
            Output("jet_speed", "Speed of the jet.", "m/s", "v_j"),
            Output("flow", "Flow of water.", "l/min", "q"),
            Output("mass_flow", "Mass of water per minute.", "kg/min", "m_w"),
            Output("power", "Hydraulic power.", "kW", "P"),
            Output("motor_power", "Power of the motor.", "kW", "P_m"),
            Output("thrust", "Reaction force of all jets on their heads.", "N", "F"),
        ),
        formulas=(
            "p = i·p_h",
            "v_j = φ·√(2·p/ρ)",
            "q = N·c_d·π·d_o²/4·√(2·p/ρ)",
            "P = p·q, P_m = P/η",
            "F = ρ·q·v_j",
        ),
        assumptions=("The water is taken as incompressible and at rest before the orifice.",),
        limitations=(
            "At 400 MPa the compression of water lowers the real speed by a few percent; the velocity coefficient can cover this.",
            "Losses in pipes and swivels before the head are not included.",
        ),
        sources=(NPTEL_JET,),
        related=(
            "mechanical/Y-3306",
            "mechanical/Y-3406",
        ),
        formula=_formula,
    )
)

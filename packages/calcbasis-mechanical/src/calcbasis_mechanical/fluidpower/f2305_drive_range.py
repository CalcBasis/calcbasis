"""mechanical/F-2305 — torque and power range of a hydrostatic drive."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Source, register

from ._common import DISPLACEMENT_HINT, efficiency, pressure
from ._oil import positive

CALC_ID = "mechanical/F-2305"

DRIVE_RANGE = Source(
    title="CalcBasis derivation from flow and power balance of pump and motor",
    license_status="own_derivation",
    note="Up to the base speed the pressure limits the torque, above it the flow of the pump limits the power.",
)


def _formula(v, ctx):
    largest = v["motor_displacement"]
    smallest = v["smallest_motor_displacement"]
    if smallest is None:
        smallest = largest
    if smallest > largest:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the smallest motor displacement is larger than the full one.",
            hint="Leave it out for a motor that cannot be changed.",
        )
    flow = v["pump_displacement"] * v["pump_speed"] * v["volumetric_efficiency"]  # cm³/min at the motor
    drop, mech = v["maximum_pressure"], v["mechanical_efficiency"]
    torque = largest * drop / (20.0 * math.pi) * mech
    base, top = flow / largest, flow / smallest
    corner = 2.0 * math.pi * torque * base / 6e4
    limit = corner
    if v["drive_power"] is not None:
        limit = min(corner, v["drive_power"] * v["volumetric_efficiency"] * mech)
    out = {
        "maximum_torque": torque,
        "base_speed": base,
        "maximum_speed": top,
        "corner_power": corner,
        "output_power": limit,
        "full_torque_speed": limit * 6e4 / (2.0 * math.pi * torque),
        "torque_at_maximum_speed": limit * 6e4 / (2.0 * math.pi * top),
        "speed_ratio": top / base,
    }
    if v["motor_speed"] is not None:
        if v["motor_speed"] > top * (1.0 + 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the motor reaches {top:.4g} 1/min at most. No result is returned.",
                hint="Take more pump flow or a motor that can be set to a smaller displacement.",
            )
        out["available_torque"] = min(torque, limit * 6e4 / (2.0 * math.pi * v["motor_speed"]))
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Hydrostatic drive range: base speed, constant torque and constant power",
        version="1.0.1",
        summary=(
            "Torque, speed and power range of a variable pump with a fixed or a variable motor: full torque up to "
            "the base speed, constant power above it, with the limit set by the drive motor."
        ),
        keywords=(
            "hydrostatic transmission range",
            "constant torque range",
            "constant power range",
            "corner power",
            "variable pump variable motor",
            "conversion range",
            "base speed",
            "容积调速",
            "恒扭矩调速",
            "恒功率调速",
            "变量泵变量马达",
            "调速范围",
            "角功率",
        ),
        inputs=(
            positive("pump_displacement", f"Largest displacement of the pump. {DISPLACEMENT_HINT}", "cm**3/rev", "V_P"),
            positive("pump_speed", "Speed of the pump.", "rpm", "n_P"),
            positive("motor_displacement", "Full displacement of the motor.", "cm**3/rev", "V_M"),
            positive(
                "smallest_motor_displacement",
                "Smallest displacement of a variable motor. Left out for a fixed motor.",
                "cm**3/rev",
                "V_Mmin",
                required=False,
            ),
            pressure(
                "maximum_pressure",
                "Largest pressure difference between the two lines.",
                "Δp",
                hard_min_exclusive=True,
            ),
            positive(
                "drive_power",
                "Power the engine or electric motor can give to the pump, after the friction of the pump.",
                "kW",
                "P_D",
                required=False,
            ),
            positive("motor_speed", "Motor speed at which you want the torque.", "rpm", "n", required=False),
            efficiency(
                "volumetric_efficiency",
                "Volumetric efficiency of pump and motor together.",
                "η_v",
                required=False,
                default=1.0,
                default_reason="leakage left out; take the values of the catalogues",
            ),
            efficiency(
                "mechanical_efficiency",
                "Hydraulic-mechanical efficiency of the motor.",
                "η_hm",
                required=False,
                default=1.0,
                default_reason="friction left out; take the value of the catalogue",
            ),
        ),
        outputs=(
            Output("maximum_torque", "Torque at full motor displacement and highest pressure.", "N*m", "T_max"),
            Output("base_speed", "Speed with full pump and full motor displacement.", "rpm", "n_b"),
            Output("maximum_speed", "Speed with the smallest motor displacement.", "rpm", "n_max"),
            Output("available_torque", "Torque at the given speed.", "N*m", "T"),
            Output("corner_power", "Power if full torque and base speed are used together.", "kW", "P_c"),
            Output("output_power", "Power the motor shaft can really give.", "kW", "P_o"),
            Output("full_torque_speed", "Speed up to which the full torque is there.", "rpm", "n_T"),
            Output("torque_at_maximum_speed", "Torque left at the highest speed.", "N*m", "T_n"),
            Output("speed_ratio", "Highest speed over the base speed.", "1", "r_n"),
        ),
        formulas=(
            "Q = V_P·n_P·η_v",
            "T_max = V_M·Δp·η_hm/(2·π)",
            "n_b = Q/V_M, n_max = Q/V_Mmin",
            "P_c = 2·π·n_b·T_max",
            "P_o = min(P_c, P_D·η_v·η_hm)",
            "n_T = P_o/(2·π·T_max), T_n = P_o/(2·π·n_max)",
            "T = min[T_max, P_o/(2·π·n)]",
        ),
        assumptions=(
            ("The pump is set to more flow first, then the motor to less displacement."),
            ("The efficiencies stay the same over the range."),
        ),
        limitations=(
            (
                "At small displacements the efficiency of both machines falls strongly; check the ends of the "
                "range with the data sheets."
            ),
            ("The highest speed the maker allows for the motor is not checked."),
        ),
        sources=(DRIVE_RANGE,),
        related=(
            "mechanical/F-2301",
            "mechanical/F-2210",
            "mechanical/F-2202",
            "mechanical/F-2208",
        ),
        formula=_formula,
    )
)

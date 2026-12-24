"""mechanical/Q-4002 — volumetric efficiency of a plunger pump."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import BALANCE, BULK, scope_error

CALC_ID = "mechanical/Q-4002"


def _formula(v, ctx):
    rise = v["discharge_pressure"] - v["suction_pressure"]
    if rise <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the discharge pressure must be above the suction pressure.",
            hint="Give both as absolute pressures.",
        )
    if rise > v["bulk_modulus"]:
        raise scope_error(
            CALC_ID, "the pressure rise exceeds the bulk modulus.", "Check the units of the bulk modulus."
        )
    ratio, c = math.exp(rise / v["bulk_modulus"]), v["clearance"]
    opens = (1.0 + c) * (1.0 - 1.0 / ratio)
    idle = c * (ratio - 1.0)
    if opens >= 1.0 or idle >= 1.0:
        raise scope_error(
            CALC_ID,
            "the stroke only compresses the liquid; nothing is delivered.",
            "Reduce the clearance or the pressure.",
        )
    keep = (1.0 - v["valve_slip"]) * (1.0 - v["leakage"])
    if keep <= 0.0:
        raise scope_error(CALC_ID, "all of the delivery is lost.", "Check slip and leakage.")
    if rise > 0.2 * v["bulk_modulus"]:
        ctx.warn("strong_compression", "Over so wide a range the bulk modulus changes; take a mean value for it.")
    efficiency = (1.0 - idle) * keep
    return {
        "volumetric_efficiency": efficiency,
        "discharge_efficiency": efficiency / ratio,
        "compression_part": 1.0 - idle,
        "suction_flow": efficiency * v["displacement"],
        "discharge_flow": efficiency / ratio * v["displacement"],
        "density_ratio": ratio,
        "discharge_valve_angle": math.degrees(math.acos(1.0 - 2.0 * opens)),
        "suction_valve_angle": math.degrees(math.acos(1.0 - 2.0 * idle)),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Volumetric efficiency of a plunger pump",
        version="1.0.0",
        summary="Volumetric efficiency of a piston or plunger pump at high pressure from the compression of the liquid, the clearance volume and the slip of valves and packing, with the flow at both pressures and the crank angles at which the valves open.",
        keywords=(
            "plunger pump volumetric efficiency",
            "liquid compressibility pump",
            "clearance volume pump",
            "bulk modulus pump",
            "往复泵容积效率",
            "液体压缩性",
            "余隙容积",
            "柱塞泵效率",
        ),
        inputs=(
            Param(
                "displacement",
                "Swept volume per unit of time.",
                unit="m**3/h",
                symbol="V_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "suction_pressure",
                "Absolute pressure in the cylinder during suction.",
                unit="MPa",
                symbol="p_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "discharge_pressure",
                "Absolute pressure in the cylinder during discharge.",
                unit="MPa",
                symbol="p_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bulk_modulus",
                "Bulk modulus of the liquid, mean over the pressure range; with free gas much smaller.",
                unit="MPa",
                symbol="K",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("clearance", "Volume left at the end of the stroke over the swept volume.", symbol="c", hard_min=0.0),
            Param(
                "valve_slip",
                "Share of the delivery that flows back while the valves close.",
                symbol="s_v",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "leakage",
                "Share of the delivery that leaks past packing and seats.",
                symbol="s_l",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("volumetric_efficiency", "Drawn volume at suction pressure over the swept volume.", "1", "η_v"),
            Output(
                "discharge_efficiency", "Delivered volume at discharge pressure over the swept volume.", "1", "η_v2"
            ),
            Output("compression_part", "Efficiency by compression and clearance alone.", "1", "η_c"),
            Output("suction_flow", "Net flow at suction pressure.", "m**3/h", "Q_1"),
            Output("discharge_flow", "Net flow at discharge pressure.", "m**3/h", "Q_2"),
            Output("density_ratio", "Density at discharge over that at suction.", "1", "r"),
            Output(
                "discharge_valve_angle",
                "Crank angle after the dead centre at which the discharge valve opens.",
                "deg",
                "φ_d",
            ),
            Output(
                "suction_valve_angle",
                "Crank angle after the dead centre at which the suction valve opens.",
                "deg",
                "φ_s",
            ),
        ),
        formulas=(
            "r = exp[(p_2 − p_1)/K]",
            "η_c = 1 − c·(r − 1), η_v = η_c·(1 − s_v)·(1 − s_l), η_v2 = η_v/r",
            "Q_1 = η_v·V_s, Q_2 = η_v2·V_s",
            "x_d = (1 + c)·(1 − 1/r), x_s = c·(r − 1), cos φ = 1 − 2·x",
        ),
        assumptions=(
            "The liquid in the clearance expands before new liquid enters.",
            "The plunger moves as a sine for the angles of the valves.",
            "The cylinder does not stretch.",
        ),
        limitations=(
            "Free gas in the liquid lowers the bulk modulus strongly near suction pressure; the mean value then misleads.",
            "Valve slip depends on speed, spring and viscosity and must be known.",
        ),
        sources=(
            BULK,
            BALANCE,
        ),
        related=(
            "mechanical/Q-4001",
            "mechanical/Q-4003",
            "mechanical/P-305",
        ),
        formula=_formula,
    )
)

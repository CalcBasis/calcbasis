"""mechanical/F-4101 — spring, cracking and full-flow pressure of a direct-acting relief valve."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._common import MECHANICS, pressure
from ._companion import ESPOSITO_RELIEF, POWER_MOTION_RELIEF
from ._oil import positive

CALC_ID = "mechanical/F-4101"
_SPRING = ("spring_rate", "precompression")
_PRESSURES = ("cracking_pressure", "full_flow_pressure")


def _formula(v, ctx):
    spring = [v[n] is not None for n in _SPRING]
    wanted = [v[n] is not None for n in _PRESSURES]
    if not ((all(spring) and not any(wanted)) or (all(wanted) and not any(spring))):
        raise CalcError(
            "missing_input" if not (any(spring) and any(wanted)) else "invalid_value",
            f"{CALC_ID}: give either spring_rate and precompression, or cracking_pressure and full_flow_pressure.",
            hint="The first pair returns the pressures, the second pair the spring.",
        )
    area = math.pi * v["seat_diameter"] ** 2 / 4.0  # mm²
    back = v["back_pressure"]
    if all(spring):
        rate, x0 = v["spring_rate"], v["precompression"]
        crack = back + 10.0 * rate * x0 / area
        full = back + 10.0 * rate * (x0 + v["lift"]) / area
    else:
        crack, full = v["cracking_pressure"], v["full_flow_pressure"]
        if not back < crack < full:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the valve must open above the back pressure and need more pressure for the full flow. "
                "No result is returned.",
                hint="Check that the two pressures were not swapped.",
            )
        rate = (full - crack) / 10.0 * area / v["lift"]
        x0 = (crack - back) / 10.0 * area / rate
    return {
        "opening_pressure": crack,
        "pressure_at_full_flow": full,
        "override": full - crack,
        "override_share": (full - crack) / full,
        "required_spring_rate": rate,
        "required_precompression": x0,
        "force_closed": rate * x0,
        "force_open": rate * (x0 + v["lift"]),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Direct-acting relief valve: spring, cracking pressure and override",
        version="1.0.0",
        summary=(
            "Pressure at which a poppet relief valve starts to open and the higher pressure at which it passes the "
            "whole flow, from its seat, spring and lift; or the spring rate and precompression for two wanted "
            "pressures."
        ),
        keywords=(
            "relief valve spring",
            "cracking pressure",
            "pressure override",
            "full flow pressure",
            "poppet valve",
            "direct-acting relief valve",
            "spring rate",
            "溢流阀",
            "直动式溢流阀",
            "开启压力",
            "调压偏差",
            "阀弹簧刚度",
            "弹簧预压缩",
        ),
        inputs=(
            positive("seat_diameter", "Diameter of the seat on which the pressure acts.", "mm", "d_s"),
            positive("lift", "Lift of the poppet at full flow.", "mm", "h"),
            positive("spring_rate", "Rate of the spring.", "N/mm", "c", required=False),
            positive("precompression", "Compression of the spring with the valve closed.", "mm", "x_0", required=False),
            pressure("cracking_pressure", "Wanted pressure at which the valve starts to open.", "p_o", required=False),
            pressure("full_flow_pressure", "Wanted pressure at full flow.", "p_f", required=False),
            pressure(
                "back_pressure",
                "Pressure in the outlet, acting on the back of the poppet.",
                "p_b",
                required=False,
                default=0.0,
                default_reason="outlet open to the tank",
            ),
        ),
        outputs=(
            Output("opening_pressure", "Pressure at which the valve starts to open.", "bar", "p_o"),
            Output("pressure_at_full_flow", "Pressure at which the whole flow passes.", "bar", "p_f"),
            Output("override", "Rise from opening to full flow.", "bar", "Δp_o"),
            Output("override_share", "That rise over the pressure at full flow.", "1", "x_o"),
            Output("required_spring_rate", "Rate of the spring.", "N/mm", "c"),
            Output("required_precompression", "Compression of the spring with the valve closed.", "mm", "x_0"),
            Output("force_closed", "Spring force with the valve closed.", "N", "F_0", intermediate=True),
            Output("force_open", "Spring force at full flow.", "N", "F_f", intermediate=True),
        ),
        formulas=(
            "A = π·d_s²/4",
            "p_o = p_b + c·x_0/A",
            "p_f = p_b + c·(x_0 + h)/A",
            "c = (p_f − p_o)·A/h",
            "x_0 = (p_o − p_b)·A/c",
            "Δp_o = p_f − p_o, x_o = Δp_o/p_f",
        ),
        assumptions=("The pressure acts on the seat area at any lift.", "No friction."),
        limitations=(
            "Flow forces pull the poppet towards its seat and raise the pressure at full flow further.",
            "When the pressure falls again, friction makes the valve close below its opening pressure.",
            "Not a safety valve calculation for pressure equipment.",
        ),
        sources=(ESPOSITO_RELIEF, POWER_MOTION_RELIEF, MECHANICS),
        related=("mechanical/F-8004", "mechanical/F-7103", "mechanical/F-1003"),
        formula=_formula,
    )
)

"""mechanical/Q-7002 — polytropic and isentropic efficiency of a compressor."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import HEAT_RATIO, IDEAL_GAS, KELVIN, isentropic_exponent, scope_error

CALC_ID = "mechanical/Q-7002"


def _formula(v, ctx):
    ratio, kappa = v["pressure_ratio"], isentropic_exponent(v["heat_capacity_ratio"])
    t1, t2 = v["suction_temperature"], v["discharge_temperature"]
    if (t1 is None) != (t2 is None):
        raise CalcError(
            "missing_input", f"{CALC_ID}: the two temperatures go together.", hint="Give suction and discharge."
        )
    ways = [v["polytropic_efficiency"] is not None, v["isentropic_efficiency"] is not None, t1 is not None]
    if sum(ways) != 1:
        raise CalcError(
            "invalid_value" if any(ways) else "missing_input",
            f"{CALC_ID}: give one of polytropic_efficiency, isentropic_efficiency or the two temperatures.",
            hint="Each of them fixes the others.",
        )
    ideal = ratio**kappa
    if ways[0]:
        rise = ratio ** (kappa / v["polytropic_efficiency"])
    elif ways[1]:
        rise = 1.0 + (ideal - 1.0) / v["isentropic_efficiency"]
    else:
        rise = (t2 + KELVIN) / (t1 + KELVIN)
        if rise < ideal * (1.0 - 1e-9):
            raise scope_error(
                CALC_ID,
                f"without losses the gas would already reach {(t1 + KELVIN) * ideal - KELVIN:.4g} °C.",
                "The gas is cooled during the compression, or a reading or the ratio of specific heats is wrong.",
            )
    poly = kappa * math.log(ratio) / math.log(rise)
    out = {
        "polytropic_result": poly,
        "isentropic_result": (ideal - 1.0) / (rise - 1.0),
        "temperature_ratio": rise,
    }
    if poly > kappa:
        out["polytropic_exponent"] = 1.0 / (1.0 - kappa / poly)
    else:
        ctx.warn("no_exponent", "The efficiency is so low that the volume grows during the compression.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Polytropic and isentropic efficiency of a compressor",
        version="1.0.0",
        summary="Converts between the polytropic and the isentropic efficiency of a compression at a pressure ratio, or finds both from the measured temperatures.",
        keywords=(
            "polytropic efficiency",
            "isentropic efficiency",
            "adiabatic efficiency",
            "compressor test temperatures",
            "polytropic exponent",
            "多变效率",
            "等熵效率",
            "绝热效率",
            "多变指数",
            "压缩机效率测试",
        ),
        inputs=(
            Param(
                "pressure_ratio",
                "Discharge over suction pressure, both absolute.",
                symbol="r",
                hard_min=1.0,
                hard_min_exclusive=True,
            ),
            HEAT_RATIO,
            Param(
                "polytropic_efficiency",
                "Give this, the isentropic efficiency, or both temperatures.",
                symbol="η_p",
                required=False,
                hard_min=0.1,
                hard_max=1.0,
            ),
            Param(
                "isentropic_efficiency",
                "Isentropic efficiency.",
                symbol="η_s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "suction_temperature",
                "Measured suction temperature.",
                unit="degC",
                symbol="t_1",
                required=False,
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "discharge_temperature",
                "Measured discharge temperature.",
                unit="degC",
                symbol="t_2",
                required=False,
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("polytropic_result", "Polytropic efficiency.", "1", "e_p"),
            Output("isentropic_result", "Isentropic efficiency.", "1", "e_s"),
            Output("polytropic_exponent", "Exponent n of the real path.", "1", "n"),
            Output("temperature_ratio", "Discharge over suction temperature in kelvin.", "1", "r_T"),
        ),
        formulas=(
            "κ = (k − 1)/k",
            "r_T = T_2/T_1 = r^(κ/η_p) = 1 + (r^κ − 1)/η_s",
            "e_p = κ·ln r/ln r_T, e_s = (r^κ − 1)/(r_T − 1)",
            "n = 1/(1 − κ/e_p)",
        ),
        assumptions=(
            "Ideal gas with constant specific heats.",
            "The compression is not cooled.",
        ),
        limitations=(
            "At a small pressure ratio an error of one kelvin changes the efficiency a lot.",
            "A measured temperature of an oil flooded or jacketed machine does not show its efficiency.",
        ),
        sources=(IDEAL_GAS,),
        related=(
            "mechanical/Q-7001",
            "mechanical/Q-7009",
        ),
        formula=_formula,
    )
)

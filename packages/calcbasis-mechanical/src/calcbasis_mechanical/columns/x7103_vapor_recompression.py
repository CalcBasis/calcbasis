"""mechanical/X-7103 — heat pump that compresses the overhead vapour."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._antoine import ANTOINE, BASIS, antoine, constants
from ._common import R_GAS, ZERO, own, positive, scope_error, temperature

CALC_ID = "mechanical/X-7103"


PUMP = own(
    "Vapour recompression on a column",
    "Derived from the vapour pressure curve, the work of compression of an ideal gas and the balance of heat.",
)


def _formula(v, ctx):
    fluid, k = antoine(CALC_ID, v), v["isentropic_exponent"]
    cold, warm = v["top_temperature"], v["reboiler_temperature"] + v["reboiler_difference"]
    if warm <= cold:
        raise scope_error(
            CALC_ID, "the overhead vapour is hot enough without a compressor.", "Check the two temperatures."
        )
    p1, p2 = fluid.pressure(cold), fluid.pressure(warm)
    part = (k - 1.0) / k
    work = R_GAS * (cold + ZERO) / part * math.expm1(part * math.log(p2 / p1)) / v["isentropic_efficiency"]  # J/mol
    latent, sensible = 1000.0 * v["heat_of_vaporization"], v["liquid_heat_capacity"] * (warm - cold)
    if sensible >= latent:
        raise scope_error(CALC_ID, "the condensate would evaporate completely when let down.", "Check the heats.")
    hot = cold + work * part / R_GAS
    flow = v["vapor_flow"] / 3600.0  # kW per J/mol
    power, heat = flow * work / v["drive_efficiency"], flow * (latent + work - sensible)
    if hot < warm:
        ctx.warn("wet_vapor", "The vapour would condense in the compressor: superheat it ahead.")
    out = {
        "pressure_ratio": p2 / p1,
        "suction_pressure": p1,
        "discharge_pressure": p2,
        "condensing_temperature": warm,
        "discharge_temperature": hot,
        "power": power,
        "heat_delivered": heat,
        "performance": heat / power,
        "carnot_performance": (warm + ZERO) / (warm - cold),
        "flash_share": sensible / latent,
    }
    if v["reboiler_duty"] is not None:
        out["heat_missing"] = v["reboiler_duty"] - heat
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Distillation with a vapour recompression heat pump: pressure ratio, power and COP",
        version="1.0.0",
        summary=(
            "Pressure to which the overhead vapour of a column has to be compressed to heat its own reboiler, the "
            "power of the compressor, the discharge temperature, the heat delivered and the coefficient of "
            "performance."
        ),
        keywords=(
            "mechanical vapour recompression distillation",
            "heat pump assisted distillation",
            "MVR column",
            "overhead vapour compression reboiler",
            "coefficient of performance heat pump column",
            "compressor power vapour recompression",
            "热泵精馏",
            "塔顶蒸汽再压缩",
            "机械蒸汽再压缩精馏",
            "热泵精馏压缩机功率",
            "性能系数",
            "MVR精馏",
        ),
        inputs=(
            *constants("", " of the overhead product"),
            *BASIS,
            positive("vapor_flow", "Overhead vapour that is compressed.", "kmol/h", "n"),
            temperature("top_temperature", "Temperature of the overhead vapour, saturated.", "t_1"),
            temperature("reboiler_temperature", "Temperature of the boiling liquid in the reboiler.", "t_R"),
            positive("reboiler_difference", "Condensing vapour less boiling liquid in the reboiler.", "K", "Δt_R"),
            positive(
                "heat_of_vaporization",
                "Molar heat of vaporization of the overhead product at the top.",
                "kJ/mol",
                "H_v",
            ),
            positive("liquid_heat_capacity", "Molar heat capacity of the condensate.", "J/(mol*K)", "c_L"),
            Param(
                "isentropic_exponent",
                "Isentropic exponent of the vapour.",
                symbol="κ",
                hard_min=1.0,
                hard_min_exclusive=True,
                hard_max=1.7,
            ),
            Param(
                "isentropic_efficiency",
                "Isentropic efficiency of the compressor.",
                symbol="η_s",
                hard_min=0.05,
                hard_max=1.0,
            ),
            Param(
                "drive_efficiency",
                "Efficiency of motor and gear.",
                symbol="η_m",
                hard_min=0.05,
                hard_max=1.0,
                default=1.0,
                default_reason="power at the shaft",
            ),
            positive("reboiler_duty", "Heat that the reboiler needs.", "kW", "Q_R", required=False),
        ),
        outputs=(
            Output("pressure_ratio", "Pressure behind over pressure ahead of the compressor.", "1", "π"),
            Output("suction_pressure", "Vapour pressure at the top temperature.", "kPa", "p_1"),
            Output("discharge_pressure", "Pressure at which the vapour condenses in the reboiler.", "kPa", "p_2"),
            Output("condensing_temperature", "Temperature at which the vapour condenses.", "degC", "t_2"),
            Output("discharge_temperature", "Temperature behind the compressor.", "degC", "t_K"),
            Output("power", "Power of the drive.", "kW", "P_m"),
            Output("heat_delivered", "Heat that the vapour gives off in the reboiler.", "kW", "Q_H"),
            Output("performance", "Heat delivered over power of the drive.", "1", "COP"),
            Output(
                "carnot_performance",
                "Heat over power of an ideal heat pump between the same temperatures.",
                "1",
                "COP_C",
            ),
            Output(
                "flash_share",
                "Share of the condensate that evaporates when it is let down to the column pressure.",
                "1",
                "ψ",
            ),
            Output("heat_missing", "Heat still to be supplied by steam; negative for a surplus.", "kW", "Q_Z"),
        ),
        formulas=(
            "t_2 = t_R + Δt_R, p_1 = p_s(t_1), p_2 = p_s(t_2), π = p_2/p_1",
            "w = R·T_1·κ/(κ − 1)·[π^((κ − 1)/κ) − 1]/η_s",
            "t_K = t_1 + w·(κ − 1)/(κ·R)",
            "P_m = n·w/η_m",
            "Q_H = n·[H_v + w − c_L·(t_2 − t_1)]",
            "COP = Q_H/P_m, COP_C = T_2/(T_2 − T_1)",
            "ψ = c_L·(t_2 − t_1)/H_v, Q_Z = Q_R − Q_H",
        ),
        assumptions=(
            ("The overhead product boils like the pure substance of the given constants; the vapour is an ideal gas."),
            "The compressor works without cooling, and its heat goes into the vapour.",
            "The vapour condenses completely and leaves the reboiler boiling; pressure losses are left out.",
        ),
        limitations=(
            "It pays when top and bottom boil close together: with a large difference the pressure ratio climbs.",
            "Some vapours get wet when they are compressed: compare discharge and condensing temperature.",
            "Pressure losses in the lines add to the ratio: raise the difference in the reboiler to cover them.",
            ("The condensate beyond the reflux and the flash vapour have to be fitted into the balance of the column."),
        ),
        sources=(
            PUMP,
            ANTOINE,
        ),
        related=(
            "mechanical/X-7001",
            "mechanical/X-7101",
            "mechanical/D-2301",
            "mechanical/D-2302",
        ),
        formula=_formula,
    )
)

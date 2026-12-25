"""mechanical/Q-7108 — shaft power of a turbo compressor with losses."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import HEAT_BALANCE

CALC_ID = "mechanical/Q-7108"


def _formula(v, ctx):
    if (v["oil_flow"] is None) != (v["oil_rise"] is None):
        raise CalcError(
            "missing_input", f"{CALC_ID}: the heat of the oil needs its flow and its rise.", hint="Give both."
        )
    if (v["oil_flow"] is None) == (v["bearing_loss"] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give either the bearing loss or the flow and the temperature rise of the oil.",
            hint="Set bearing_loss to 0 for magnetic bearings.",
        )
    if v["bearing_loss"] is not None:
        bearings = v["bearing_loss"]
    else:
        bearings = v["oil_density"] * v["oil_flow"] / 60000.0 * v["oil_heat"] * v["oil_rise"]
    inner = v["gas_power"] * (1.0 + v["leakage_share"])
    lost = bearings + v["seal_loss"]
    coupling = inner + lost
    driver = coupling / v["gear_efficiency"]
    out = {
        "inner_power": inner,
        "mechanical_loss": lost,
        "coupling_power": coupling,
        "driver_output": driver,
        "gear_loss": driver - coupling,
        "mechanical_efficiency": inner / coupling,
        "overall_efficiency": v["gas_power"] / driver,
        "needed_rating": driver * (1.0 + v["driver_reserve"]),
    }
    if out["mechanical_efficiency"] < 0.9:
        ctx.warn("large_loss", "Bearings and seals take more than a tenth of the power: check the oil values.")
    if v["driver_power"] is not None:
        out["driver_load"] = driver / v["driver_power"]
        if out["driver_load"] > 1.0:
            ctx.warn("driver_overload", "The driver is too small.")
        elif out["needed_rating"] > v["driver_power"] * (1.0 + 1e-12):
            ctx.warn("small_reserve", "The driver has less reserve than wanted.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Shaft power of a turbo compressor with losses",
        version="1.0.0",
        summary="Power at the coupling and at the driver of a centrifugal or axial compressor from the gas power, the gas that leaks back inside, the heat that the lube oil carries away, seal losses and the gear, with the load of the driver.",
        keywords=(
            "compressor shaft power",
            "mechanical losses",
            "lube oil heat",
            "gear efficiency",
            "balance piston leakage",
            "driver rating",
            "压缩机轴功率",
            "机械损失",
            "轴承损失",
            "齿轮箱效率",
            "平衡盘泄漏",
        ),
        inputs=(
            Param(
                "gas_power",
                "Power given to the net flow of gas.",
                unit="kW",
                symbol="P_g",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "leakage_share",
                "Gas that leaks back to the suction inside the machine, over the net flow.",
                symbol="x_l",
                required=False,
                default=0.0,
                default_reason="included in the gas power",
                hard_min=0.0,
                hard_max=0.5,
            ),
            Param(
                "oil_flow",
                "Flow of lube oil through the bearings of the compressor.",
                unit="L/min",
                symbol="Q_o",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "oil_rise",
                "Temperature rise of the oil.",
                unit="K",
                symbol="Δt_o",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "oil_density",
                "Density of the oil.",
                unit="kg/m**3",
                symbol="ρ_o",
                required=False,
                default=860.0,
                default_reason="usual mineral oil",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "oil_heat",
                "Specific heat of the oil.",
                unit="kJ/(kg*K)",
                symbol="c_o",
                required=False,
                default=2.0,
                default_reason="usual mineral oil when warm",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bearing_loss",
                "Loss of the bearings, in place of the values of the oil.",
                unit="kW",
                symbol="P_b",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "seal_loss",
                "Loss of the shaft seals.",
                unit="kW",
                symbol="P_s",
                required=False,
                default=0.0,
                default_reason="gas seals, almost none",
                hard_min=0.0,
            ),
            Param(
                "gear_efficiency",
                "Efficiency of the gear.",
                symbol="η_g",
                required=False,
                default=1.0,
                default_reason="no gear",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "driver_reserve",
                "Reserve of the driver over the power that it must give.",
                symbol="r",
                required=False,
                default=0.1,
                default_reason="usual reserve",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "driver_power",
                "Rated power of the driver.",
                unit="kW",
                symbol="P_r",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("inner_power", "Power given to all gas in the impellers.", "kW", "P_i"),
            Output("mechanical_loss", "Loss of bearings and seals.", "kW", "P_m"),
            Output("coupling_power", "Power at the coupling of the compressor.", "kW", "P_c"),
            Output("driver_output", "Power that the driver gives.", "kW", "P_d"),
            Output("gear_loss", "Loss of the gear.", "kW", "P_v"),
            Output("mechanical_efficiency", "Power given to the gas over the power at the coupling.", "1", "η_m"),
            Output("overall_efficiency", "Net gas power over the power of the driver.", "1", "η"),
            Output("needed_rating", "Least rated power of the driver.", "kW", "P_n"),
            Output("driver_load", "Power that the driver gives over its rated power.", "1", "y"),
        ),
        formulas=(
            "P_i = P_g·(1 + x_l), P_b = ρ_o·Q_o·c_o·Δt_o",
            "P_c = P_i + P_b + P_s, P_d = P_c/η_g",
            "η_m = P_i/P_c, P_n = (1 + r)·P_d",
        ),
        assumptions=(
            "The oil carries away the whole loss of the bearings.",
            "The gas that leaks back needs as much work per kilogram as the net flow.",
        ),
        limitations=(
            "The loss of the bearings hardly changes with the gas flow but grows fast with the speed.",
            "Warm gas that leaks back also heats the suction, which raises the gas power; that is not included.",
            "The losses of the driver itself follow behind this power.",
        ),
        sources=(HEAT_BALANCE,),
        related=(
            "mechanical/Q-7001",
            "mechanical/Q-7103",
            "mechanical/Q-1006",
            "mechanical/Q-8302",
        ),
        formula=_formula,
    )
)

"""mechanical/Q-8205 — saving from a lower compressed air pressure."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import IDEAL_GAS, SONIC, isentropic_exponent

CALC_ID = "mechanical/Q-8205"


def _formula(v, ctx):
    high, low, air = v["pressure"], v["lower_pressure"], v["atmospheric_pressure"]
    if low >= high:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the new pressure must be below the old one.", hint="Give gauge pressures."
        )
    e = isentropic_exponent(v["exponent"]) / v["stages"]

    def work(gauge):
        logarithm = math.log1p(gauge / air)
        return math.expm1(e * logarithm) / e if e * logarithm > 1e-12 else logarithm

    work_ratio = work(low) / work(high)
    flow_ratio = 1.0 - v["unregulated_share"] * (high - low) / (high + air)
    share = 1.0 - work_ratio * (1.0 - v["part_load_factor"] * (1.0 - flow_ratio))
    if low < 0.52828**-1 * air - air and v["unregulated_share"] > 0.0:
        ctx.warn(
            "no_choke",
            "Below about 0.9 bar the flow through leaks is no longer choked and falls faster than counted here.",
        )
    out = {
        "saved_power": share * v["power"],
        "saved_share": share,
        "work_ratio": work_ratio,
        "flow_ratio": flow_ratio,
        "share_per_bar": share / ((high - low) / 100.0),
    }
    if v["energy_price"] is not None and v["hours"] is None:
        raise CalcError("missing_input", f"{CALC_ID}: the cost needs the hours.", hint="Give hours per year.")
    if v["hours"] is not None:
        out["saved_energy"] = out["saved_power"] * v["hours"]
        if v["energy_price"] is not None:
            out["saved_cost"] = out["saved_energy"] * v["energy_price"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Saving from a lower compressed air pressure",
        version="1.0.0",
        summary="Power, energy and cost saved when the pressure of a compressed air system is lowered: less work for each unit of air, and less air through leaks and open uses that have no regulator (artificial demand).",
        keywords=(
            "compressed air pressure reduction",
            "artificial demand",
            "unregulated demand",
            "leak flow and pressure",
            "降低供气压力",
            "人为需求",
            "压缩空气节能",
            "泄漏量与压力",
        ),
        inputs=(
            Param(
                "power",
                "Electric power of the compressors now.",
                unit="kW",
                symbol="P",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pressure",
                "Gauge pressure behind the compressor now.",
                unit="kPa",
                symbol="p_g1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "lower_pressure",
                "Gauge pressure behind the compressor after the change.",
                unit="kPa",
                symbol="p_g2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "atmospheric_pressure",
                "Pressure at the inlet, absolute.",
                unit="kPa",
                symbol="p_a",
                required=False,
                default=101.325,
                default_reason="standard atmosphere at sea level",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "exponent",
                "Exponent of the compression: 1.4 without cooling, near 1 with much cooling.",
                symbol="n",
                required=False,
                default=1.4,
                default_reason="isentropic compression of air",
                hard_min=1.0,
                hard_max=1.7,
            ),
            Param(
                "stages",
                "Stages with cooling between them.",
                symbol="i",
                required=False,
                default=1,
                default_reason="one stage",
                hard_min=1.0,
                whole=True,
                hard_max=6.0,
            ),
            Param(
                "unregulated_share",
                "Share of the air that goes to leaks and uses without a regulator.",
                symbol="s",
                required=False,
                default=0.0,
                default_reason="all uses regulated",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "part_load_factor",
                "Share of the saved flow that turns into saved power, by the control of the compressor.",
                symbol="c_r",
                required=False,
                default=1.0,
                default_reason="speed control or stopped machines",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "hours",
                "Running hours per year.",
                unit="hour",
                symbol="t",
                required=False,
                hard_min=0.0,
                hard_max=8784.0,
            ),
            Param(
                "energy_price",
                "Price of the energy, in any currency per kWh.",
                unit="1/(kW*hour)",
                symbol="c",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("saved_power", "Electric power saved.", "kW", "ΔP"),
            Output("saved_share", "Share of the power that is saved.", "1", "s_P"),
            Output("work_ratio", "Work per unit of air after the change over that now.", "1", "w_r"),
            Output("flow_ratio", "Air flow after the change over that now.", "1", "q_r"),
            Output("share_per_bar", "Saving per bar of lower pressure, mean over the change.", "1", "s_b"),
            Output("saved_energy", "Energy saved per year.", "kW*hour", "ΔE"),
            Output("saved_cost", "Cost saved per year, in the currency of the price.", "1", "C_s"),
        ),
        formulas=(
            "w_r = {[(p_g2 + p_a)/p_a]^e − 1}/{[(p_g1 + p_a)/p_a]^e − 1}, e = (n − 1)/(n·i)",
            "q_r = 1 − s·(p_g1 − p_g2)/(p_g1 + p_a)",
            "ΔP = P·{1 − w_r·[1 − c_r·(1 − q_r)]}",
        ),
        assumptions=(
            "The efficiency of the compressor does not change with the pressure.",
            "Leaks and open uses are choked, so their flow follows the absolute pressure.",
            "The temperature of the air in the net stays the same.",
        ),
        limitations=(
            "The built-in volume ratio of a screw compressor sets a limit: far below it the saving is smaller.",
            "Throttling or idling machines save less for the same flow; set the part load factor for them.",
            "Check first that every tool still works at the lower pressure.",
        ),
        sources=(
            IDEAL_GAS,
            SONIC,
        ),
        related=(
            "mechanical/Q-8003",
            "mechanical/F-9204",
            "mechanical/F-9307",
            "mechanical/Q-8204",
        ),
        formula=_formula,
    )
)

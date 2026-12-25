"""mechanical/Q-9104 — voltage unbalance at a motor."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import UNBALANCE_LIMIT, VOLTAGE_UNBALANCE, scope_error

CALC_ID = "mechanical/Q-9104"


def _formula(v, ctx):
    volts = [v["voltage_ab"], v["voltage_bc"], v["voltage_ca"]]
    mean = sum(volts) / 3.0
    apart = max(abs(x - mean) for x in volts)
    unbalance = 100.0 * apart / mean
    if unbalance > 10.0:
        raise scope_error(
            CALC_ID, "the voltages differ by more than 10 %.", "Check for a lost phase and for phase voltages."
        )
    share = 2.0 * unbalance**2
    out = {
        "unbalance": unbalance,
        "mean_voltage": mean,
        "largest_deviation": apart,
        "extra_rise_share": share,
    }
    if v["balanced_rise"] is not None:
        extra = share / 100.0 * v["balanced_rise"]
        out |= {
            "extra_rise": extra,
            "total_rise": v["balanced_rise"] + extra,
            "winding_temperature": v["ambient_temperature"] + v["balanced_rise"] + extra,
            "life_share": 0.5 ** (extra / v["halving_step"]),
        }
    if unbalance > 5.0:
        ctx.warn("do_not_run", "NEMA MG 1 advises against running a motor above 5 %: find the cause first.")
    elif unbalance > 1.0 + 1e-9:
        ctx.warn("derate", "Above 1 % the motor must be derated after the curve of NEMA MG 1.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Voltage unbalance at a motor",
        version="1.0.0",
        summary="Unbalance of the three line voltages at a motor after NEMA, the extra temperature rise of its winding and the share of insulation life that is left.",
        keywords=(
            "voltage unbalance",
            "voltage imbalance",
            "motor temperature rise",
            "insulation life",
            "NEMA",
            "three phase",
            "电压不平衡",
            "三相不平衡",
            "电机温升",
            "绝缘寿命",
            "线电压",
        ),
        inputs=(
            Param(
                "voltage_ab",
                "Line voltage between the first and second phase, at the motor terminals.",
                unit="V",
                symbol="U_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "voltage_bc",
                "Between the second and third phase.",
                unit="V",
                symbol="U_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "voltage_ca",
                "Between the third and first phase.",
                unit="V",
                symbol="U_3",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "balanced_rise",
                "Temperature rise of the winding at this load with even voltages.",
                unit="delta_degC",
                symbol="Δt_b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=200.0,
            ),
            Param(
                "ambient_temperature",
                "Temperature of the cooling air.",
                unit="degC",
                symbol="t_a",
                required=False,
                default=40.0,
                default_reason="usual rating of motors",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "halving_step",
                "Rise of the temperature that halves the insulation life.",
                unit="delta_degC",
                symbol="s",
                required=False,
                default=10.0,
                default_reason="rule of the source",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=30.0,
            ),
        ),
        outputs=(
            Output("unbalance", "Unbalance in per cent of the mean voltage.", "1", "u"),
            Output("mean_voltage", "Mean line voltage.", "V", "U_m"),
            Output("largest_deviation", "Largest deviation from the mean.", "V", "ΔU"),
            Output("extra_rise_share", "Extra temperature rise in per cent of the balanced one.", "1", "x"),
            Output("extra_rise", "Extra temperature rise.", "delta_degC", "Δt_x"),
            Output("total_rise", "Temperature rise with the unbalance.", "delta_degC", "Δt_u"),
            Output("winding_temperature", "Temperature of the winding.", "degC", "t_w"),
            Output("life_share", "Insulation life over that with even voltages.", "1", "L_r"),
        ),
        formulas=(
            "U_m = (U_1 + U_2 + U_3)/3, u = 100·max|U_i − U_m|/U_m",
            "x = 2·u², Δt_x = x/100·Δt_b",
            "L_r = 0.5^(Δt_x/s)",
        ),
        assumptions=(
            "The load of the motor does not change with the unbalance.",
            "The three line voltages are measured at the motor terminals under load.",
        ),
        limitations=(
            "The rule for the temperature rise is an approximation for usual induction motors.",
            "The derating curve itself is in NEMA MG 1 and is not included.",
            "Harmonics and the angle between the voltages are not looked at.",
        ),
        sources=(
            VOLTAGE_UNBALANCE,
            UNBALANCE_LIMIT,
        ),
        related=(
            "mechanical/Q-9102",
            "mechanical/Q-9101",
            "mechanical/Q-9105",
        ),
        formula=_formula,
    )
)

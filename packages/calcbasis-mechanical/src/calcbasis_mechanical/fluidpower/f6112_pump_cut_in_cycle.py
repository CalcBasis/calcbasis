"""mechanical/F-6112 — load and unload cycle of a pump with an accumulator."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Source, register

from ._accumulator import HIGH, LOW, PRECHARGE, check_precharge, yield_ratio
from ._oil import ATMOSPHERE, EXPONENT, positive

CALC_ID = "mechanical/F-6112"

CUT_IN = Source(
    title="CalcBasis derivation: volume balance of pump, demand and accumulator",
    license_status="own_derivation",
    note="The accumulator is filled by the surplus of the pump and emptied by the demand. The pump switches most often "
    "when the demand is half of its flow.",
)


def _formula(v, ctx):
    pump, demand = v["pump_flow"], v["demand_flow"]
    if demand >= pump:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the pump ({pump:g} L/min) must deliver more than the demand ({demand:g} L/min), or it never "
            "unloads. No result is returned.",
            hint="Give the mean demand between two loading phases, leakage included.",
        )
    share = yield_ratio(CALC_ID, v, v["polytropic_exponent"])
    check_precharge(v, ctx)
    volume = share * v["accumulator_volume"]
    loaded, unloaded = 60.0 * volume / (pump - demand), 60.0 * volume / demand
    out = {
        "cycle_time": loaded + unloaded,
        "loaded_time": loaded,
        "unloaded_time": unloaded,
        "cycles_per_hour": 3600.0 / (loaded + unloaded),
        "highest_cycles_per_hour": 60.0 * pump / (4.0 * volume),
        "loaded_share": demand / pump,
        "usable_volume": volume,
    }
    if v["allowed_cycles_per_hour"] is not None:
        out["volume_needed"] = 60.0 * pump / (4.0 * v["allowed_cycles_per_hour"]) / share
        if out["highest_cycles_per_hour"] > v["allowed_cycles_per_hour"] * (1.0 + 1e-9):
            ctx.warn(
                "switches_too_often",
                f"At half demand the pump would switch {out['highest_cycles_per_hour']:.0f} times an hour, more than "
                f"the {v['allowed_cycles_per_hour']:g} allowed. Take a larger accumulator or a wider pressure band.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pump cut-in and cut-out cycle with an accumulator",
        version="1.0.0",
        summary=(
            "How long a pump charges an accumulator and how long it then runs unloaded, how often it switches in "
            "an hour, and the accumulator size that keeps the switching rate below a limit."
        ),
        keywords=(
            "accumulator charging valve",
            "unloading valve",
            "pump cut-in",
            "cut-out pressure",
            "load unload cycle",
            "switching frequency",
            "accumulator loading time",
            "蓄能器充液阀",
            "卸荷阀",
            "泵启停频率",
            "切换频率",
            "充液时间",
        ),
        inputs=(
            positive("pump_flow", "Flow of the pump when loaded.", "L/min", "Q_P"),
            positive("demand_flow", "Mean flow taken out of the system, leakage included.", "L/min", "Q_D"),
            positive("accumulator_volume", "Gas volume of the accumulator without oil.", "L", "V_0"),
            PRECHARGE,
            LOW,
            HIGH,
            EXPONENT,
            positive(
                "allowed_cycles_per_hour", "Most switching cycles allowed in an hour.", "1/h", "z_a", required=False
            ),
            ATMOSPHERE,
        ),
        outputs=(
            Output("cycle_time", "Time from one cut-in to the next.", "s", "t"),
            Output("loaded_time", "Time the pump charges the accumulator.", "s", "t_1"),
            Output("unloaded_time", "Time the accumulator feeds the system alone.", "s", "t_2"),
            Output("cycles_per_hour", "Switching cycles in an hour.", "1/h", "z_h"),
            Output("highest_cycles_per_hour", "Most cycles that can occur, at half demand.", "1/h", "z_max"),
            Output("volume_needed", "Gas volume that keeps the allowed rate at any demand.", "L", "V_a"),
            Output("loaded_share", "Share of the time the pump is loaded.", "1", "x_t"),
            Output("usable_volume", "Oil between cut-out and cut-in.", "L", "ΔV"),
        ),
        formulas=(
            "ΔV = V_0·{[(p_0 + p_atm)/(p_1 + p_atm)]^(1/n) − [(p_0 + p_atm)/(p_2 + p_atm)]^(1/n)}",
            "t_1 = ΔV/(Q_P − Q_D), t_2 = ΔV/Q_D",
            "t = t_1 + t_2, z_h = 1/t, x_t = Q_D/Q_P",
            "z_max = Q_P/(4·ΔV)",
            "V_a = V_0·Q_P/(4·ΔV·z_a)",
        ),
        assumptions=(
            ("The pump cuts in at the minimum and cuts out at the maximum pressure."),
            ("Demand and pump flow stay even over a cycle."),
            ("The same exponent for charging and giving out oil."),
        ),
        limitations=(
            ("A short peak above the pump flow is not covered; size the accumulator for it with mechanical/F-6102."),
            ("A fixed-speed pump that unloads through a valve still takes some power."),
        ),
        sources=(CUT_IN,),
        related=(
            "mechanical/F-6101",
            "mechanical/F-6102",
            "mechanical/F-8003",
            "mechanical/F-9303",
        ),
        formula=_formula,
    )
)

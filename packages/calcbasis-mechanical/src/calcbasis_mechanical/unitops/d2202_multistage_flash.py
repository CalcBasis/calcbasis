"""mechanical/D-2202 — performance of a multistage flash plant."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import FLASH_STAGES, IF97, SALT_BALANCE, latent_heat, positive, scope_error

CALC_ID = "mechanical/D-2202"


def _formula(v, ctx):
    n, d = int(v["stages"]), v["distillate_flow"]
    top, bottom, steam = v["top_brine_temperature"], v["last_stage_temperature"], v["steam_temperature"]
    if not bottom < top < steam:
        raise scope_error(
            CALC_ID, "the temperatures must rise from the last stage over the top brine to the steam.", "Check them."
        )
    feed, limit = v["feed_salinity"], v["blowdown_salinity"]
    if feed >= limit:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the brine must leave with more salt than the feed has.",
            hint="Usual limits are near twice the salt of the sea.",
        )
    step = (top - bottom) / n
    mean = latent_heat(0.5 * (top + bottom))
    c = v["specific_heat"] / 1000.0
    y = c * step / mean
    flashed = 1.0 - (1.0 - y) ** n
    recycle = d / flashed
    rise = step + v["terminal_difference"] + v["stage_loss"]
    heat = recycle * c * rise  # kJ/h
    flow = heat / latent_heat(steam)
    ratio = d / flow
    if v["stage_loss"] >= step:
        raise scope_error(
            CALC_ID,
            f"each stage has only {step:.4g} °C, which the losses use up.",
            "Take fewer stages or a wider range of temperature.",
        )
    if top > 120.0:
        ctx.warn("scaling", "Above about 120 °C calcium sulfate scale forms from seawater.")
    makeup = d * limit / (limit - feed)
    return {
        "gain_ratio": ratio,
        "steam_flow": flow,
        "circulation_flow": recycle,
        "circulation_ratio": recycle / d,
        "makeup_flow": makeup,
        "blowdown_flow": makeup - d,
        "circulation_salinity": limit * (1.0 - flashed),
        "stage_drop": step,
        "heater_duty": heat / 3600.0,
        "heat_per_distillate": heat / d,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Multistage flash plant: gain ratio and brine circulation",
        version="1.0.0",
        summary=(
            "Distillate per kg of steam, brine circulation, make-up and blowdown of a multistage flash plant from "
            "the number of stages and the range of temperature."
        ),
        keywords=(
            "multistage flash",
            "MSF desalination",
            "gain output ratio",
            "performance ratio",
            "brine recirculation",
            "seawater distillation",
            "多级闪蒸",
            "造水比",
            "海水淡化",
            "盐水循环量",
            "闪蒸级数",
        ),
        inputs=(
            positive("distillate_flow", "Distillate wanted.", "kg/h", "D"),
            Param("stages", "Number of flash stages.", unit="1", symbol="n", whole=True, hard_min=1, hard_max=60),
            Param(
                "top_brine_temperature",
                "Temperature of the brine after the brine heater.",
                unit="degC",
                symbol="t_0",
                hard_min=0.01,
                hard_max=200.0,
            ),
            Param(
                "last_stage_temperature",
                "Temperature of the brine in the last stage.",
                unit="degC",
                symbol="t_n",
                hard_min=0.01,
                hard_max=200.0,
            ),
            Param(
                "steam_temperature",
                "Condensing temperature of the heating steam.",
                unit="degC",
                symbol="t_S",
                hard_min=0.01,
                hard_max=300.0,
            ),
            Param(
                "terminal_difference",
                "Difference between the vapour of a stage and the brine that leaves its condenser.",
                unit="delta_degC",
                symbol="Δt_c",
                hard_min=0.0,
            ),
            Param(
                "stage_loss",
                "Boiling point rise and lack of equilibrium in a stage.",
                unit="delta_degC",
                symbol="Δt_l",
                required=False,
                default=0.0,
                default_reason="losses not counted",
                hard_min=0.0,
            ),
            Param(
                "specific_heat",
                "Specific heat of the brine.",
                unit="J/(kg*K)",
                symbol="c_p",
                required=False,
                default=4000.0,
                default_reason="seawater of 3.5 %",
                hard_min=1000.0,
                hard_max=6000.0,
            ),
            Param("feed_salinity", "Salt in the feed, by mass.", symbol="S_f", hard_min=0.0, hard_max=0.12),
            Param(
                "blowdown_salinity",
                "Greatest salt content of the brine that is discharged.",
                symbol="S_b",
                hard_min=0.0,
                hard_max=0.25,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("gain_ratio", "Distillate per kg of steam.", "1", "R_G"),
            Output("steam_flow", "Heating steam.", "kg/h", "S"),
            Output("circulation_flow", "Brine through the brine heater.", "kg/h", "R"),
            Output("circulation_ratio", "Brine circulated per kg of distillate.", "1", "R_R"),
            Output("makeup_flow", "Seawater fed in as make-up.", "kg/h", "F"),
            Output("blowdown_flow", "Brine discharged.", "kg/h", "B"),
            Output(
                "circulation_salinity",
                "Salt content of the brine circulated, at the inlet of the first stage.",
                "1",
                "S_r",
            ),
            Output("stage_drop", "Temperature drop per stage.", "delta_degC", "Δt_s"),
            Output("heater_duty", "Heat of the brine heater.", "kW", "q"),
            Output("heat_per_distillate", "Heat per kg of distillate.", "kJ/kg", "e_D"),
        ),
        formulas=(
            "Δt_s = (t_0 − t_n)/n, y = c_p·Δt_s/(1000·r_m), r_m = r[(t_0 + t_n)/2]",
            "R = D/[1 − (1 − y)^n], R_R = R/D",
            "q = R·c_p/1000·(Δt_s + Δt_c + Δt_l)/3600, e_D = 3600·q/D",
            "S = 3600·q/r(t_S), R_G = D/S",
            "F = D·S_b/(S_b − S_f), B = F − D",
            "S_r = S_b·(1 − y)^n",
        ),
        assumptions=(
            ("All stages have the same temperature drop, the same latent heat and the same losses."),
            ("The brine circulates and is preheated in the condensers of the stages; the distillate holds no salt."),
        ),
        limitations=(
            (
                "The cooling water of the heat rejection stages and the heat lost with the distillate and the "
                "blowdown are not calculated."
            ),
            ("A long plant gains less than calculated because the losses take a greater part of each small step."),
        ),
        sources=(
            FLASH_STAGES,
            SALT_BALANCE,
            IF97,
        ),
        related=(
            "mechanical/D-2201",
            "mechanical/D-2206",
            "mechanical/D-1201",
            "mechanical/D-1202",
        ),
        formula=_formula,
    )
)

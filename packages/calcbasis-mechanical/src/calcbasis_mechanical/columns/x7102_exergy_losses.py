"""mechanical/X-7102 — exergy losses of a column."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._common import R_GAS, ZERO, own, positive, scope_error, temperature, value_error

CALC_ID = "mechanical/X-7102"


EXERGY = own(
    "Work value of heat and its losses",
    "Heat Q at the temperature T is worth Q·(1 − T_0/T); every step to a lower temperature or pressure loses some of it.",
)


def _formula(v, ctx):
    names = ("steam", "reboiler", "condenser", "coolant", "surroundings")
    steam, hot, cold, water, t0 = (v[f"{name}_temperature"] + ZERO for name in names)
    if not 0.0 < t0 < steam or min(hot, cold, water) <= 0.0:
        raise value_error(CALC_ID, "the steam must be hotter than the surroundings.", "Check the temperatures.")
    if not (steam > hot > cold > water):
        raise value_error(
            CALC_ID, "the temperatures must fall from steam over reboiler and condenser to the coolant.", "Check them."
        )
    flow = [v["vapor_flow"], v["top_pressure"], v["bottom_pressure"]]
    drop = 0.0
    if any(x is not None for x in flow):
        if any(x is None for x in flow):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the pressure loss needs vapor_flow, top_pressure and bottom_pressure.",
                hint="Leave out all three to count it with the column.",
            )
        if flow[2] < flow[1]:
            raise value_error(CALC_ID, "the pressure at the bottom is the higher one.", "Exchange the pressures.")
        drop = flow[0] / 3600.0 * R_GAS * t0 * math.log(flow[2] / flow[1])
    heat, away, work = v["reboiler_duty"], v["condenser_duty"], v["least_work"]
    supplied = heat * (1.0 - t0 / steam)
    losses = {
        "reboiler_loss": heat * t0 * (1.0 / hot - 1.0 / steam),
        "condenser_loss": away * t0 * (1.0 / water - 1.0 / cold),
        "coolant_exergy": away * (1.0 - t0 / water),
    }
    rest = supplied - sum(losses.values()) - drop - work
    if rest < 0.0:
        raise scope_error(
            CALC_ID,
            "the losses and the least work add up to more than the steam is worth.",
            "Check duties, temperatures and the least work.",
        )
    if water < t0:
        ctx.warn(
            "cold_coolant",
            "The coolant is colder than the surroundings: it brings work value of its own, shown as a negative number.",
        )
    if abs(away - heat) > 0.3 * heat:
        ctx.warn(
            "streams",
            "The duties differ by more than 30 %: feed or products carry much heat, which ends up in the loss of the column.",
        )
    out = {"supplied": supplied, **losses, "column_loss": rest, "efficiency": 100.0 * work / supplied}
    if flow[0] is not None:
        out["pressure_loss"] = drop
    out["largest_share"] = 100.0 * max(*losses.values(), drop, rest) / supplied
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Exergy losses of a distillation column: where the work value of the heat goes",
        version="1.0.0",
        summary=(
            "Share of the work value of the heating steam that is lost in the reboiler, the condenser, by "
            "pressure drop and inside the column, and the share that the separation itself needs."
        ),
        keywords=(
            "exergy analysis distillation",
            "exergy loss distillation column",
            "second law efficiency column",
            "lost work reboiler condenser",
            "精馏塔 㶲分析",
            "㶲损失",
            "有效能损失 精馏",
            "热力学第二定律效率 精馏",
            "损失功 再沸器",
        ),
        inputs=(
            positive("reboiler_duty", "Heat into the reboiler.", "kW", "Q_R"),
            temperature("steam_temperature", "Temperature at which the heating steam condenses.", "t_S"),
            temperature("reboiler_temperature", "Boiling temperature in the reboiler.", "t_R"),
            positive("condenser_duty", "Heat out of the condenser.", "kW", "Q_C"),
            temperature("condenser_temperature", "Temperature at which the overhead vapour condenses.", "t_C"),
            temperature("coolant_temperature", "Mean temperature of the coolant.", "t_W"),
            temperature(
                "surroundings_temperature",
                "Temperature of the surroundings.",
                "t_0",
                default=25.0,
                default_reason="usual reference",
            ),
            positive("least_work", "Least work of the separation, from mechanical/X-7101.", "kW", "W_m"),
            positive("vapor_flow", "Mean vapour flow in the column.", "kmol/h", "V", required=False),
            positive("top_pressure", "Pressure at the top.", "kPa", "P_t", required=False),
            positive("bottom_pressure", "Pressure at the bottom.", "kPa", "P_b", required=False),
        ),
        outputs=(
            Output("supplied", "Work value of the heat of the steam.", "kW", "E_S"),
            Output("reboiler_loss", "Lost by the temperature difference in the reboiler.", "kW", "E_R"),
            Output("condenser_loss", "Lost by the temperature difference in the condenser.", "kW", "E_C"),
            Output("coolant_exergy", "Carried away by the coolant.", "kW", "E_W"),
            Output("pressure_loss", "Lost by the pressure drop of the column.", "kW", "E_P"),
            Output("column_loss", "Lost inside the column by mixing on the stages, and with the streams.", "kW", "E_K"),
            Output("efficiency", "Least work over the work value of the steam.", "%", "η_E"),
            Output("largest_share", "Largest single loss over the work value of the steam.", "%", "δ_E"),
        ),
        formulas=(
            "E_S = Q_R·(1 − T_0/T_S)",
            "E_R = Q_R·T_0·(1/T_R − 1/T_S)",
            "E_C = Q_C·T_0·(1/T_W − 1/T_C)",
            "E_W = Q_C·(1 − T_0/T_W)",
            "E_P = V·R·T_0·ln(P_b/P_t)",
            "E_K = E_S − E_R − E_C − E_W − E_P − W_m",
            "η_E = 100·W_m/E_S, δ_E = 100·max(E_R, E_C, E_W, E_P, E_K)/E_S",
        ),
        assumptions=(
            "Heat is taken up and given off at constant temperatures.",
            (
                "Feed and products count with the least work of the separation only; heat that they bring or take "
                "ends up in the loss of the column."
            ),
            "The vapour is an ideal gas for the pressure drop.",
        ),
        limitations=(
            "A loss shows where something could be gained, not what it costs to gain it.",
            "With a hot feed or hot products make the balance of the streams first, mechanical/X-7006.",
        ),
        sources=(EXERGY,),
        related=(
            "mechanical/X-7101",
            "mechanical/X-7106",
            "mechanical/X-7103",
            "mechanical/X-7006",
        ),
        formula=_formula,
    )
)

"""mechanical/X-2309 — bottom temperature of a vacuum column from its pressure loss."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._antoine import ANTOINE, BASIS, antoine, constants
from ._common import own, positive, scope_error, temperature

CALC_ID = "mechanical/X-2309"


LOSS = own(
    "Pressure balance of a column under vacuum", "The boiling point is read at the pressure below the internals."
)


def _formula(v, ctx):
    curve = antoine(CALC_ID, v)
    top, bottom = v["top_pressure"], v["top_pressure"] + v["pressure_loss"]
    low, high = curve.temperature(top), curve.temperature(bottom)
    out = {
        "bottom_pressure": bottom,
        "bottom_temperature": high,
        "lossless_temperature": low,
        "temperature_rise": high - low,
        "sensitivity": 1.0 / (bottom * curve.slope(high)),
        "surface_temperature": curve.temperature(bottom + v["liquid_head"]),
    }
    limit = v["temperature_limit"]
    if limit is not None:
        allowed = curve.pressure(limit) - v["liquid_head"]
        if allowed <= top:
            raise scope_error(
                CALC_ID,
                "even without a pressure loss the bottoms are hotter than the limit.",
                "Lower the top pressure or the liquid head.",
            )
        out["allowed_pressure"], out["allowed_loss"] = allowed, allowed - top
        if v["stages"] is not None:
            out["allowed_loss_per_stage"] = (allowed - top) / v["stages"]
        if out["surface_temperature"] > limit:
            ctx.warn("above_limit", "The bottoms are hotter than their limit.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bottom temperature of a vacuum column from top pressure and pressure loss",
        version="1.0.0",
        summary=(
            "Pressure and temperature at the bottom of a column from the pressure at the top and the loss of the "
            "internals, and the largest loss that keeps a substance sensitive to heat below its limit."
        ),
        keywords=(
            "vacuum distillation bottom temperature",
            "pressure drop reboiler temperature",
            "allowable column pressure drop",
            "heat sensitive product distillation",
            "vacuum column pressure loss",
            "temperature rise from pressure drop",
            "减压精馏",
            "真空精馏塔釜温度",
            "塔压降 塔釜温度",
            "热敏物料精馏",
            "允许压降",
            "塔釜沸点",
        ),
        inputs=(
            *constants(),
            *BASIS,
            positive("top_pressure", "Pressure at the top of the column.", "kPa", "P_T"),
            Param(
                "pressure_loss",
                "Pressure loss from the top of the column to the reboiler.",
                unit="kPa",
                symbol="Δp",
                hard_min=0.0,
            ),
            temperature("temperature_limit", "Highest temperature that the bottoms can stand.", "t_m", required=False),
            Param(
                "liquid_head",
                "Pressure of the liquid above the heated surface in the reboiler.",
                unit="kPa",
                symbol="p_h",
                default=0.0,
                default_reason="left out",
                hard_min=0.0,
            ),
            Param("stages", "Ideal stages of the column.", symbol="N_S", hard_min=1.0, hard_max=1000.0, required=False),
        ),
        outputs=(
            Output("bottom_pressure", "Pressure at the bottom.", "kPa", "P_B"),
            Output("bottom_temperature", "Boiling point of the bottoms there.", "degC", "t_B"),
            Output("lossless_temperature", "Boiling point at the pressure of the top.", "degC", "t_T"),
            Output("temperature_rise", "Rise caused by the pressure loss.", "K", "Δt_B"),
            Output("sensitivity", "Rise per kPa at the bottom.", "K/kPa", "s_t"),
            Output("surface_temperature", "Boiling point under the liquid in the reboiler.", "degC", "t_S"),
            Output(
                "allowed_pressure",
                "Pressure at the bottom at the limit of temperature, less the liquid head.",
                "kPa",
                "P_m",
            ),
            Output("allowed_loss", "Largest pressure loss of the column.", "kPa", "Δp_m"),
            Output("allowed_loss_per_stage", "The same per ideal stage.", "kPa", "Δp_s"),
        ),
        formulas=(
            "P_B = P_T + Δp",
            "t_B = t_sat(P_B), t_T = t_sat(P_T), Δt_B = t_B − t_T",
            "s_t = 1/(dp/dt) at t_B",
            "t_S = t_sat(P_B + p_h)",
            "P_m = p_sat(t_m) − p_h",
            "Δp_m = P_m − P_T, Δp_s = Δp_m/N_S",
        ),
        assumptions=("The bottoms boil like the pure heavy substance whose Antoine constants are given.",),
        limitations=(
            "Bottoms with a rest of light component boil lower, with dissolved solids or tar higher.",
            "Decay depends on temperature and time; the limit of temperature is a value of the user.",
            "The wall of the reboiler is hotter than the liquid.",
        ),
        sources=(
            ANTOINE,
            LOSS,
        ),
        related=(
            "mechanical/X-1001",
            "mechanical/X-3110",
            "mechanical/X-7002",
            "mechanical/S-4004",
            "mechanical/S-4102",
        ),
        formula=_formula,
    )
)

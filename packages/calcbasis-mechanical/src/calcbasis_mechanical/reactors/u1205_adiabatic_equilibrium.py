"""mechanical/U-1205 — adiabatic equilibrium temperature and conversion."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import LECTURE_EQUILIBRIUM, ZERO, positive, scope_error, temperature
from ._equilibrium import HEAT_ROWS, PHASE, VANT_HOFF, AdiabaticReaction, phase_scale

CALC_ID = "mechanical/U-1205"


def _formula(v, ctx):
    reaction = AdiabaticReaction(CALC_ID, v, phase_scale(CALC_ID, v))
    t0 = v["inlet_temperature"] + ZERO
    if reaction.balance.log_quotient(0.0) >= reaction.log_k(t0):
        raise scope_error(CALC_ID, "the feed is at or beyond equilibrium at its temperature.", "Feed less product.")
    extent = reaction.adiabatic(0.0, t0)
    end = reaction.outlet(0.0, t0, extent)
    full = reaction.outlet(0.0, t0, reaction.balance.high)
    log = reaction.log_k(end)
    out = {
        "conversion": reaction.conversion(extent),
        "temperature_end": end - ZERO,
        "temperature_rise": end - t0,
        "conversion_isothermal": reaction.conversion(reaction.equilibrium(t0)),
        "rise_full": full - t0,
    }
    if abs(log) < 690.0:
        out["constant_end"] = math.exp(log)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Adiabatic equilibrium temperature and conversion",
        version="1.0.0",
        summary=(
            "Highest conversion that a reversible reaction can reach without cooling or heating, where the "
            "adiabatic line of the heat balance meets the equilibrium curve, for a gas or a liquid."
        ),
        keywords=(
            "adiabatic equilibrium temperature",
            "equilibrium conversion adiabatic reactor",
            "energy balance line",
            "maximum conversion exothermic reversible",
            "绝热平衡温度",
            "绝热平衡转化率",
            "平衡曲线",
            "操作线",
            "可逆放热反应",
        ),
        inputs=(
            PHASE,
            HEAT_ROWS,
            *VANT_HOFF,
            temperature("inlet_temperature", "Temperature of the feed.", "t_0"),
            positive("pressure", "Absolute pressure, for a gas.", "bar", "p", required=False),
            positive("volume_flow", "Volume flow of the feed, for a liquid.", "m**3/h", "q", required=False),
        ),
        outputs=(
            Output("conversion", "Conversion of the key reactant at the adiabatic equilibrium.", "1", "X_e"),
            Output("temperature_end", "Adiabatic equilibrium temperature.", "degC", "t_e"),
            Output("temperature_rise", "Temperature rise.", "delta_degC", "Δ t"),
            Output("constant_end", "Equilibrium constant there.", "1", "K_e"),
            Output("conversion_isothermal", "Equilibrium conversion if the feed temperature is kept.", "1", "X_i"),
            Output("rise_full", "Temperature rise at complete conversion.", "delta_degC", "Δ t_ad"),
        ),
        formulas=(
            "extent ξ: F_i = F_i0 + ν_i·ξ, X = |ν_1|·ξ/F_10",
            "T = T_0 − ξ·ΔH(T_0)/Σ(F_i0 + ν_i·ξ)·c_i, ΔH(T_0) = ΔH + Σν_i·c_i·(T_0 − T_R)",
            (
                "ln K(T) from K_R and ΔH as in mechanical/U-1202; equilibrium: Πa_i^ν_i = K(T), a_i = y_i·p in bar or "
                "C_i in mol/L"
            ),
        ),
        assumptions=("Constant heat capacities, no loss of heat, one reaction.",),
        limitations=(
            (
                "The reactor gets close to this conversion only with enough catalyst or time; mechanical/U-5101 gives "
                "the volume."
            ),
            (
                "A lower inlet temperature raises the equilibrium conversion of a reaction that releases heat, but "
                "the reaction must still start."
            ),
        ),
        sources=(LECTURE_EQUILIBRIUM,),
        related=(
            "mechanical/U-1203",
            "mechanical/U-1202",
            "mechanical/U-5103",
            "mechanical/U-5101",
        ),
        formula=_formula,
    )
)

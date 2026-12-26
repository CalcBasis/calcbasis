"""mechanical/U-9004 — rate and conversion of a free radical polymerization."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import one_of, positive, scope_error
from ._polymer import CARBON_LECTURE, INITIATOR, RADICAL_BALANCE, radicals

CALC_ID = "mechanical/U-9004"


def _formula(v, ctx):
    start, chains = radicals(v)
    decay = v["decomposition_constant"]
    rate = v["propagation_constant"] * v["monomer"] * chains
    reach = 2.0 * v["propagation_constant"] * chains / decay
    if one_of(CALC_ID, v, ("conversion", "time")) == "conversion":
        used = -math.log(1.0 - v["conversion"]) / reach
        if used >= 1.0:
            raise scope_error(
                CALC_ID, "the initiator runs out before this conversion.", "Use more or slower initiator."
            )
        x, seconds = v["conversion"], -2.0 * math.log(1.0 - used) / decay
    else:
        seconds = 3600.0 * v["time"]
        x = -math.expm1(reach * math.expm1(-decay * seconds / 2.0))
    if x > 0.3:
        ctx.warn("gel_effect", "Above about 30 % conversion the gel effect can make the reaction faster.")
    out = {
        "rate": rate,
        "initiation_rate": start,
        "radical_concentration": chains,
        "conversion_result": x,
        "time_result": seconds / 3600.0,
        "conversion_limit": -math.expm1(-reach),
        "initiator_left": math.exp(-decay * seconds),
        "half_life": math.log(2.0) / decay / 3600.0,
    }
    if v["molar_mass"] is not None:
        out["mass_rate"] = 3600.0 * rate * v["molar_mass"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Free radical polymerization: rate, conversion and time",
        version="1.0.0",
        summary=(
            "Rate of a free radical polymerization at the start, conversion after a time or time for a conversion "
            "while the initiator decays, the highest conversion that the initiator allows, and the monomer turned "
            "over per volume."
        ),
        keywords=(
            "free radical polymerization",
            "polymerization rate",
            "initiator",
            "dead-end polymerization",
            "radical concentration",
            "conversion time batch",
            "自由基聚合",
            "聚合速率",
            "引发剂",
            "转化率",
            "链引发",
            "自由基浓度",
            "死端聚合",
        ),
        inputs=(
            *INITIATOR,
            Param(
                "conversion",
                "Wanted conversion of the monomer. Give this or the time.",
                unit="1",
                symbol="X_g",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.9999,
                required=False,
            ),
            positive("time", "Time of polymerization.", "h", "θ_g", required=False),
            positive("molar_mass", "Molar mass of the monomer, for the mass flow.", "g/mol", "M_M", required=False),
        ),
        outputs=(
            Output("rate", "Rate of polymerization at the start.", "mol/(L*s)", "R_p"),
            Output("initiation_rate", "Rate at which chains start.", "mol/(L*s)", "R_i"),
            Output("radical_concentration", "Concentration of the growing chains at the start.", "mol/L", "C_r"),
            Output("conversion_result", "Conversion of the monomer.", "1", "X"),
            Output("time_result", "Time.", "h", "θ"),
            Output("conversion_limit", "Highest conversion, with all initiator used up.", "1", "X_m"),
            Output("initiator_left", "Share of the initiator left.", "1", "y_I"),
            Output("half_life", "Half-life of the initiator.", "h", "θ_h"),
            Output("mass_rate", "Mass of polymer formed per volume and time at the start.", "kg/(m**3*h)", "w_p"),
        ),
        formulas=(
            "R_i = 2·f·k_d·I_0, C_r = √(R_i/(2·k_t)), R_p = k_p·M_0·C_r",
            "−ln(1 − X) = (2·k_p·C_r/k_d)·[1 − exp(−k_d·θ/2)]",
            "X_m = 1 − exp(−2·k_p·C_r/k_d), y_I = exp(−k_d·θ), θ_h = ln 2/k_d",
        ),
        assumptions=(
            (
                "The radicals are in a steady state, constants and volume do not change, and long chains use up "
                "nearly all the monomer."
            ),
            "Constant temperature, no inhibitor, no initiator added later.",
        ),
        limitations=(
            (
                "Above about 20 to 30 % conversion in bulk the termination slows down (gel effect) and the reaction "
                "runs faster than here."
            ),
            "Emulsion polymerization follows other laws.",
            "Some tables count the termination as k_t·[M·]² without the 2: then put in half their value.",
        ),
        sources=(
            CARBON_LECTURE,
            RADICAL_BALANCE,
        ),
        related=(
            "mechanical/U-9005",
            "mechanical/U-9009",
            "mechanical/U-2101",
        ),
        formula=_formula,
    )
)

"""mechanical/X-5004 — absorber in parallel flow."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import one_of, own, positive, scope_error, value_error

CALC_ID = "mechanical/X-5004"


PARALLEL_FLOW = own(
    "Rate and balance of an absorber in parallel flow",
    "The driving force falls as an exponential along the packing; counterflow from the same equations.",
)


def _formula(v, ctx):
    name = one_of(CALC_ID, v, "transfer_units", "outlet_gas")
    gas, liquid, m, y1, x1 = v["gas_flow"], v["liquid_flow"], v["slope"], v["inlet_gas"], v["inlet_liquid"]
    if y1 <= m * x1:
        raise value_error(CALC_ID, "the liquid would give solute to the gas.", "Check the inlet contents.")
    s = m * gas / liquid
    end = (s * y1 + m * x1) / (1.0 + s)
    if name == "outlet_gas":
        if not end < v["outlet_gas"] < y1:
            raise scope_error(CALC_ID, f"parallel flow only reaches {end:.4g}.", "Use more liquid or counterflow.")
        n = math.log((y1 - end) / (v["outlet_gas"] - end)) / (1.0 + s)
    else:
        n = v["transfer_units"]
    out = end + (y1 - end) * math.exp(-min(n * (1.0 + s), 700.0))
    if abs(s - 1.0) < 1e-7:
        rest = 1.0 / (1.0 + n)
    else:
        power = n * (1.0 - s)
        rest = 0.0 if power > 700.0 else (1.0 - s) / (math.exp(power) - s)
    return {
        "outlet_gas_content": out,
        "outlet_liquid_content": x1 + gas * (y1 - out) / liquid,
        "removal": 1.0 - out / y1,
        "equilibrium_gas": end,
        "transfer_units_used": n,
        "counterflow_gas": m * x1 + (y1 - m * x1) * rest,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Absorber with gas and liquid in parallel flow",
        version="1.0.0",
        summary=(
            "Outlet of an absorber in which gas and liquid run the same way, the best it can reach with any "
            "height, and what the same packing gives in counterflow."
        ),
        keywords=(
            "cocurrent absorber",
            "parallel flow absorption",
            "downflow packed absorber",
            "cocurrent versus countercurrent absorber",
            "并流吸收",
            "并流 填料塔",
            "同向流 吸收",
            "并流 逆流 对比",
        ),
        inputs=(
            positive("gas_flow", "Gas flow, free of solute.", "kmol/h", "G"),
            positive("liquid_flow", "Liquid flow, free of solute.", "kmol/h", "L"),
            positive("slope", "Slope of the equilibrium line, y over x.", "1", "m"),
            Param(
                "inlet_gas",
                "Moles of solute per mole of gas at the inlet.",
                symbol="y_1",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.2,
            ),
            Param(
                "inlet_liquid",
                "Moles of solute per mole of liquid at the inlet.",
                symbol="x_1",
                default=0.0,
                default_reason="fresh liquid",
                hard_min=0.0,
                hard_max=0.2,
            ),
            positive(
                "transfer_units", "Gas side transfer units of the packing.", "1", "N", hard_max=1000.0, required=False
            ),
            positive(
                "outlet_gas",
                "Solute in the gas wanted at the outlet, for the transfer units.",
                "1",
                "y_2",
                required=False,
            ),
        ),
        outputs=(
            Output("outlet_gas_content", "Solute in the gas at the outlet.", "1", "y_a"),
            Output("outlet_liquid_content", "Solute in the liquid at the outlet.", "1", "x_2"),
            Output("removal", "Part of the solute removed from the gas.", "1", "η"),
            Output("equilibrium_gas", "Lowest content in the gas with endless packing.", "1", "y_e"),
            Output("transfer_units_used", "Transfer units.", "1", "N_u"),
            Output("counterflow_gas", "Content at the outlet in counterflow with the same transfer units.", "1", "y_c"),
        ),
        formulas=(
            "S = m·G/L",
            "y_e = [S·y_1 + m·x_1]/(1 + S)",
            "y_a = y_e + (y_1 − y_e)·exp[−N_u·(1 + S)]",
            "N_u = ln[(y_1 − y_e)/(y_2 − y_e)]/(1 + S), when y_2 is given",
            "x_2 = x_1 + G·(y_1 − y_a)/L",
            "η = 1 − y_a/y_1",
            "y_c = m·x_1 + (y_1 − m·x_1)·(1 − S)/{exp[N_u·(1 − S)] − S}",
        ),
        assumptions=(
            "Dilute gas and liquid, straight equilibrium line, plug flow of both.",
            "The height of a transfer unit is the same in both directions.",
        ),
        limitations=(
            "Parallel flow cannot flood and allows high velocities, but one bed gives at most one ideal stage.",
            "A fast reaction with excess reagent makes m close to zero; then both directions give the same.",
        ),
        sources=(PARALLEL_FLOW,),
        related=(
            "mechanical/S-4107",
            "mechanical/X-5001",
            "mechanical/X-5203",
        ),
        formula=_formula,
    )
)

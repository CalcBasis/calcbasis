"""mechanical/X-6009 — physical solvent with flash stages."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import fraction, inner_fraction, own, positive, value_error
from ._degas import release

CALC_ID = "mechanical/X-6009"


PHYSICAL = own(
    "Henry law in an absorber and in flash stages",
    "Balances of each dissolved gas; the vapour of a flash has the sum of partial pressures equal to its pressure.",
)


def _formula(v, ctx):
    gas, pressure, rows = v["gas_flow"], v["pressure"], v["components"]
    if sum(row["fraction"] for row in rows) > 1.0 + 1e-9:
        raise value_error(CALC_ID, "the mole fractions add up to more than 1.", "Check the table.")
    first = rows[0]
    if first["fraction"] <= 0.0:
        raise value_error(CALC_ID, "the first gas must be present.", "Check the first row.")
    taken = v["removal"] * gas * first["fraction"]
    solvent = taken * first["henry_constant"] / (v["saturation"] * first["fraction"] * pressure)
    amounts = [taken]
    amounts += [row["fraction"] * min(gas, solvent * pressure / row["henry_constant"]) for row in rows[1:]]
    others = sum(row["fraction"] for row in rows[1:]) * gas
    out = {"solvent_flow": solvent, "absorbed_first": taken, "absorbed_others": sum(amounts[1:])}
    out["loss_others"] = sum(amounts[1:]) / others if others > 0.0 else 0.0
    last = pressure
    for j, stage in enumerate(v["flash_pressures"], 1):
        p = stage["pressure"]
        if p >= last:
            raise value_error(CALC_ID, "the flash pressures must fall from stage to stage.", "Sort the table.")
        last = p
        free = release(amounts, [solvent * p / row["henry_constant"] for row in rows])
        amounts = [n - g for n, g in zip(amounts, free, strict=True)]
        out[f"flash_gas_{j}"] = sum(free)
        if sum(free) > 0.0:
            out[f"flash_content_{j}"] = free[0] / sum(free)
    lean = amounts[0] / solvent
    out["lean_content"] = lean
    out["lean_gas_content"] = first["henry_constant"] * lean / pressure
    if out["lean_gas_content"] > (1.0 - v["removal"]) * first["fraction"]:
        ctx.warn("not_lean", "The flashed solvent is too rich to reach the wanted removal: regenerate it further.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Physical solvent for carbon dioxide: circulation and flash stages",
        version="1.0.0",
        summary=(
            "Solvent needed to wash a gas out at high pressure by physical absorption, what else dissolves, and "
            "the gas set free in up to four flash stages at falling pressure."
        ),
        keywords=(
            "physical solvent CO2 removal",
            "flash regeneration solvent",
            "water wash carbon dioxide",
            "propylene carbonate methanol wash",
            "co-absorbed methane",
            "物理溶剂 脱碳",
            "物理吸收 分级闪蒸",
            "碳酸丙烯酯 脱碳",
            "甲醇洗 循环量",
            "闪蒸再生",
        ),
        inputs=(
            positive("gas_flow", "Gas at the inlet.", "kmol/h", "V"),
            positive("pressure", "Absolute pressure of the absorber.", "kPa", "P"),
            Param(
                "components",
                "The gases that dissolve; the first is the one to be removed.",
                kind="table",
                min_rows=1,
                max_rows=5,
                fields=(
                    fraction("fraction", "Mole fraction in the gas.", "y_i"),
                    positive(
                        "henry_constant",
                        "Henry constant: partial pressure over mole fraction in the solvent.",
                        "kPa",
                        "H_i",
                    ),
                ),
            ),
            inner_fraction("removal", "Part of the first gas to be removed.", "η"),
            Param(
                "saturation",
                "Content of the first gas in the rich solvent over that of equilibrium.",
                symbol="f",
                default=0.8,
                default_reason="a value to start with",
                hard_min=0.01,
                hard_max=1.0,
            ),
            Param(
                "flash_pressures",
                "Absolute pressures of the flash stages, falling.",
                kind="table",
                min_rows=1,
                max_rows=4,
                fields=(positive("pressure", "Absolute pressure of the stage.", "kPa", "p_j"),),
            ),
        ),
        outputs=(
            Output("solvent_flow", "Solvent circulated.", "kmol/h", "L"),
            Output("absorbed_first", "First gas taken up.", "kmol/h", "n_1"),
            Output("absorbed_others", "Other gases taken up.", "kmol/h", "n_o"),
            Output("loss_others", "Part of the other gases that is taken up.", "1", "r_o"),
            Output("flash_gas_1", "Gas set free in stage 1.", "kmol/h", "G_1"),
            Output("flash_gas_2", "Gas set free in stage 2.", "kmol/h", "G_2"),
            Output("flash_gas_3", "Gas set free in stage 3.", "kmol/h", "G_3"),
            Output("flash_gas_4", "Gas set free in stage 4.", "kmol/h", "G_4"),
            Output("flash_content_1", "Mole fraction of the first gas in the gas of stage 1.", "1", "z_1"),
            Output("flash_content_2", "Mole fraction of the first gas in the gas of stage 2.", "1", "z_2"),
            Output("flash_content_3", "Mole fraction of the first gas in the gas of stage 3.", "1", "z_3"),
            Output("flash_content_4", "Mole fraction of the first gas in the gas of stage 4.", "1", "z_4"),
            Output("lean_content", "Mole fraction of the first gas left in the solvent.", "1", "x_L"),
            Output(
                "lean_gas_content",
                "Content in the gas that would be in equilibrium with this solvent in the absorber.",
                "1",
                "y_L",
            ),
        ),
        formulas=(
            "n_1 = η·V·y_1, L = n_1·H_1/(f·y_1·P)",
            "other gases: n_i = y_i·min(V, L·P/H_i)",
            "flash at p_j: Σ n_i/(G + L·p_j/H_i) = 1, no gas if Σ n_i·H_i/(L·p_j) ≤ 1",
            "gas set free: g_i = n_i·G/(G + L·p_j/H_i), z = g_1/G",
            "n_i of the next stage: n_i − g_i",
            "x_L = n_1/L after the last stage, y_L = H_1·x_L/P",
        ),
        assumptions=(
            "Henry law for every gas, each on its own; the solvent does not evaporate.",
            "The same temperature in absorber and flash stages; the solvent count starts with fresh solvent.",
            "The other gases reach equilibrium at the bottom of the absorber.",
        ),
        limitations=(
            "The solvent cools when the gas leaves it, which binds more gas than counted here.",
            "If y_L is above the content wanted in the clean gas, add a vacuum stage or strip with inert gas.",
        ),
        sources=(PHYSICAL,),
        related=(
            "mechanical/X-1501",
            "mechanical/X-1502",
            "mechanical/X-5007",
            "mechanical/X-6001",
        ),
        formula=_formula,
    )
)

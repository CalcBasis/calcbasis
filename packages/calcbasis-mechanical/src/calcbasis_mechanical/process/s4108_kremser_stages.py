"""mechanical/S-4108 — stages of an absorber or stripper after Kremser."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import KREMSER, positive

CALC_ID = "mechanical/S-4108"


def separation_factor(v) -> tuple[float, float]:
    """Absorption factor (or stripping factor) and the solute content in equilibrium with the other stream."""
    absorption = v["liquid_flow"] / (v["equilibrium_slope"] * v["gas_flow"])
    if v["duty"] == "absorption":
        return absorption, v["equilibrium_slope"] * v["other_inlet"]
    return 1.0 / absorption, v["other_inlet"] / v["equilibrium_slope"]


def check_contents(calc_id: str, inlet: float, outlet: float, floor: float) -> None:
    if not floor < outlet < inlet:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: the outlet must lie between the equilibrium with the other stream ({floor:.4g}) and the inlet.",
            hint="Clean the other stream better, or accept a higher outlet content.",
        )


def _formula(v, ctx):
    factor, floor = separation_factor(v)
    inlet = v["inlet"]
    if (v["outlet"] is None) == (v["stages"] is None):
        raise CalcError(
            "missing_input" if v["outlet"] is None else "invalid_value",
            f"{CALC_ID}: give exactly one of outlet and stages.",
            hint="With the outlet you get the stages, with the stages the outlet.",
        )
    if inlet <= floor:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the stream takes up solute instead of losing it.",
            hint="The other stream already holds more than the equilibrium allows; check duty and both inlets.",
        )
    even = abs(factor - 1.0) < 1e-9
    if v["outlet"] is not None:
        outlet = v["outlet"]
        check_contents(CALC_ID, inlet, outlet, floor)
        ratio = (inlet - floor) / (outlet - floor)
        inner = ratio * (1.0 - 1.0 / factor) + 1.0 / factor
        if inner <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: this outlet cannot be reached with any number of stages. No result is returned.",
                hint="The separation factor is below 1: raise the flow of the stream that takes up the solute.",
            )
        stages = ratio - 1.0 if even else math.log(inner) / math.log(factor)
    else:
        stages = v["stages"]
        left = 1.0 / (1.0 + stages) if even else (factor - 1.0) / (factor ** (stages + 1.0) - 1.0)
        outlet = floor + (inlet - floor) * left
    if factor < 1.0:
        ctx.warn("factor_below_one", "With a factor below 1 more stages soon stop helping; 1.5 to 2 is usual.")
    share = (inlet - outlet) / inlet
    least = (inlet - outlet) / (inlet - floor)
    moved = inlet - outlet
    if v["duty"] == "absorption":
        other = v["other_inlet"] + moved * v["gas_flow"] / v["liquid_flow"]
    else:
        other = v["other_inlet"] + moved * v["liquid_flow"] / v["gas_flow"]
    return {
        "ideal_stages": stages,
        "outlet_content": outlet,
        "separation_factor": factor,
        "removed_share": share,
        "minimum_factor": least,
        "other_outlet": other,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Ideal stages of an absorber or stripper after Kremser",
        version="1.0.0",
        summary=(
            "Number of ideal stages that a tray absorber or stripper needs for an outlet content, or the outlet "
            "content for a number of stages. From the absorption factor L/(m·G), with the solute removed and the "
            "least flow of the other stream."
        ),
        keywords=(
            "Kremser equation",
            "absorption factor",
            "number of stages absorber",
            "stripping factor",
            "scrubber stages",
            "gas absorption column",
            "minimum liquid flow absorber",
            "吸收因子",
            "克伦舍尔方程",
            "吸收塔理论板数",
            "解吸塔",
            "汽提",
            "最小液气比",
        ),
        inputs=(
            Param(
                "duty",
                "absorption: the gas is cleaned by the liquid; stripping: the liquid is cleaned by the gas.",
                kind="choice",
                choices=("absorption", "stripping"),
                required=False,
                default="absorption",
                default_reason="scrubbing of a gas",
            ),
            positive("gas_flow", "Molar flow of the gas without the solute.", "kmol/h", "G_s"),
            positive("liquid_flow", "Molar flow of the liquid without the solute.", "kmol/h", "L_s"),
            positive(
                "equilibrium_slope",
                "Slope m of the equilibrium line: mole ratio in the gas over mole ratio in the liquid.",
                "1",
                "m",
            ),
            positive("inlet", "Mole ratio of the solute in the stream to be cleaned, at its inlet.", "1", "Z_1"),
            Param(
                "other_inlet",
                "Mole ratio of the solute in the other stream at its inlet.",
                symbol="Z_o",
                required=False,
                default=0.0,
                default_reason="the other stream enters clean",
                hard_min=0.0,
            ),
            positive("outlet", "Mole ratio wanted at the outlet of the cleaned stream.", "1", "Z_2", required=False),
            positive("stages", "Ideal stages of a column you have.", "1", "N_g", required=False, hard_max=1000.0),
        ),
        outputs=(
            Output("ideal_stages", "Ideal stages.", "1", "N"),
            Output("outlet_content", "Mole ratio at the outlet of the cleaned stream.", "1", "Z_2u"),
            Output("separation_factor", "Absorption factor A, or 1/A for stripping.", "1", "S_f"),
            Output("removed_share", "Share of the solute removed.", "1", "x_r"),
            Output("minimum_factor", "Least factor for this outlet, with endless stages.", "1", "S_min"),
            Output("other_outlet", "Mole ratio in the other stream at its outlet.", "1", "Z_o2"),
        ),
        formulas=(
            "A = L_s/(m·G_s); S_f = A for absorption, 1/A for stripping",
            "Z_e = m·Z_o for absorption, Z_o/m for stripping",
            "N = ln[(Z_1 − Z_e)/(Z_2 − Z_e)·(1 − 1/S_f) + 1/S_f]/ln S_f; for S_f = 1: N = (Z_1 − Z_2)/(Z_2 − Z_e)",
            "Z_2u = Z_e + (Z_1 − Z_e)·(S_f − 1)/(S_f^(N+1) − 1), if N_g is given",
            "x_r = (Z_1 − Z_2)/Z_1, S_min = (Z_1 − Z_2)/(Z_1 − Z_e)",
            "Z_o2 = Z_o + (Z_1 − Z_2)·G_s/L_s for absorption, with L_s/G_s for stripping",
        ),
        assumptions=(("Straight equilibrium and operating lines in mole ratios, constant temperature, one solute."),),
        limitations=(
            ("Heat of absorption bends the equilibrium line in rich gases."),
            ("Real trays of absorbers often reach only a small part of an ideal stage."),
            ("For a packed column use mechanical/S-4107."),
        ),
        sources=(KREMSER,),
        related=(
            "mechanical/S-4107",
            "mechanical/S-4010",
            "mechanical/S-4106",
        ),
        formula=_formula,
    )
)

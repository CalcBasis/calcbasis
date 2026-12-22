"""mechanical/S-4107 — height of a packed absorber from transfer units."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import EPA_ABSORBER, KREMSER, positive
from .s4108_kremser_stages import check_contents, separation_factor

CALC_ID = "mechanical/S-4107"


def _formula(v, ctx):
    factor, floor = separation_factor(v)
    inlet, outlet = v["inlet"], v["outlet"]
    check_contents(CALC_ID, inlet, outlet, floor)
    ratio = (inlet - floor) / (outlet - floor)
    if abs(factor - 1.0) < 1e-9:
        units, plate = ratio - 1.0, 1.0
    else:
        inner = ratio * (1.0 - 1.0 / factor) + 1.0 / factor
        if inner <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: this outlet cannot be reached with any height. No result is returned.",
                hint="The separation factor is below 1: raise the flow of the stream that takes up the solute.",
            )
        units = math.log(inner) / (1.0 - 1.0 / factor)
        plate = math.log(1.0 / factor) / (1.0 / factor - 1.0)
    height_unit = v["own_film_height"] + v["other_film_height"] / factor
    height = units * height_unit
    if factor < 1.0:
        ctx.warn("factor_below_one", "With a factor below 1 more height soon stops helping; 1.5 to 2 is usual.")
    return {
        "packed_height": height * v["height_margin"],
        "transfer_units": units,
        "height_of_transfer_unit": height_unit,
        "height_of_plate": height_unit * plate,
        "ideal_stages": units / plate,
        "separation_factor": factor,
        "removed_share": (inlet - outlet) / inlet,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Packed height of an absorber or stripper from transfer units",
        version="1.0.0",
        summary=(
            "Height of packing for a scrubber, absorber or stripper as the number of transfer units times the "
            "height of one. With the absorption factor, the height that equals an ideal stage and the number of "
            "such stages."
        ),
        keywords=(
            "number of transfer units",
            "NTU HTU",
            "height of transfer unit",
            "packed scrubber height",
            "packing height absorber",
            "HETP",
            "Colburn equation",
            "传质单元数",
            "传质单元高度",
            "填料层高度",
            "等板高度",
            "洗涤塔填料高度",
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
            positive("outlet", "Mole ratio wanted at the outlet of the cleaned stream.", "1", "Z_2"),
            Param(
                "other_inlet",
                "Mole ratio of the solute in the other stream at its inlet.",
                symbol="Z_o",
                required=False,
                default=0.0,
                default_reason="the other stream enters clean",
                hard_min=0.0,
            ),
            positive(
                "own_film_height",
                "Height of a transfer unit for the film of the cleaned stream, or the overall height based on that "
                "stream, from the maker of the packing or a test.",
                "m",
                "H_1",
            ),
            Param(
                "other_film_height",
                "Height of a transfer unit for the film of the other stream; leave out with an overall height.",
                unit="m",
                symbol="H_2",
                required=False,
                default=0.0,
                default_reason="own_film_height is the overall value",
                hard_min=0.0,
            ),
            positive(
                "height_margin",
                "Factor on the height for uneven flow.",
                "1",
                "f_h",
                required=False,
                default=1.0,
                default_reason="no allowance",
            ),
        ),
        outputs=(
            Output("packed_height", "Height of the packing.", "m", "H"),
            Output("transfer_units", "Number of overall transfer units of the cleaned stream.", "1", "N_tu"),
            Output("height_of_transfer_unit", "Height of one overall transfer unit.", "m", "H_tu"),
            Output("height_of_plate", "Height that equals one ideal stage.", "m", "H_p"),
            Output("ideal_stages", "Ideal stages of the same separation.", "1", "N"),
            Output("separation_factor", "Absorption factor A, or 1/A for stripping.", "1", "S_f"),
            Output("removed_share", "Share of the solute removed.", "1", "x_r"),
        ),
        formulas=(
            "S_f = L_s/(m·G_s) for absorption, m·G_s/L_s for stripping",
            "Z_e = m·Z_o for absorption, Z_o/m for stripping",
            "N_tu = ln[(Z_1 − Z_e)/(Z_2 − Z_e)·(1 − 1/S_f) + 1/S_f]/(1 − 1/S_f); for S_f = 1: N_tu = (Z_1 − Z_2)/(Z_2 − Z_e)",
            "H_tu = H_1 + H_2/S_f, H = f_h·N_tu·H_tu",
            "H_p = H_tu·ln(1/S_f)/(1/S_f − 1), N = N_tu·H_tu/H_p",
            "x_r = (Z_1 − Z_2)/Z_1",
        ),
        assumptions=(("Dilute solute, straight equilibrium and operating lines, constant temperature."),),
        limitations=(
            (
                "The height of a transfer unit depends on packing, flows and system; the result is only as good "
                "as that value."
            ),
            ("Split tall beds and distribute the liquid again; support plates and distributors need extra height."),
            ("A solute that reacts at once in the liquid has almost no back pressure: enter a very small slope."),
        ),
        sources=(
            EPA_ABSORBER,
            KREMSER,
        ),
        related=(
            "mechanical/S-4108",
            "mechanical/S-4102",
            "mechanical/S-4106",
        ),
        formula=_formula,
    )
)

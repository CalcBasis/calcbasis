"""mechanical/X-5005 — recirculated liquid over an absorber."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import fraction, inner_fraction, own, positive, scope_error, value_error

CALC_ID = "mechanical/X-5005"


LOOP = own(
    "Balance of an absorber with recirculation",
    "Derived from the balances of the column and of the mixing point and the transfer units for straight lines.",
)


def _formula(v, ctx):
    gas, y1, y2, m = v["gas_flow"], v["gas_in"], v["gas_out"], v["slope"]
    fresh, x0, r = v["fresh_liquid"], v["fresh_content"], v["recirculation"]
    if y2 >= y1:
        raise value_error(CALC_ID, "the gas has to leave leaner than it enters.", "Check the two fractions.")
    x1 = x0 + gas * (y1 - y2) / fresh
    if m * x1 >= y1:
        raise scope_error(CALC_ID, "the fresh liquid cannot take up this amount.", "Raise the flow of fresh liquid.")
    if m * x0 >= y2:
        raise scope_error(CALC_ID, "the fresh liquid is not lean enough for this outlet.", "Take a cleaner liquid.")

    def units(r):
        top = m * (x0 + r * x1) / (1.0 + r)
        if top >= y2:
            raise scope_error(
                CALC_ID,
                "the mixed liquid at the top is too rich for this outlet.",
                f"Keep the recirculation below {limit:.4g}.",
            )
        part = 1.0 - m * gas / (fresh * (1.0 + r))
        ratio = (y1 - y2) / (y2 - top)
        return ratio if abs(part * (1.0 + ratio)) < 1e-9 else math.log1p(ratio * part) / part

    limit = (y2 / m - x0) / (x1 - y2 / m) if x1 > y2 / m else None
    with_it, without = units(r), units(0.0)
    out = {
        "tower_liquid": fresh * (1.0 + r),
        "liquid_out": x1,
        "liquid_in": (x0 + r * x1) / (1.0 + r),
        "transfer_units": with_it,
        "once_through": without,
        "height_ratio": with_it / without,
        "absorption_factor": fresh * (1.0 + r) / (m * gas),
    }
    if limit is not None:
        out["largest_recirculation"] = limit
    if y1 > 0.1:
        ctx.warn("rich_gas", "Above about 10 % in the gas the flows change over the column.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Absorber with recirculated liquid: transfer units with and without it",
        version="1.0.0",
        summary=(
            "Effect of pumping part of the liquid round an absorber: liquid load, content at the top, transfer "
            "units needed with and without recirculation, and the largest recirculation that still reaches the "
            "outlet value."
        ),
        keywords=(
            "scrubber liquid recirculation",
            "recirculation ratio absorber",
            "transfer units with recycle",
            "blowdown scrubber concentration",
            "wetting rate by recirculation",
            "packed scrubber pump-around",
            "吸收塔液体循环",
            "循环喷淋",
            "部分循环吸收",
            "循环比",
            "喷淋密度不足循环",
            "洗涤塔循环液",
        ),
        inputs=(
            positive("gas_flow", "Flow of the gas.", "kmol/h", "G"),
            inner_fraction("gas_in", "Mole fraction in the gas at the inlet.", "y_1"),
            inner_fraction("gas_out", "Mole fraction in the gas at the outlet.", "y_2"),
            positive("slope", "Slope m of the equilibrium line y = m·x.", "1", "m"),
            positive("fresh_liquid", "Flow of fresh liquid.", "kmol/h", "L_0"),
            fraction(
                "fresh_content", "Mole fraction in the fresh liquid.", "x_0", default=0.0, default_reason="clean liquid"
            ),
            Param(
                "recirculation", "Liquid pumped round over the fresh liquid.", symbol="r", hard_min=0.0, hard_max=1e6
            ),
        ),
        outputs=(
            Output("tower_liquid", "Liquid that runs over the packing.", "kmol/h", "L"),
            Output("liquid_out", "Mole fraction in the liquid at the bottom, which is the purge.", "1", "x_1"),
            Output("liquid_in", "Mole fraction in the mixed liquid at the top.", "1", "x_2"),
            Output("transfer_units", "Transfer units (gas side) with recirculation.", "1", "N_r"),
            Output("once_through", "Transfer units (gas side) without recirculation.", "1", "N_0"),
            Output("height_ratio", "Transfer units with over those without recirculation.", "1", "r_N"),
            Output("absorption_factor", "Absorption factor of the liquid over the packing.", "1", "A"),
            Output(
                "largest_recirculation",
                "Recirculation at which the height would become infinite; left out when there is none.",
                "1",
                "r_m",
            ),
        ),
        formulas=(
            "x_1 = x_0 + G·(y_1 − y_2)/L_0",
            "L = L_0·(1 + r), x_2 = (x_0 + r·x_1)/(1 + r)",
            "A = L/(m·G)",
            "N_r = ln[(y_1 − m·x_2)/(y_2 − m·x_2)·(1 − 1/A) + 1/A]/(1 − 1/A)",
            "N_0 = N_r for r = 0, r_N = N_r/N_0",
            "r_m = (y_2/m − x_0)/(x_1 − y_2/m) for x_1 > y_2/m",
        ),
        assumptions=(
            "The gas is thin, the flows and the slope are constant over the column.",
            "The fresh liquid mixes completely with the recirculated liquid ahead of the distributor.",
            "The purge has the content of the liquid at the bottom.",
        ),
        limitations=(
            "More liquid wets the packing better and shortens a transfer unit; that gain is not in the ratio.",
            ("If the substance reacts at once in the liquid the slope is close to 0 and recirculation costs nothing."),
            "The pressure drop and the flooding limit go with the liquid over the packing: mechanical/S-4101.",
        ),
        sources=(LOOP,),
        related=(
            "mechanical/S-4107",
            "mechanical/S-4108",
            "mechanical/S-4106",
            "mechanical/X-5007",
        ),
        formula=_formula,
    )
)

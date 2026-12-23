"""mechanical/D-5310 — height of an extraction column by transfer units."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import TRANSFER_UNITS, one_of, positive, scope_error

CALC_ID = "mechanical/D-5310"


def _formula(v, ctx):
    x1, x2, y2 = v["feed_concentration"], v["raffinate_concentration"], v["solvent_concentration"]
    if x2 >= x1:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the raffinate must hold less solute than the feed.",
            hint="The solute moves from the feed into the solvent.",
        )
    ratio, m = v["feed_to_solvent"], v["distribution_ratio"]
    y1 = y2 + ratio * (x1 - x2)
    first, last = x1 - y1 / m, x2 - y2 / m
    if first <= 0.0 or last <= 0.0:
        raise scope_error(
            CALC_ID,
            "the solvent cannot take up this much solute: the driving force ends inside the column.",
            "Use more solvent, a purer solvent or accept more solute in the raffinate.",
        )
    r = first / last
    mean = last * (r - 1.0) / math.log(r) if abs(r - 1.0) > 1e-9 else 0.5 * (first + last)
    units = (x1 - x2) / mean
    out = {
        "transfer_units": units,
        "extract_concentration": y1,
        "mean_driving_force": mean,
        "extraction_factor": m / ratio,
        "extracted_share": (x1 - x2) / x1,
    }
    if one_of(CALC_ID, v, ("unit_height", "column_height")) == "unit_height":
        out["height"] = units * v["unit_height"]
        out["height_of_unit"] = v["unit_height"]
    else:
        out["height"] = v["column_height"]
        out["height_of_unit"] = v["column_height"] / units
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Height of an extraction column from transfer units",
        version="1.0.0",
        summary=(
            "Number of transfer units of a countercurrent extraction column from the concentrations at both ends, "
            "and the active height with a known height of a transfer unit, or that height from a column that was "
            "tested."
        ),
        keywords=(
            "transfer units extraction",
            "NTU HTU",
            "extraction column height",
            "overall raffinate transfer unit",
            "logarithmic mean driving force",
            "传质单元数",
            "传质单元高度",
            "萃取塔高度",
            "对数平均推动力",
            "萃取塔",
        ),
        inputs=(
            Param(
                "feed_concentration",
                "Solute in the feed, kg per kg of carrier or as a small mass fraction.",
                unit="1",
                symbol="x_F",
                hard_min=0.0,
            ),
            Param("raffinate_concentration", "Solute left in the raffinate.", unit="1", symbol="x_R", hard_min=0.0),
            Param(
                "solvent_concentration",
                "Solute in the entering solvent.",
                unit="1",
                symbol="y_S",
                required=False,
                default=0.0,
                default_reason="fresh solvent",
                hard_min=0.0,
            ),
            positive(
                "distribution_ratio", "Concentration in the solvent over that in the carrier at equilibrium.", "1", "m"
            ),
            positive("feed_to_solvent", "Flow of the carrier over that of the solvent, in the same basis.", "1", "R_F"),
            positive(
                "unit_height",
                "Height of an overall transfer unit, based on the raffinate, from a test. Give this or the height of the tested column.",
                "m",
                "H_u",
                required=False,
            ),
            positive(
                "column_height",
                "Active height of a column that reached these concentrations.",
                "m",
                "H_c",
                required=False,
            ),
        ),
        outputs=(
            Output("transfer_units", "Overall transfer units based on the raffinate.", "1", "N"),
            Output("height", "Active height.", "m", "H"),
            Output("height_of_unit", "Height of a transfer unit.", "m", "H_o"),
            Output("extract_concentration", "Solute in the extract.", "1", "y_E"),
            Output("mean_driving_force", "Logarithmic mean of the driving force.", "1", "Δx_m"),
            Output("extraction_factor", "Distribution ratio times solvent over feed.", "1", "E"),
            Output("extracted_share", "Share of the solute extracted.", "1", "y"),
        ),
        formulas=(
            "y_E = y_S + R_F·(x_F − x_R)",
            "Δ_1 = x_F − y_E/m, Δ_2 = x_R − y_S/m",
            "Δx_m = (Δ_1 − Δ_2)/ln(Δ_1/Δ_2)",
            "N = (x_F − x_R)/Δx_m",
            "H = N·H_u, or H_o = H_c/N",
            "E = m/R_F, y = (x_F − x_R)/x_F",
        ),
        assumptions=(
            ("Equilibrium and operating line are straight, and the two carrier liquids do not dissolve in each other."),
            ("The phases flow in countercurrent without mixing along the column."),
        ),
        limitations=(
            (
                "The height of a transfer unit depends on drop size, load and diameter. Real columns mix along "
                "their height, so a value from a small column is too low for a large one."
            ),
            ("The settling zones at both ends come on top."),
        ),
        sources=(TRANSFER_UNITS,),
        related=(
            "mechanical/D-5103",
            "mechanical/D-5001",
        ),
        formula=_formula,
    )
)

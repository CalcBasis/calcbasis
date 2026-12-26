"""mechanical/X-4208 — volume, pieces and weight of a packing."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import fraction, inner_fraction, own, positive, value_error

CALC_ID = "mechanical/X-4208"


WEIGHT = own(
    "Volume and weight of a packed bed",
    "Derived from the volume of a cylinder, the bulk density and the liquid in the voids.",
)
G = 9.80665


def _formula(v, ctx):
    if v["holdup"] >= v["void_fraction"]:
        raise value_error(
            CALC_ID, "the liquid held is more than the voids can take.", "Check holdup and void_fraction."
        )
    volume = math.pi / 4.0 * v["bed_diameter"] ** 2 * v["bed_height"]
    dry = v["bulk_density"]
    wet, full = dry + v["holdup"] * v["liquid_density"], dry + v["void_fraction"] * v["liquid_density"]
    load = G * v["bed_height"] * wet
    out = {
        "bed_volume": volume,
        "order_volume": volume * (1.0 + v["spare"]),
        "dry_mass": dry * volume,
        "operating_mass": wet * volume,
        "flooded_mass": full * volume,
        "operating_load": load / 1000.0,
        "flooded_load": G * v["bed_height"] * full / 1000.0,
    }
    if v["pieces_per_volume"] is not None:
        out["pieces"] = math.ceil(out["order_volume"] * v["pieces_per_volume"] - 1e-6)
    if v["pressure_drop"] is not None:
        out["lifting_share"] = v["pressure_drop"] / load
        if out["lifting_share"] > 1.0:
            ctx.warn("lifted", "The gas lifts the bed: it needs a hold-down grid.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Amount and weight of a packing: dry, in operation and flooded",
        version="1.0.0",
        summary=(
            "Volume and number of pieces of a packing to order, its mass when dry, in operation with the liquid "
            "it holds and when flooded, and the load that the support grid has to carry."
        ),
        keywords=(
            "packing volume to order",
            "weight of random packing",
            "load on packing support grid",
            "operating weight of a packed bed",
            "flooded packing weight",
            "number of rings per cubic metre",
            "填料装填量",
            "填料重量",
            "填料支承载荷",
            "湿填料重量",
            "填料个数",
            "持液重量",
        ),
        inputs=(
            positive("bed_diameter", "Diameter of the bed.", "m", "D"),
            positive("bed_height", "Height of the bed.", "m", "Z"),
            positive("bulk_density", "Mass of the packing per volume of bed.", "kg/m**3", "ρ_b"),
            inner_fraction("void_fraction", "Free volume of the bed.", "ε"),
            fraction("holdup", "Volume of liquid held in operation over the volume of the bed.", "h_L"),
            positive("liquid_density", "Density of the liquid.", "kg/m**3", "ρ_L"),
            Param(
                "spare",
                "Extra volume to order for settling and breakage, over the volume of the bed.",
                symbol="s",
                hard_min=0.0,
                hard_max=1.0,
                default=0.0,
                default_reason="none",
            ),
            positive(
                "pieces_per_volume", "Pieces per volume of bed, for random packing.", "1/m**3", "n_v", required=False
            ),
            positive(
                "pressure_drop",
                "Pressure drop of the gas over the bed; it carries part of the weight.",
                "Pa",
                "Δp",
                required=False,
            ),
        ),
        outputs=(
            Output("bed_volume", "Volume of the bed.", "m**3", "V_b"),
            Output("order_volume", "Volume to order.", "m**3", "V_o"),
            Output("pieces", "Pieces to order, rounded up.", "1", "n_p"),
            Output("dry_mass", "Mass of the dry packing.", "kg", "m_d"),
            Output("operating_mass", "Mass with the liquid held in operation.", "kg", "m_o"),
            Output("flooded_mass", "Mass with all voids full of liquid.", "kg", "m_f"),
            Output("operating_load", "Load on the support in operation, per area.", "kPa", "q_o"),
            Output("flooded_load", "Load on the support when flooded, per area.", "kPa", "q_f"),
            Output("lifting_share", "Pressure drop over the weight in operation.", "1", "x_l"),
        ),
        formulas=(
            "V_b = π·D²/4·Z, V_o = V_b·(1 + s), n_p = V_o·n_v",
            "m_d = ρ_b·V_b, m_o = m_d + h_L·ρ_L·V_b, m_f = m_d + ε·ρ_L·V_b",
            "q_o = g·Z·(ρ_b + h_L·ρ_L), q_f = g·Z·(ρ_b + ε·ρ_L)",
            "x_l = Δp/q_o, g = 9.80665 m/s²",
        ),
        assumptions=(
            "The walls carry nothing: the whole weight rests on the support, on the safe side.",
            "The bed has the same density all over.",
        ),
        limitations=(
            "Design the support for the flooded bed: it occurs when the column is upset or tested with water.",
            "Water for a test can be heavier than the product: take the larger density.",
            "Metal and plastic packing settles by some percent, ceramic breaks: ask the maker for the spare.",
            "The grid itself, bed limiter and distributor are not included.",
        ),
        sources=(WEIGHT,),
        related=(
            "mechanical/S-4104",
            "mechanical/S-4110",
            "mechanical/X-4202",
            "mechanical/S-4106",
        ),
        formula=_formula,
    )
)

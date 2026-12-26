"""mechanical/U-5112 — dilution of a catalyst bed with inert packing."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._common import own, positive

CALC_ID = "mechanical/U-5112"


def _formula(v, ctx):
    made = v["reaction_rate"] * v["bulk_density"] * v["heat_released"] / 3600.0
    taken = 4.0 * v["heat_transfer"] * v["temperature_difference"] / v["tube_diameter"]
    share = max(0.0, 1.0 - taken / made)
    out = {
        "inert_share": share,
        "inert_ratio": share / (1.0 - share),
        "length_factor": 1.0 / (1.0 - share),
        "heat_generation": made,
        "heat_removal": taken,
        "largest_diameter": 4.0 * v["heat_transfer"] * v["temperature_difference"] / made,
    }
    if v["catalyst_mass"] is not None:
        out["inert_volume"] = out["inert_ratio"] * v["catalyst_mass"] / v["bulk_density"]
    if share > 0.8:
        ctx.warn("very_dilute", "More than 80 % inert: a narrower tube or a cooler feed is the better answer.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Diluting a catalyst bed with inert packing against hot spots",
        version="1.0.0",
        summary=(
            "Share of inert packing in the hot part of a cooled reactor tube so that the wall can carry the heat "
            "of reaction away at a permitted temperature difference, and how much longer the zone becomes."
        ),
        keywords=(
            "catalyst dilution",
            "inert packing hot spot",
            "bed dilution ratio",
            "fixed bed tube hot spot control",
            "催化剂稀释",
            "惰性填料",
            "热点控制",
            "稀释比",
            "列管反应器",
            "飞温",
        ),
        inputs=(
            positive(
                "reaction_rate",
                "Rate per mass of catalyst at the hot spot, with the temperature permitted there.",
                "mol/(kg*h)",
                "r_w",
            ),
            positive("bulk_density", "Mass of catalyst per volume of undiluted bed.", "kg/m**3", "ρ_b"),
            positive("heat_released", "Heat released per mole.", "kJ/mol", "h_r"),
            positive("tube_diameter", "Inner diameter of the tube.", "mm", "d_t"),
            positive(
                "heat_transfer",
                "Overall heat transfer coefficient from the mean of the bed to the coolant, on the inner surface.",
                "W/(m**2*K)",
                "U",
            ),
            positive(
                "temperature_difference",
                "Permitted difference between the mean of the bed and the coolant.",
                "delta_degC",
                "Δ t_a",
            ),
            positive(
                "catalyst_mass",
                "Mass of catalyst in this zone of all tubes, for the volumes.",
                "kg",
                "W",
                required=False,
            ),
        ),
        outputs=(
            Output("inert_share", "Share of the volume of the bed to fill with inert packing.", "1", "x_i"),
            Output("inert_ratio", "Volume of inert packing per volume of catalyst.", "1", "f_i"),
            Output("length_factor", "Length of the diluted zone over that without dilution.", "1", "f_L"),
            Output("heat_generation", "Heat per volume of undiluted bed.", "kW/m**3", "q_g"),
            Output("heat_removal", "Heat per volume of bed that the wall can take.", "kW/m**3", "q_w"),
            Output("largest_diameter", "Largest tube that would need no dilution.", "mm", "d_m"),
            Output("inert_volume", "Volume of inert packing.", "m**3", "V_i"),
        ),
        formulas=(
            "q_g = r_w·ρ_b·h_r/3600, q_w = 4·U·Δt_a/d_t",
            "x_i = max(0, 1 − q_w/q_g), f_i = x_i/(1 − x_i), f_L = 1/(1 − x_i)",
            "d_m = 4·U·Δt_a/q_g, V_i = f_i·W/ρ_b",
        ),
        assumptions=(
            (
                "The wall takes up all the heat at the hot spot; what the gas carries on is neglected, which is on "
                "the safe side."
            ),
            "Inert and catalyst have the same size and shape, so that porosity and heat transfer stay the same.",
        ),
        limitations=(
            (
                "The balance says that the heat can leave, not that the spot is stable: check the temperature "
                "sensitivity too."
            ),
            "Mixtures separate while they are filled in. Use catalyst already diluted, or fill in layers.",
            "Heat transfer coefficients of packed tubes are uncertain by some 20 % and more.",
        ),
        sources=(
            own(
                "Heat balance at the hot spot",
                "Heat of reaction in a slice of the tube set equal to the heat through its wall; no empirical constant is used.",
            ),
        ),
        related=(
            "mechanical/U-5101",
            "mechanical/U-3204",
            "mechanical/U-8104",
        ),
        formula=_formula,
    )
)

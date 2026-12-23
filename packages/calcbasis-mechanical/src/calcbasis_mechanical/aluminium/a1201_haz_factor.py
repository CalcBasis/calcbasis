"""mechanical/A-1201 — strength factor of the heat-affected zone (GB 50429-2007)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._gb50429 import GB_NOTE, choice, gb50429, positive

CALC_ID = "mechanical/A-1201"
FACTOR = {
    "6061_6063_T4": 1.0,
    "6061_6063_T5_T6": 0.5,
    "5083_O_F": 1.0,
    "5083_H112": 0.8,
    "3003_H24": 0.2,
    "3004_H34_H36": 0.2,
}


def _formula(v, ctx):
    factor = FACTOR[v["alloy"]]
    out = {"haz_factor": factor, "strength_loss": 100.0 * (1.0 - factor)}
    for name in ("proof_strength", "tensile_strength"):
        if v[name] is not None:
            out[f"haz_{name}"] = factor * v[name]
    if (v["storage_temperature"] is not None and v["storage_temperature"] <= 10.0) or (
        v["storage_time"] is not None and v["storage_time"] <= 3.0
    ):
        ctx.warn(
            "ageing_too_short",
            "The factor needs more than 3 days above 10 °C after welding. Before that the zone is weaker.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Strength of the heat-affected zone in aluminium (GB 50429)",
        version="1.0.0",
        summary=(
            "Factor by which welding lowers the strength of an aluminium alloy next to the weld, by GB 50429-2007, "
            "with the proof and tensile strength left in the heat-affected zone."
        ),
        keywords=(
            "heat affected zone aluminium strength",
            "HAZ softening factor aluminum",
            "6061-T6 weld strength loss",
            "铝合金焊接热影响区 折减系数",
            "热影响区强度折减",
            "铝合金焊接后强度降低",
        ),
        inputs=(
            choice("alloy", "Alloy and temper. 6061_6063 also stands for 6063A.", *FACTOR),
            positive("proof_strength", "0.2 % proof strength of the base metal.", "MPa", "f_02", required=False),
            positive("tensile_strength", "Tensile strength of the base metal.", "MPa", "f_u", required=False),
            Param(
                "storage_temperature",
                "Air temperature after welding.",
                unit="degC",
                symbol="T_s",
                required=False,
            ),
            positive("storage_time", "Time between welding and loading.", "day", "t_s", required=False),
        ),
        outputs=(
            Output("haz_factor", "Strength factor of the heat-affected zone.", "1", "ρ_haz"),
            Output("strength_loss", "Part of the strength that is lost.", "percent", "Δ_f"),
            Output("haz_proof_strength", "Proof strength in the zone.", "MPa", "f_02haz"),
            Output("haz_tensile_strength", "Tensile strength in the zone.", "MPa", "f_uk"),
        ),
        formulas=(
            "ρ_haz = 1.0 for 6061, 6063, 6063A in T4 and 5083 in O or F",
            "ρ_haz = 0.5 for T5 and T6, 0.8 for 5083-H112, 0.2 for 3003-H24, 3004-H34 and 3004-H36",
            "f_02haz = ρ_haz·f_02, f_uk = ρ_haz·f_u",
            "Δ_f = 1 − ρ_haz",
        ),
        assumptions=("More than 3 days above 10 °C between welding and loading.",),
        limitations=(
            GB_NOTE,
            "One factor stands for the proof and the tensile strength. Tests on 6061-T6 gave about 0.43 and 0.62.",
            "Heat treatment after welding is not covered.",
        ),
        sources=(gb50429("3.3.1 and table 3.3.1, with commentary", "Strength factors and conditions of storage."),),
        related=("mechanical/A-1202", "mechanical/A-1604", "mechanical/A-6403"),
        formula=_formula,
    )
)

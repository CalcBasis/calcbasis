"""mechanical/M-6402 — least diameters of drum, sheaves and equalizer sheave by ISO 4308-1."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._drive import positive
from ._iso4308 import CLASSES, ISO_4308, MECHANISM
from ._strength import optional

CALC_ID = "mechanical/M-6402"
DRUM = dict(zip(CLASSES, (11.2, 12.5, 14.0, 16.0, 18.0, 20.0, 22.4, 25.0), strict=True))
SHEAVE = dict(zip(CLASSES, (12.5, 14.0, 16.0, 18.0, 20.0, 22.4, 25.0, 28.0), strict=True))
EQUALIZER = dict(zip(CLASSES, (11.2, 12.5, 12.5, 14.0, 14.0, 16.0, 16.0, 18.0), strict=True))
ROPES = {
    "strands_6_to_10": 1.0,
    "strands_3_to_5": 1.25,
    "strands_8_to_10_plastic": 0.95,
    "rotation_resistant": 1.0,
}


def _formula(v, ctx):
    group, least = v["mechanism_class"], v["least_rope_diameter"]
    factor = ROPES[v["rope_type"]]
    drum, sheave, equalizer = (table[group] * least * factor for table in (DRUM, SHEAVE, EQUALIZER))
    out = {
        "drum_diameter": drum,
        "sheave_diameter": sheave,
        "equalizer_diameter": equalizer,
        "rope_type_factor": factor,
    }
    rope = v["rope_diameter"]
    if rope is not None:
        if rope < least * (1.0 - 1e-9):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the rope of {rope:g} mm is thinner than its least diameter of {least:g} mm.",
                hint="Choose a rope_diameter of at least least_rope_diameter, or run M-6401 first.",
            )
        out |= {"drum_groove_diameter": drum - rope, "sheave_groove_diameter": sheave - rope}
    for name, need, what in (
        ("actual_drum", drum, "drum"),
        ("actual_sheave", sheave, "sheave"),
        ("actual_equalizer", equalizer, "equalizer"),
    ):
        if v[name] is not None:
            out[f"{what}_reserve"] = v[name] / need
            if v[name] < need * (1.0 - 1e-9):
                ctx.warn(f"{what}_too_small", f"The {what} is smaller than the least diameter of {need:.4g} mm.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Least drum and sheave diameters for a crane rope",
        version="1.0.0",
        summary="Least pitch diameters of the drum, the sheaves and the equalizer sheave for a crane rope by ISO 4308-1, and a check of given "
        "diameters.",
        keywords=(
            "drum diameter",
            "sheave diameter",
            "D/d ratio rope",
            "ISO 4308-1 sheave",
            "equalizer sheave",
            "minimum pulley diameter wire rope",
            "卷筒最小直径",
            "滑轮最小直径",
            "平衡滑轮直径",
            "钢丝绳滑轮直径比",
            "起重机滑轮",
        ),
        inputs=(
            positive("least_rope_diameter", "Least rope diameter from the rope selection (M-6401).", "mm", "d_min"),
            MECHANISM,
            Param(
                "rope_type",
                "Kind of rope by its outer strands.",
                kind="choice",
                choices=tuple(ROPES),
                default="strands_6_to_10",
                default_reason="usual crane rope",
            ),
            optional(
                "rope_diameter",
                "Nominal diameter of the chosen rope; it gives the diameters at the bottom of the groove.",
                "mm",
                "d",
            ),
            optional("actual_drum", "Pitch diameter of the drum to be checked.", "mm", "D_T"),
            optional("actual_sheave", "Pitch diameter of the sheave to be checked.", "mm", "D_R"),
            optional("actual_equalizer", "Pitch diameter of the equalizer sheave to be checked.", "mm", "D_A"),
        ),
        outputs=(
            Output("drum_diameter", "Least pitch diameter of the drum.", "mm", "D_1"),
            Output("sheave_diameter", "Least pitch diameter of the sheaves.", "mm", "D_2"),
            Output("equalizer_diameter", "Least pitch diameter of the equalizer sheave.", "mm", "D_3"),
            Output("drum_groove_diameter", "Least drum diameter at the bottom of the groove.", "mm", "D_1g"),
            Output("sheave_groove_diameter", "Least sheave diameter at the bottom of the groove.", "mm", "D_2g"),
            Output("drum_reserve", "Drum diameter over its least value.", "1", "D_T/D_1"),
            Output("sheave_reserve", "Sheave diameter over its least value.", "1", "D_R/D_2"),
            Output("equalizer_reserve", "Equalizer sheave diameter over its least value.", "1", "D_A/D_3"),
            Output("rope_type_factor", "Factor for the kind of rope.", "1", "t", intermediate=True),
        ),
        formulas=(
            "D_1 = h_1·t·d_min, D_2 = h_2·t·d_min, D_3 = h_3·t·d_min",
            "M1 to M8: h_1 = 11.2, 12.5, 14, 16, 18, 20, 22.4, 25",
            "M1 to M8: h_2 = 12.5, 14, 16, 18, 20, 22.4, 25, 28",
            "M1 to M8: h_3 = 11.2, 12.5, 12.5, 14, 14, 16, 16, 18",
            "t = 1.25 for 3 to 5 strands, 0.95 for 8 to 10 strands with plastic, else 1",
            "D_1g = D_1 − d, D_2g = D_2 − d",
        ),
        assumptions=("Pitch diameters are measured to the middle of the rope.",),
        limitations=(
            "Larger drums and sheaves make the rope last longer. These are least values.",
            "ISO 16625 deals with the same subject and was not read. Check which standard your crane must follow.",
        ),
        sources=(ISO_4308,),
        related=("mechanical/M-6401", "mechanical/M-6407", "mechanical/M-6405"),
        formula=_formula,
    )
)

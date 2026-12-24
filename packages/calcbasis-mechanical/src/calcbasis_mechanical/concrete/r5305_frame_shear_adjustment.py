"""mechanical/R-5305 — Least shear force of the frames in a building with walls (JGJ 3)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    jgj3,
)
from ._wall import (
    SCOPE_WALL,
)

CALC_ID = "mechanical/R-5305"


def _formula(v, ctx):
    base, frame, most = v["base_shear"], v["frame_shear"], v["largest_frame_shear"]
    if frame > most:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: frame_shear is above largest_frame_shear.",
            hint="largest_frame_shear is the largest value of all storeys.",
        )
    low, high = 0.2 * base, 1.5 * most
    target = frame if frame >= low else min(low, high)
    factor = max(target / frame, 1.0)
    result = {
        "adjusted_shear": factor * frame,
        "factor": factor,
        "base_share": low,
        "frame_limit": high,
        "frame_share": 100.0 * frame / base,
    }
    for name in ("column_shear", "column_moment", "beam_moment"):
        if v[name] is not None:
            result["adjusted_" + name] = factor * v[name]
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Least shear force of the frames in a building with walls (JGJ 3)",
        version="1.0.0",
        summary="Raises the seismic shear force that the frames of a frame and wall building take in a storey to 0.2 of the base shear or 1.5 times the largest frame shear, to JGJ 3, 8.1.4.",
        keywords=(
            "dual system",
            "frame shear adjustment",
            "0.2V0",
            "frame-shear wall structure",
            "second line of defence",
            "框架-剪力墙",
            "剪力调整",
            "0.2V0调整",
            "框架总剪力",
            "二道防线",
            "JGJ 3",
        ),
        inputs=(
            positive(
                "base_shear",
                "Characteristic seismic shear force at the foot of the building, or of this part of it if the number of columns changes with the height.",
                "kN",
                "V_0",
            ),
            positive(
                "frame_shear", "Part of it that all frame columns of this storey take in the analysis.", "kN", "V_f"
            ),
            positive(
                "largest_frame_shear",
                "Largest such value of all storeys, or of this part of the building.",
                "kN",
                "V_fmax",
            ),
            not_negative("column_shear", "Shear force of one column in this storey.", "kN", "V_c", False),
            not_negative("column_moment", "Moment at the end of this column.", "kN*m", "M_c", False),
            not_negative("beam_moment", "Moment at the end of a beam at this column.", "kN*m", "M_b", False),
        ),
        outputs=(
            Output("adjusted_shear", "Shear force that the frames of the storey must take.", "kN", "V_a"),
            Output("factor", "Factor on the shear forces and moments of columns and beams.", "1", "k_f"),
            Output("base_share", "0.2 times the shear force at the foot.", "kN", "V_1"),
            Output("frame_limit", "1.5 times the largest frame shear.", "kN", "V_2"),
            Output("frame_share", "Frame shear over the shear force at the foot, before the change.", "percent", "r_f"),
            Output("adjusted_column_shear", "Shear force of the column. Only if given.", "kN", "V_ca"),
            Output("adjusted_column_moment", "Moment of the column. Only if given.", "kN*m", "M_ca"),
            Output("adjusted_beam_moment", "Moment of the beam. Only if given.", "kN*m", "M_ba"),
        ),
        formulas=(
            "V_f ≥ 0.2·V_0: V_a = V_f, else V_a = min(V_1, V_2), but not below V_f",
            "V_1 = 0.2·V_0, V_2 = 1.5·V_fmax",
            "k_f = V_a/V_f, r_f = V_f/V_0",
            "V_ca = k_f·V_c, M_ca = k_f·M_c, M_ba = k_f·M_b",
        ),
        assumptions=("The walls crack first in a strong earthquake, and the frames must then take more.",),
        limitations=(
            SCOPE_WALL,
            "The axial force of the columns stays as it is.",
            "The shear forces must first meet the least storey shear of the code.",
            "Tubes with outer frames have their own rule (JGJ 3, 9.1.11).",
        ),
        sources=(jgj3("8.1.4", "Least shear force of the frames."),),
        related=(
            "mechanical/R-5306",
            "mechanical/R-4302",
            "mechanical/R-5308",
        ),
        formula=_formula,
    )
)

"""mechanical/R-5401 — Least shear force of the outer frame around a core (JGJ 3)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ..foundations._gb import not_negative, positive
from ..loads._gb_seismic_sources import gb50011
from ._beam import (
    jgj3,
)
from ._wall import SCOPE_WALL

CALC_ID = "mechanical/R-5401"


def _formula(v, ctx):
    base, frame, most = v["base_shear"], v["frame_shear"], v["largest_frame_shear"]
    if frame > most * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: frame_shear is above largest_frame_shear.",
            hint="largest_frame_shear is the largest value of all storeys.",
        )
    if most > base * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: largest_frame_shear is above base_shear.",
            hint="base_shear is the shear force of the whole building at its base.",
        )
    weak = most < 0.1 * base * (1.0 - 1e-12)
    if weak:
        target, case = max(0.15 * base, frame), 2.0
    elif frame < 0.2 * base * (1.0 - 1e-12):
        target, case = max(min(0.2 * base, 1.5 * most), frame), 3.0
    else:
        target, case = frame, 1.0
    factor = target / frame
    result = {
        "adjusted_shear": target,
        "factor": factor,
        "case": case,
        "frame_share": 100.0 * frame / base,
        "largest_share": 100.0 * most / base,
        "core_factor": 1.1 if weak else 1.0,
    }
    if v["core_shear"] is not None:
        core_shear = v["core_shear"]
        result["adjusted_core_shear"] = max(min(1.1 * core_shear, base), core_shear) if weak else core_shear
        result["core_factor"] = result["adjusted_core_shear"] / core_shear
    if weak:
        ctx.warn(
            "weak_frame",
            "The frame takes less than 10 % of the base shear. The detailing of the core moves up by one seismic grade.",
        )
    for name in ("column_moment", "beam_moment"):
        if v[name] is not None:
            result["adjusted_" + name] = factor * v[name]
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Least shear force of the outer frame around a core (JGJ 3)",
        version="1.0.0",
        summary="Raises the seismic shear force of the outer frame in a building with a concrete core, and that of the core if the frame is weak, to JGJ 3, 9.1.11.",
        keywords=(
            "frame core tube",
            "outer frame",
            "dual system",
            "storey shear adjustment",
            "tall building",
            "JGJ 3",
            "框架核心筒",
            "外框架",
            "剪力调整",
            "二道防线",
            "核心筒",
        ),
        inputs=(
            positive("base_shear", "Characteristic seismic shear force at the base of the building.", "kN", "V_0"),
            positive(
                "frame_shear", "Characteristic shear force of the frame in this storey, by stiffness.", "kN", "V_f"
            ),
            positive(
                "largest_frame_shear",
                "Largest such value of all storeys, without the storeys at and beside outriggers.",
                "kN",
                "V_fmax",
            ),
            positive("core_shear", "Characteristic shear force of the core in this storey.", "kN", "V_c", False),
            not_negative("column_moment", "Moment at the end of a column from the earthquake.", "kN*m", "M_c", False),
            not_negative("beam_moment", "Moment at the end of a beam from the earthquake.", "kN*m", "M_b", False),
        ),
        outputs=(
            Output("adjusted_shear", "Shear force for the frame in this storey.", "kN", "V_f1"),
            Output("factor", "Factor on the forces of the frame.", "1", "k_f"),
            Output("case", "Rule that counts: 1 no change, 2 weak frame, 3 frame below 20 %.", "1", "k"),
            Output("core_factor", "Factor on the shear force of the core.", "1", "k_c"),
            Output("adjusted_core_shear", "Shear force for the core in this storey.", "kN", "V_c1"),
            Output("adjusted_column_moment", "Moment of the column with the factor.", "kN*m", "M_c1"),
            Output("adjusted_beam_moment", "Moment of the beam with the factor.", "kN*m", "M_b1"),
            Output("frame_share", "Shear force of the frame over the base shear.", "percent", "p_f"),
            Output("largest_share", "Largest shear force of the frame over the base shear.", "percent", "p_max"),
        ),
        formulas=(
            "k = 2 for V_fmax < 0.1·V_0: V_f1 = 0.15·V_0",
            "k = 3 for V_f < 0.2·V_0, V_fmax ≥ 0.1·V_0: V_f1 = min(0.2·V_0, 1.5·V_fmax)",
            "k = 1 for all others: V_f1 = V_f",
            "k_f = V_f1/V_f, V_f1 ≥ V_f",
            "k = 2: V_c1 = min(1.1·V_c, V_0), k_c = V_c1/V_c",
            "M_c1 = k_f·M_c, M_b1 = k_f·M_b",
            "p_f = V_f/V_0, p_max = V_fmax/V_0",
        ),
        assumptions=(
            "The shear forces come from an elastic analysis and already meet the least seismic shear force of the code.",
        ),
        limitations=(
            SCOPE_WALL,
            "For buildings with a core and an outer frame, and for tubes in tubes.",
            "The axial forces of the columns stay as they are.",
            "For frames beside single walls use R-5305.",
        ),
        sources=(
            jgj3("9.1.11", "Shear force of the frame part of tube structures."),
            gb50011("6.7.1", "The same idea with a least share of 15 % for weak frames."),
        ),
        related=(
            "mechanical/R-5305",
            "mechanical/R-5306",
            "mechanical/R-5402",
        ),
        formula=_formula,
    )
)

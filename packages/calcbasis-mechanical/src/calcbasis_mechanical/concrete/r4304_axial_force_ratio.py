"""mechanical/R-4304 — Axial force ratio of a frame column in an earthquake (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    CONCRETE,
    CONCRETE_GRADE,
    GRADES,
    SCOPE,
    gb50010,
    gb50011,
)
from ._column import (
    axial_limit,
)

CALC_ID = "mechanical/R-4304"


def _formula(v, ctx):
    fc = CONCRETE[v["concrete"]][0]
    if v["shape"] == "circle":
        if v["height"] is not None:
            raise CalcError(
                "invalid_value", f"{CALC_ID}: a round column has no height.", hint="Give its diameter as width."
            )
        area = math.pi * v["width"] ** 2 / 4.0
    else:
        area = v["width"] * (v["height"] if v["height"] is not None else v["width"])
    slope = v["shear_span_ratio"]
    limit = axial_limit(
        v["system"], v["seismic_grade"], v["concrete"], slope, v["dense_ties"] == "yes", v["core_bars"] == "yes"
    )
    if limit is None:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the code has no limit for transfer columns below grade two.",
            hint="Such structures are not built with grade three or four at these columns.",
        )
    if slope is not None and slope < 1.5:
        ctx.warn(
            "very_short",
            "Below a shear span ratio of 1.5 the limit needs a special study. The value for up to 2 is shown.",
        )
    ratio = v["force"] * 1000.0 / (fc * area)
    if ratio > limit * (1.0 + 1e-9):
        ctx.warn(
            "above_limit",
            "The axial force ratio is above its limit. Use a larger section, stronger concrete or denser ties.",
        )
    return {
        "axial_ratio": ratio,
        "limit": limit,
        "utilization": 100.0 * ratio / limit,
        "largest_force": limit * fc * area / 1000.0,
        "area_needed": v["force"] * 1000.0 / (limit * fc),
        "table_limit": axial_limit(v["system"], v["seismic_grade"], "C30", None, False, False),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Axial force ratio of a frame column in an earthquake (GB/T 50010)",
        version="1.0.0",
        summary="Axial force ratio of a concrete column and its limit by seismic grade, structure, concrete, shear span ratio, ties and core bars, to GB/T 50010, 11.4.16.",
        keywords=(
            "axial force ratio",
            "axial load ratio",
            "ductility",
            "core bars",
            "轴压比",
            "轴压比限值",
            "芯柱",
            "井字复合箍",
            "延性",
            "框架柱",
            "GB 50010",
            "GB 50011",
        ),
        inputs=(
            positive("force", "Design axial force of the load combination with the earthquake.", "kN", "N"),
            Param(
                "shape",
                "Shape of the section. For circle, width is the diameter.",
                kind="choice",
                choices=("rectangle", "circle"),
                default="rectangle",
                default_reason="the usual column",
            ),
            positive("width", "Side of the section, or the diameter.", "mm", "b"),
            positive("height", "Other side. Left out: a square.", "mm", "h", False),
            CONCRETE_GRADE,
            GRADES,
            Param(
                "system",
                "frame: frames alone. wall: frames together with walls or a tube. transfer: columns that carry walls above.",
                kind="choice",
                choices=("frame", "wall", "transfer"),
            ),
            positive("shear_span_ratio", "Shear span ratio of the column. Left out: above 2.", "1", "λ", False),
            Param(
                "dense_ties",
                "yes: over the whole height crossed ties of at least 12 mm at most 100 mm apart with legs at most 200 mm apart, or spirals as in note 4 of the table.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="ordinary ties",
            ),
            Param(
                "core_bars",
                "yes: extra bars in the middle of the section of at least 0.8 % of its area.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="ordinary bars",
            ),
        ),
        outputs=(
            Output("axial_ratio", "Axial force ratio.", "1", "μ_N"),
            Output("limit", "Largest ratio with all notes.", "1", "μ_l"),
            Output("utilization", "Ratio over limit.", "percent", "η"),
            Output("largest_force", "Largest axial force for this section.", "kN", "N_l"),
            Output("area_needed", "Section that this force needs.", "mm**2", "A_n"),
            Output("table_limit", "Value of the table without the notes.", "1", "μ_t"),
        ),
        formulas=(
            "μ_N = N/(f_c·A), η = μ_N/μ_l, N_l = μ_l·f_c·A, A_n = N/(μ_l·f_c)",
            "frames alone: μ_t = 0.65, 0.75, 0.85, 0.90 for grades one to four",
            "with walls or a tube: μ_t = 0.75, 0.85, 0.90, 0.95",
            "columns that carry walls: μ_t = 0.60, 0.70 for grades one and two",
            "C65, C70: 0.05 less; C75, C80: 0.10 less; λ ≤ 2: 0.05 less",
            "dense ties: 0.10 more; core bars: 0.05 more; both: 0.15 more; μ_l ≤ 1.05",
        ),
        assumptions=("A column with less axial force can bend further before its concrete crushes.",),
        limitations=(
            SCOPE,
            "With dense ties or core bars the amount of ties follows the raised ratio (R-4306).",
            "Tall buildings on soft soil (site class IV) need a lower limit.",
            "Columns beside a stiffening storey or a sky bridge have a limit 0.05 lower (GB 55008, 4.4.12 and 4.4.14).",
        ),
        sources=(
            gb50010("11.4.16, Table 11.4.16", "Limits of the axial force ratio and their notes."),
            gb50011("6.3.6", "The same limits in the seismic code."),
        ),
        related=(
            "mechanical/R-4004",
            "mechanical/R-4306",
            "mechanical/L-8116",
        ),
        formula=_formula,
    )
)

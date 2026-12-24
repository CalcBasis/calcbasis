"""mechanical/R-4004 — First size of a concrete column from its axial force ratio (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    CONCRETE,
    CONCRETE_GRADE,
    SCOPE,
    gb50010,
)
from ._column import (
    axial_limit,
)

CALC_ID = "mechanical/R-4004"


def _formula(v, ctx):
    if v["ratio_limit"] is not None:
        limit = v["ratio_limit"]
    elif v["seismic_grade"] is not None:
        limit = axial_limit(v["system"], v["seismic_grade"], v["concrete"], None, False, False)
        if limit is None:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the code has no limit for transfer columns below grade two.",
                hint="Give ratio_limit.",
            )
    else:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give seismic_grade or ratio_limit.",
            hint="Without an earthquake 0.9 to 1.0 is a common choice for the first size.",
        )
    floors = {name: v[name] for name in ("floors", "floor_area", "floor_load")}
    if v["force"] is not None:
        if any(value is not None for value in floors.values()):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: give the force or the floors, not both.",
                hint="Leave out floors, floor_area and floor_load.",
            )
        force = v["force"]
    elif all(value is not None for value in floors.values()):
        force = v["floors"] * v["floor_area"] * v["floor_load"]
    else:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give force, or floors with floor_area and floor_load.",
            hint="floor_load is the design load per area with the weight of the structure.",
        )
    area = force * 1000.0 / (limit * CONCRETE[v["concrete"]][0])
    least = 300.0 if v["seismic_grade"] in (None, "four") or v["low_building"] == "yes" else 400.0
    step = v["step"]
    round_up = lambda size: step * math.ceil(size / step * (1.0 - 1e-9))  # noqa: E731
    result = {
        "force_used": force,
        "area_needed": area,
        "ratio_used": limit,
        "least_side": least,
        "square_side": round_up(max(math.sqrt(area), least)),
        "round_diameter": round_up(max(math.sqrt(4.0 * area / math.pi), least + 50.0)),
    }
    if v["width"] is not None:
        other = round_up(max(area / v["width"], least))
        result["other_side"] = other
        if max(other / v["width"], v["width"] / other) > 3.0 * (1.0 + 1e-9):
            ctx.warn("too_flat", "The longer side should be at most three times the shorter one (11.4.11).")
        if v["width"] < least:
            ctx.warn("too_thin", f"The side should be at least {least:.0f} mm (11.4.11).")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="First size of a concrete column from its axial force ratio (GB/T 50010)",
        version="1.0.0",
        summary="Section that a concrete column needs so that its axial force ratio stays below the limit of GB/T 50010, Table 11.4.16, from the force or from the floors that it carries.",
        keywords=(
            "column size",
            "preliminary design",
            "axial force ratio",
            "tributary area",
            "column section estimate",
            "柱截面估算",
            "轴压比",
            "从属面积",
            "初选截面",
            "框架柱截面",
            "GB 50010",
        ),
        inputs=(
            positive(
                "force",
                "Design axial force at the foot of the column, with the earthquake where one counts.",
                "kN",
                "N",
                False,
            ),
            positive("floors", "Number of floors that the column carries, with the roof.", "1", "n_f", False),
            positive("floor_area", "Floor area that one column carries on each floor.", "m**2", "A_f", False),
            positive(
                "floor_load",
                "Mean design load per floor area with the weight of floors, beams and walls.",
                "kPa",
                "q",
                False,
            ),
            CONCRETE_GRADE,
            Param(
                "seismic_grade",
                "Seismic grade of the frame, one is the strictest (mechanical/L-8116).",
                kind="choice",
                choices=("one", "two", "three", "four"),
                required=False,
            ),
            Param(
                "system",
                "frame: frames alone. wall: frames together with walls or a tube. transfer: columns that carry walls above.",
                kind="choice",
                choices=("frame", "wall", "transfer"),
                default="frame",
                default_reason="the strictest usual case",
            ),
            positive("ratio_limit", "Own limit of the axial force ratio in place of the table.", "1", "μ", False),
            Param(
                "low_building",
                "yes: at most two storeys.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="most frames are higher",
            ),
            positive("width", "One side of the column, if it is fixed.", "mm", "b", False),
            Param(
                "step",
                "Step to which sizes are rounded up.",
                unit="mm",
                symbol="s_r",
                default=50.0,
                default_reason="the usual step of formwork",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("square_side", "Side of a square column, rounded up.", "mm", "a_c"),
            Output("round_diameter", "Diameter of a round column, rounded up.", "mm", "d_c"),
            Output("other_side", "Other side for the given width, rounded up.", "mm", "h"),
            Output("area_needed", "Area that is needed.", "mm**2", "A_n"),
            Output("force_used", "Force that is used.", "kN", "N_d"),
            Output("ratio_used", "Limit of the axial force ratio that is used.", "1", "μ_l"),
            Output("least_side", "Least side of a rectangular column.", "mm", "b_min"),
        ),
        formulas=(
            "A_n = N_d/(μ_l·f_c), N_d = N or n_f·A_f·q",
            "μ_l from Table 11.4.16 (R-4304), or μ",
            "a_c = √A_n, d_c = √(4·A_n/π), h = A_n/b, rounded up to steps s_r",
            "b_min = 400 mm, for grade four, low buildings or no earthquake 300 mm; round columns 50 mm more",
        ),
        assumptions=("The force is spread evenly over the gross section.",),
        limitations=(
            SCOPE,
            "This is only a first size. Moments, bars and shear need their own checks.",
            "The limits hold for a shear span ratio above 2. A shorter column has a lower limit (R-4304).",
        ),
        sources=(gb50010("11.4.11, 11.4.16", "Least sizes and limits of the axial force ratio."),),
        related=(
            "mechanical/R-4304",
            "mechanical/R-4001",
            "mechanical/R-4104",
        ),
        formula=_formula,
    )
)

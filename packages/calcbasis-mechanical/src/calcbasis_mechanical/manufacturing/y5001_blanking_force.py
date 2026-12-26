"""mechanical/Y-5001 — blanking and punching force."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import MIT_SHEET, SJTU, one_of

CALC_ID = "mechanical/Y-5001"


def _formula(v, ctx):
    one_of(CALC_ID, v, ("shear_strength", "tensile_strength"))
    strength = v["shear_strength"]
    if strength is None:
        strength = v["strength_ratio"] * v["tensile_strength"]
    length = sum(row["cut_length"] * row["count"] for row in v["contours"])
    ideal = length * v["thickness"] * strength / 1000.0
    out = {
        "total_length": length,
        "used_strength": strength,
        "ideal_force": ideal,
        "blanking_force": v["force_factor"] * ideal,
    }
    if v["press_capacity"] is not None:
        out["capacity_use"] = out["blanking_force"] / v["press_capacity"]
        if out["capacity_use"] > 1.0:
            ctx.warn(
                "press_too_small", "The force is above the capacity: stagger the punches or give them a shear angle."
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Blanking and punching force",
        version="1.0.0",
        summary="Force to cut out blanks or holes from the length of the cut, the thickness and the shear or tensile strength, with the allowance that press makers use.",
        keywords=(
            "blanking force",
            "punching force",
            "press tonnage",
            "shear",
            "冲裁力",
            "冲孔力",
            "落料力",
            "冲床吨位",
        ),
        inputs=(
            Param("thickness", "Thickness of the sheet.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "contours",
                "Shapes that are cut in the same stroke.",
                kind="table",
                fields=(
                    Param(
                        "cut_length",
                        "Length of the cutting line of one shape.",
                        unit="mm",
                        symbol="L_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "count", "Number of these shapes.", symbol="n_i", hard_min=1.0, whole=True, hard_max=1000000.0
                    ),
                ),
                min_rows=1,
                max_rows=50,
            ),
            Param(
                "shear_strength",
                "Shear strength of the sheet.",
                unit="MPa",
                symbol="τ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tensile_strength",
                "Tensile strength, used if the shear strength is not known.",
                unit="MPa",
                symbol="σ_b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "strength_ratio",
                "Shear strength over tensile strength.",
                symbol="r",
                required=False,
                default=0.8,
                default_reason="value of the lecture notes; other sources take 0.7",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "force_factor",
                "Factor for worn edges, uneven clearance and scatter of the thickness.",
                symbol="K",
                required=False,
                default=1.3,
                default_reason="usual value of the lecture notes",
                hard_max=3.0,
                hard_min=1.0,
            ),
            Param(
                "press_capacity",
                "Nominal force of the press.",
                unit="kN",
                symbol="F_p",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("total_length", "Length of all cutting lines.", "mm", "L"),
            Output("used_strength", "Shear strength used.", "MPa", "τ"),
            Output("ideal_force", "Force without the allowance.", "kN", "F_0"),
            Output("blanking_force", "Force to plan with.", "kN", "F"),
            Output("capacity_use", "Force over the capacity of the press.", "1", "u_F"),
        ),
        formulas=(
            "L = Σ n_i·L_i",
            "τ = r·σ_b",
            "F_0 = L·t·τ, F = K·F_0",
        ),
        assumptions=("All edges are flat and cut at the same moment.",),
        limitations=(
            "Stripping, pushing and ejecting forces come on top: see mechanical/Y-5002.",
            "A press gives its nominal force only near the bottom of the stroke.",
        ),
        sources=(
            SJTU,
            MIT_SHEET,
        ),
        related=(
            "mechanical/Y-5002",
            "mechanical/Y-5005",
            "mechanical/Y-5006",
            "mechanical/Y-5012",
        ),
        formula=_formula,
    )
)

"""mechanical/L-7103 — approximate fundamental period of buildings, EN 1998-1 4.3.3.2.2."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._en_seismic import en1998_1

CALC_ID = "mechanical/L-7103"
FRAME = {"steel_moment_frame": 0.085, "concrete_moment_frame": 0.075, "eccentric_braced_steel": 0.075, "other": 0.050}


def _formula(v, ctx):
    method = v["method"]
    if method == "top_displacement":
        if v["top_displacement"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: method top_displacement needs top_displacement.",
                hint="Apply the gravity loads horizontally and read the displacement of the top.",
            )
        return {"period": 2.0 * math.sqrt(v["top_displacement"] / 1000.0)}
    height = v["height"]
    if height is None:
        raise CalcError(
            "missing_input", f"{CALC_ID}: method {method} needs height.", hint="H from the foundation to the top."
        )
    if height > 40.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: T_1 = C_t H^(3/4) is for buildings up to 40 m, not {height:g} m.",
            hint="Use method top_displacement or a dynamic analysis.",
        )
    out = {}
    if method == "shear_walls":
        if not v["walls"]:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: method shear_walls needs the table walls.",
                hint="Give area and length of each first-storey wall in the direction considered.",
            )
        area = sum(w["area"] * (0.2 + min(w["length"] / height, 0.9) ** 2) for w in v["walls"])
        out["effective_wall_area"] = area
        coefficient = 0.075 / math.sqrt(area)
    else:
        coefficient = FRAME[method]
    return {"period": coefficient * height**0.75, "period_coefficient": coefficient, **out}


register(
    Calculation(
        id=CALC_ID,
        name="Approximate fundamental period of a building (EN 1998-1)",
        version="1.0.0",
        summary=(
            "Fundamental period T_1 by EN 1998-1 4.3.3.2.2: C_t H^(3/4) for frames and other buildings up to 40 m, "
            "C_t from the effective area of shear walls, or 2√d from the top displacement under horizontal gravity "
            "loads."
        ),
        keywords=(
            "EN 1998-1",
            "Eurocode 8",
            "fundamental period",
            "approximate period",
            "Ct H^0.75",
            "shear wall period",
            "欧标基本周期",
            "建筑自振周期 欧标",
            "近似周期公式",
        ),  # fmt: skip
        inputs=(
            Param(
                "method",
                "Moment frames of steel or concrete, eccentrically braced steel frames, other: C_t H^(3/4); shear_walls: "
                "C_t from the walls; top_displacement: 2√d.",
                kind="choice",
                choices=(*FRAME, "shear_walls", "top_displacement"),
            ),
            Param(
                "height",
                "Height of the building above the foundation or a rigid basement.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "top_displacement",
                "Elastic displacement of the top under the gravity loads applied horizontally.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "walls",
                "Shear walls of the first storey in the direction considered.",
                kind="table",
                fields=(
                    Param(
                        "area", "Effective cross-section area A_i.", unit="m^2", hard_min=0.0, hard_min_exclusive=True
                    ),
                    Param(
                        "length",
                        "Length l_wi along the forces.",
                        unit="m",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
                min_rows=1,
                max_rows=100,
                required=False,
            ),
        ),
        outputs=(
            Output("period", "Fundamental period.", "s", "T_1"),
            Output("period_coefficient", "Coefficient of the period formula.", "1", "C_t"),
            Output("effective_wall_area", "Total effective area of the shear walls.", "m^2", "A_c"),
        ),
        formulas=(
            "T_1 = C_t H^(3/4), C_t = 0.085, 0.075, 0.050, H ≤ 40 m",
            "C_t = 0.075/√A_c",
            "A_c = Σ[A_i (0.2 + (l_wi/H)²)], l_wi/H ≤ 0.9",
            "T_1 = 2√d, d in m",
        ),
        assumptions=("H in metres, T_1 in seconds.",),
        limitations=("An estimate for the lateral force method; a dynamic analysis is more exact.",),
        sources=(
            en1998_1(
                "4.3.3.2.2(3) to (5), expressions (4.6) to (4.9)",
                "C_t = 0.085 steel moment frames, 0.075 concrete moment frames and eccentrically braced steel frames, "
                "0.050 others; expression (4.8) as corrected by AC1.",
            ),
        ),
        related=("mechanical/L-7104", "mechanical/L-7006", "mechanical/L-4204"),
        formula=_formula,
    )
)

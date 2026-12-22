"""mechanical/L-6103 — approximate period and its upper limit, ASCE 7-02 9.5.5.3."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._asce7_02 import FT, asce7_02, warn_edition

CALC_ID = "mechanical/L-6103"

SYSTEMS = {  # Table 9.5.5.3.2, C_t for ft, and x
    "steel_moment_frame": (0.028, 0.8),
    "concrete_moment_frame": (0.016, 0.9),
    "eccentrically_braced_steel_frame": (0.03, 0.75),
    "other": (0.02, 0.75),
}
UPPER = ((0.05, 1.7), (0.1, 1.7), (0.15, 1.6), (0.2, 1.5), (0.3, 1.4), (0.4, 1.4))  # Table 9.5.5.3.1


def upper_factor(sd1):
    if sd1 <= UPPER[0][0]:
        return UPPER[0][1]
    for (x1, y1), (x2, y2) in zip(UPPER, UPPER[1:], strict=False):
        if sd1 <= x2:
            return y1 + (y2 - y1) * (sd1 - x1) / (x2 - x1)
    return UPPER[-1][1]


def wall_ratio(walls, height, base_area):
    """C_w of Eq. 9.5.5.3.2-3, in percent; any length unit."""
    return (
        100.0
        / base_area
        * sum((height / w["height"]) ** 2 * w["area"] / (1.0 + 0.83 * (w["height"] / w["length"]) ** 2) for w in walls)
    )


def _formula(v, ctx):
    warn_edition(ctx)
    h = v["height"] / FT
    out = {}
    if v["method"] == "height":
        ct, x = SYSTEMS[v["system"]]
        ta = ct * h**x
    elif v["method"] == "storeys":
        if v["storeys"] is None:
            raise CalcError(
                "missing_input", f"{CALC_ID}: the method storeys needs the number of storeys.", hint="Give storeys."
            )
        if v["system"] not in ("steel_moment_frame", "concrete_moment_frame"):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: 0.1 N holds only for steel or concrete moment frames.",
                hint="Use the method height for other systems.",
            )
        if v["height"] / v["storeys"] < 3.0:
            ctx.warn("low_storeys", "0.1 N needs storeys of at least 10 ft (3 m); the mean storey height is smaller.")
        ta = 0.1 * v["storeys"]
    else:
        if not v["walls"] or v["base_area"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the method shear_walls needs the walls and the base area.",
                hint="Give walls with area, length and height, and base_area.",
            )
        cw = wall_ratio(v["walls"], v["height"], v["base_area"])
        ta = 0.0019 / cw**0.5 * h
        out["wall_coefficient"] = cw
    cu = upper_factor(v["s_d1"])
    limit = cu * ta
    period = ta
    if v["calculated_period"] is not None:
        period = min(v["calculated_period"], limit)
        if v["calculated_period"] > limit:
            ctx.warn(
                "period_limited",
                "The calculated period exceeds C_u T_a; the limit is used for strength. The limit does not apply to drift.",
            )
    return {"approximate_period": ta, "design_period": period, "upper_limit": limit, "upper_coefficient": cu, **out}


register(
    Calculation(
        id=CALC_ID,
        name="Approximate fundamental period and upper limit (ASCE 7-02)",
        version="1.0.0",
        summary="Approximate fundamental period of a building to ASCE 7-02 from its height, storeys or shear walls, the coefficient for the upper limit, and the period to use with a calculated value.",
        keywords=(
            "ASCE 7-02",
            "approximate fundamental period",
            "Ta",
            "Ct hn^x",
            "Cu",
            "upper limit on period",
            "shear wall period",
            "美标地震",
            "近似基本周期",
            "周期上限",
        ),
        inputs=(
            Param(
                "method",
                "Formula: height (C_t h^x), storeys (0.1 N) or shear_walls (concrete or masonry walls).",
                kind="choice",
                choices=("height", "storeys", "shear_walls"),
                default="height",
                default_reason="Holds for every system.",
            ),
            Param(
                "system",
                "Lateral force resisting system; moment frames must carry all of the force and not be stiffened by other parts.",
                kind="choice",
                choices=tuple(SYSTEMS),
            ),
            Param(
                "height",
                "Height from the base to the highest level.",
                unit="m",
                symbol="h_n",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "s_d1",
                "Design spectral acceleration at 1 s, in g (mechanical/L-6004).",
                symbol="S_D1",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
            Param(
                "storeys",
                "Number of storeys, up to 12.",
                symbol="N",
                required=False,
                whole=True,
                hard_min=1.0,
                hard_max=12.0,
            ),
            Param(
                "base_area",
                "Shear walls: area of the base of the structure.",
                unit="m^2",
                symbol="A_B",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "walls",
                "Shear walls in the direction considered.",
                kind="table",
                required=False,
                min_rows=1,
                max_rows=50,
                fields=(
                    Param(
                        "area",
                        "Area of the wall in plan.",
                        unit="m^2",
                        symbol="A_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "length", "Length of the wall.", unit="m", symbol="D_i", hard_min=0.0, hard_min_exclusive=True
                    ),
                    Param(
                        "height", "Height of the wall.", unit="m", symbol="h_i", hard_min=0.0, hard_min_exclusive=True
                    ),
                ),
            ),
            Param(
                "calculated_period",
                "Period from a structural analysis.",
                unit="s",
                symbol="T_calc",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("approximate_period", "Approximate fundamental period.", "s", "T_a"),
            Output("design_period", "Period for the base shear.", "s", "T"),
            Output("upper_limit", "Upper limit of a calculated period.", "s", "C_u T_a"),
            Output("upper_coefficient", "Coefficient for the upper limit.", "1", "C_u"),
            Output("wall_coefficient", "Shear walls: coefficient of the wall area.", "1", "C_w"),
        ),
        formulas=(
            "T_a = C_t h_n^x (h_n in ft): steel frame 0.028 and 0.8, concrete frame 0.016 and 0.9, eccentric bracing 0.03 and 0.75, other 0.02 and 0.75",
            "T_a = 0.1 N (moment frames up to 12 storeys)",
            "T_a = 0.0019 h_n/√C_w, C_w = (100/A_B) Σ (h_n/h_i)² A_i/(1 + 0.83 (h_i/D_i)²)",
            "T = min(T_calc, C_u T_a), C_u = 1.7 (S_D1 ≤ 0.1), 1.6 (0.15), 1.5 (0.2), 1.4 (≥ 0.3)",
        ),
        assumptions=("C_u is interpolated between the values of the table.",),
        limitations=(
            "The metric coefficients that the standard prints are rounded and differ by up to 13 % from the values in ft; the values in ft are used.",
            "This follows the 2002 edition; compare the rules of the edition your building code adopts.",
        ),
        sources=(
            asce7_02(
                "9.5.5.3, Tables 9.5.5.3.1 and 9.5.5.3.2, Eq. 9.5.5.3.2-1 to -3",
                "Approximate period, period parameters and upper limit.",
            ),
        ),
        related=(
            "mechanical/L-6004",
            "mechanical/L-6104",
        ),
        formula=_formula,
    )
)

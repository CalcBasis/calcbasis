"""mechanical/R-5405 — Stiffness below and above a transfer storey (JGJ 3)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive, zero
from ._beam import (
    jgj3,
    modulus_of_concrete,
)
from ._wall import SCOPE_WALL

CALC_ID = "mechanical/R-5405"


def _formula(v, ctx):
    quake = v["earthquake"] == "yes"
    if v["method"] == "displacement":
        need = ("lower_height", "lower_sway", "upper_height", "upper_sway")
        if any(v[name] is None for name in need):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: method displacement needs {', '.join(need)}.",
                hint="Sway of each of the two models at its top under the same force.",
            )
        if v["upper_height"] > v["lower_height"] * (1.0 + 1e-9):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: upper_height must not be above lower_height.",
                hint="Take as many storeys above as come close to the height below.",
            )
        ratio = v["upper_sway"] * v["lower_height"] / (v["lower_sway"] * v["upper_height"])
        least = 0.8 if quake else 0.5
        result = {"stiffness_ratio": ratio, "least_ratio": least, "utilization": 100.0 * least / ratio}
    else:
        need = ("lower_concrete", "upper_concrete", "lower_storey", "upper_storey")
        if any(v[name] is None for name in need):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: method shear needs {', '.join(need)}.",
                hint="Height and concrete of the transfer storey and of the storey above.",
            )
        areas, factors = [], []
        for name in ("lower", "upper"):
            columns, factor = v[f"{name}_columns"], 0.0
            if columns > 0.0:
                if v[f"{name}_column_depth"] is None:
                    raise CalcError(
                        "missing_input",
                        f"{CALC_ID}: {name}_columns needs {name}_column_depth.",
                        hint="Depth of the columns in the direction of the force.",
                    )
                factor = min(2.5 * (v[f"{name}_column_depth"] / (1000.0 * v[f"{name}_storey"])) ** 2, 1.0)
            area = v[f"{name}_walls"] + factor * columns
            if area <= 0.0:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: the {name} storey has no walls and no columns.",
                    hint=f"Give {name}_walls, {name}_columns or both.",
                )
            areas.append(area)
            factors.append(factor)
        modulus = [modulus_of_concrete(v[f"{name}_concrete"]) for name in ("lower", "upper")]
        ratio = modulus[0] * areas[0] / (modulus[1] * areas[1]) * v["upper_storey"] / v["lower_storey"]
        least = 0.5 if quake else 0.4
        result = {
            "stiffness_ratio": ratio,
            "least_ratio": least,
            "utilization": 100.0 * least / ratio,
            "lower_area": areas[0],
            "upper_area": areas[1],
            "lower_factor": factors[0],
            "upper_factor": factors[1],
        }
    if ratio < least * (1.0 - 1e-9):
        ctx.warn(
            "lower_part_too_soft",
            "The part below the transfer floor is too soft. Let more walls go down, make them thicker or use stronger concrete.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Stiffness below and above a transfer storey (JGJ 3)",
        version="1.0.0",
        summary="Ratio of the lateral stiffness of the storeys below a transfer floor to that of the storeys above, by shear stiffness or by displacement, to JGJ 3, Annex E.",
        keywords=(
            "transfer storey",
            "stiffness ratio",
            "soft storey",
            "equivalent shear stiffness",
            "tall building",
            "JGJ 3",
            "转换层",
            "等效剪切刚度比",
            "等效侧向刚度比",
            "附录E",
            "上下刚度比",
        ),
        inputs=(
            Param(
                "method",
                "shear: for a transfer floor in storey 1 or 2, by the area of walls and columns. displacement: for a higher one, by the sway of two models.",
                kind="choice",
                choices=("shear", "displacement"),
            ),
            Param(
                "earthquake",
                "yes: the building is designed for earthquakes.",
                kind="choice",
                choices=("yes", "no"),
                default="yes",
                default_reason="the stricter limit",
            ),
            Param(
                "lower_concrete",
                "Concrete of the transfer storey.",
                kind="choice",
                choices=("C20", "C25", "C30", "C35", "C40", "C45", "C50", "C55", "C60", "C65", "C70", "C75", "C80"),
                required=False,
            ),
            Param(
                "upper_concrete",
                "Concrete of the storey above.",
                kind="choice",
                choices=("C20", "C25", "C30", "C35", "C40", "C45", "C50", "C55", "C60", "C65", "C70", "C75", "C80"),
                required=False,
            ),
            positive("lower_storey", "Height of the transfer storey.", "m", "h_1", False),
            positive("upper_storey", "Height of the storey above.", "m", "h_2", False),
            zero(
                "lower_walls",
                "Area of all walls of the transfer storey in the direction of the force, without flanges.",
                "mm**2",
                "A_w1",
                "no walls",
            ),
            zero("upper_walls", "The same for the storey above.", "mm**2", "A_w2", "no walls"),
            zero("lower_columns", "Area of all columns of the transfer storey.", "mm**2", "A_c1", "no columns"),
            zero("upper_columns", "Area of all columns of the storey above.", "mm**2", "A_c2", "no columns"),
            positive(
                "lower_column_depth",
                "Depth of the columns of the transfer storey in the direction of the force. Take the mean if they differ.",
                "mm",
                "h_c1",
                False,
            ),
            positive("upper_column_depth", "The same for the storey above.", "mm", "h_c2", False),
            positive(
                "lower_height", "Height of the model below: from the base to the transfer floor.", "m", "H_1", False
            ),
            positive("lower_sway", "Sway of this model at its top.", "mm", "Δ_1", False),
            positive("upper_height", "Height of the model of the storeys above.", "m", "H_2", False),
            positive("upper_sway", "Sway of this model at its top under the same force.", "mm", "Δ_2", False),
        ),
        outputs=(
            Output("stiffness_ratio", "Stiffness below over the stiffness above. Best near 1.", "1", "γ_e"),
            Output("least_ratio", "Least value.", "1", "γ_min"),
            Output("utilization", "Least value over the ratio.", "percent", "η"),
            Output("lower_area", "Shear area of the transfer storey.", "mm**2", "A_1"),
            Output("upper_area", "Shear area of the storey above.", "mm**2", "A_2"),
            Output("lower_factor", "Factor on the area of the columns of the transfer storey.", "1", "C_1"),
            Output("upper_factor", "Factor on the area of the columns above.", "1", "C_2"),
        ),
        formulas=(
            "shear: γ_e = G_1·A_1/(G_2·A_2)·h_2/h_1, G = 0.4·E_c",
            "A_1 = A_w1 + C_1·A_c1, A_2 = A_w2 + C_2·A_c2",
            "C_1 = 2.5·(h_c1/h_1)² ≤ 1, C_2 = 2.5·(h_c2/h_2)² ≤ 1",
            "displacement: γ_e = Δ_2·H_1/(Δ_1·H_2)",
            "shear: γ_min = 0.5 with earthquakes, else 0.4",
            "displacement: γ_min = 0.8 with earthquakes, else 0.5",
            "η = γ_min/γ_e",
        ),
        assumptions=("All columns of a storey have about the same depth. Else the code adds them up one by one.",),
        limitations=(
            SCOPE_WALL,
            "With the transfer floor above storey 2, the ratio of the stiffness of the transfer storey to the storey above must also be at least 0.6 (E.0.2), see R-9503.",
            "The two models have the same width of load and are fixed at their base.",
        ),
        sources=(
            jgj3("E.0.1", "Ratio of the shear stiffness."),
            jgj3("E.0.2 and E.0.3", "Ratio of the lateral stiffness for higher transfer floors."),
        ),
        related=(
            "mechanical/R-9503",
            "mechanical/R-4307",
            "mechanical/R-5301",
        ),
        formula=_formula,
    )
)

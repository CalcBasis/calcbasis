"""mechanical/R-4801 — Bent of a workshop with stepped columns."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    statics,
)
from ._prestress import signed

CALC_ID = "mechanical/R-4801"


def _formula(v, ctx):
    height, top = v["height"], v["upper_height"]
    if top >= height:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: upper_height must be below height.",
            hint="height goes from the base to the roof beam.",
        )
    brake_at = v["brake_height"]
    if (v["brake_a"] != 0.0 or v["brake_b"] != 0.0) and brake_at is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a braking force needs brake_height.",
            hint="Measure from the roof beam down to the force.",
        )
    y = brake_at if brake_at is not None else 0.0
    if y >= height:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: brake_height must be below height.",
            hint="Measure from the roof beam down to the force.",
        )
    e = v["concrete_modulus"]
    upper, lower = e * v["upper_inertia"] / 1e9, e * v["lower_inertia"] / 1e9

    def part(power, start=0.0):
        """∫ s·(s − start)^power / EI ds from start to the base"""

        def whole(s):
            z = s - start
            return z ** (power + 2) / (power + 2) + start * z ** (power + 1) / (power + 1)

        step = max(top, start)
        return whole(step) / upper + (whole(height) - whole(step)) / lower

    soft = part(1)
    moved = {}
    for side in ("a", "b"):
        moved[side] = (
            v[f"wind_{side}"] * part(2) / 2.0 + v[f"brake_{side}"] * part(1, y) + v[f"moment_{side}"] * part(0, top)
        )
    stiffness = 2.0 / soft
    count = v["middle_columns"]
    if count > 0:
        if v["middle_upper_inertia"] is None or v["middle_lower_inertia"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: middle columns need their own second moments of area.",
                hint="Give middle_upper_inertia and middle_lower_inertia.",
            )
        keep = upper, lower
        upper, lower = e * v["middle_upper_inertia"] / 1e9, e * v["middle_lower_inertia"] / 1e9
        middle = part(1)
        upper, lower = keep
        stiffness += count / middle
    drift = (v["roof_force"] + (moved["a"] + moved["b"]) / soft) / stiffness
    result = {"roof_drift": 1e3 * drift, "edge_share": 100.0 / soft / stiffness}
    for side in ("a", "b"):
        force = (drift - moved[side]) / soft
        wind, brake, turn = v[f"wind_{side}"], v[f"brake_{side}"], v[f"moment_{side}"]
        above = force * top + wind * top**2 / 2.0 + brake * max(top - y, 0.0)
        result[f"top_force_{side}"] = force
        result[f"moment_above_{side}"] = above
        result[f"moment_below_{side}"] = above + turn
        result[f"base_moment_{side}"] = force * height + wind * height**2 / 2.0 + brake * (height - y) + turn
        result[f"base_shear_{side}"] = force + wind * height + brake
    if count > 0:
        result["middle_base_shear"] = drift / middle
        result["middle_base_moment"] = drift / middle * height
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Bent of a workshop with stepped columns",
        version="1.0.0",
        summary="Forces in the columns of a one-storey workshop frame with a hinged stiff roof beam, under wind, crane moments and crane braking, shared by the stiffness of the stepped columns.",
        keywords=(
            "workshop bent",
            "stepped column",
            "shear distribution method",
            "crane column",
            "one-storey factory",
            "hinged bent",
            "排架",
            "剪力分配法",
            "变截面柱",
            "单层厂房",
            "上柱下柱",
            "吊车荷载",
        ),
        inputs=(
            positive("height", "Height of the columns, from the base to the roof beam.", "m", "H"),
            positive("upper_height", "Height of the thin upper part, above the crane girder.", "m", "H_u"),
            positive("upper_inertia", "Second moment of area of the upper part of the edge columns.", "mm**4", "I_u"),
            positive("lower_inertia", "Second moment of area of the lower part of the edge columns.", "mm**4", "I_l"),
            positive("concrete_modulus", "Elastic modulus of the concrete.", "MPa", "E_c"),
            Param(
                "middle_columns",
                "Number of middle columns.",
                whole=True,
                unit="1",
                symbol="n",
                hard_min=0,
                default=0,
                default_reason="one bay",
            ),
            positive(
                "middle_upper_inertia",
                "Second moment of area of the upper part of the middle columns.",
                "mm**4",
                "I_mu",
                False,
            ),
            positive(
                "middle_lower_inertia",
                "Second moment of area of the lower part of the middle columns.",
                "mm**4",
                "I_ml",
                False,
            ),
            signed(
                "roof_force",
                "Wind force at the roof beam. Positive to the right.",
                "kN",
                "W",
                0.0,
                "no force at the roof",
            ),
            signed("wind_a", "Wind on the left column. Positive to the right.", "kN/m", "q_A", 0.0, "no wind"),
            signed("wind_b", "Wind on the right column. Positive to the right.", "kN/m", "q_B", 0.0, "no wind"),
            signed(
                "moment_a",
                "Moment on the left column at the step. Positive if it turns clockwise.",
                "kN*m",
                "M_A",
                0.0,
                "no crane load",
            ),
            signed(
                "moment_b",
                "Moment on the right column at the step. Positive if it turns clockwise.",
                "kN*m",
                "M_B",
                0.0,
                "no crane load",
            ),
            signed(
                "brake_a",
                "Crane braking force on the left column. Positive to the right.",
                "kN",
                "T_A",
                0.0,
                "no braking",
            ),
            signed(
                "brake_b",
                "Crane braking force on the right column. Positive to the right.",
                "kN",
                "T_B",
                0.0,
                "no braking",
            ),
            not_negative("brake_height", "Distance from the roof beam down to the braking force.", "m", "y", False),
        ),
        outputs=(
            Output(
                "base_moment_a",
                "Moment at the base of the left column. Positive if the left face is pulled.",
                "kN*m",
                "M_A0",
            ),
            Output("base_shear_a", "Force at the base of the left column.", "kN", "V_A0"),
            Output("base_moment_b", "Moment at the base of the right column.", "kN*m", "M_B0"),
            Output("base_shear_b", "Force at the base of the right column.", "kN", "V_B0"),
            Output("moment_above_a", "Left column: moment just above the step.", "kN*m", "M_A1"),
            Output("moment_below_a", "Left column: moment just below the step.", "kN*m", "M_A2"),
            Output("moment_above_b", "Right column: moment just above the step.", "kN*m", "M_B1"),
            Output("moment_below_b", "Right column: moment just below the step.", "kN*m", "M_B2"),
            Output("top_force_a", "Force from the roof beam on the left column.", "kN", "X_A"),
            Output("top_force_b", "Force from the roof beam on the right column.", "kN", "X_B"),
            Output("middle_base_shear", "Force at the base of each middle column.", "kN", "V_M0"),
            Output("middle_base_moment", "Moment at the base of each middle column.", "kN*m", "M_M0"),
            Output("roof_drift", "Drift of the roof beam.", "mm", "u"),
            Output("edge_share", "Share of a roof force that each edge column takes.", "percent", "η_A"),
        ),
        formulas=(
            "δ = H³/(3·E_c·I_l)·[1 + (H_u/H)³·(I_l/I_u − 1)]",
            "Δ_q = q·H⁴/(8·E_c·I_l)·[1 + (H_u/H)⁴·(I_l/I_u − 1)]",
            "Δ_M = M·(H² − H_u²)/(2·E_c·I_l)",
            "Δ_T = T·∫ s·(s − y)/(E_c·I) ds from y to H",
            "u = (W + Σ(Δ_i/δ_i))/Σ(1/δ_i), X_i = (u − Δ_i)/δ_i",
            "M_0 = X·H + q·H²/2 + T·(H − y) + M, V_0 = X + q·H + T",
        ),
        assumptions=(
            "The roof beam is stiff along its length and has hinges at both ends. The columns are fixed at the base.",
            "Left and right column have the same height and section.",
        ),
        limitations=(
            "Only for one storey. The columns do not lean apart, and the roof forms no truss with them.",
            "Forces along the building and the help of other bents through the roof and the crane girders are not included.",
            "The normal forces and second order effects come on top, see mechanical/R-4201.",
            "Combine the load cases yourself. Wind and braking can act in both directions.",
        ),
        sources=(statics,),
        related=(
            "mechanical/R-4201",
            "mechanical/R-1411",
            "mechanical/R-6201",
            "mechanical/R-4001",
        ),
        formula=_formula,
    )
)

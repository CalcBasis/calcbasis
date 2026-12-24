"""mechanical/C-9405 — Retaining wall in an earthquake (EN 1998-5 or FHWA GEC 3)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._bearing import en1998
from ._gb import gec3, positive

CALC_ID = "mechanical/C-9405"
SCOPE = (
    "Follows EN 1998-5:2004, first-generation Eurocode, or FHWA GEC No. 3. The national annex can change the factors."
)
FOOT = 0.3048


def earth_factor(phi: float, delta: float, psi: float, beta: float, theta: float) -> float:
    """Active earth pressure factor with the angle θ of the earthquake (EN 1998-5, E.2 and E.3), angles in radians."""
    bottom = math.cos(theta) * math.sin(psi) ** 2 * math.sin(psi - theta - delta)
    if bottom <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the earthquake is too strong for this formula.",
            hint="Use a model of the soil and the wall in time.",
        )
    top = math.sin(psi + phi - theta) ** 2
    if beta > phi - theta:
        return top / bottom
    root = math.sin(phi + delta) * math.sin(phi - beta - theta) / (math.sin(psi - theta - delta) * math.sin(psi + beta))
    return top / (bottom * (1.0 + math.sqrt(root)) ** 2)


def coefficient(v: dict) -> tuple[float, float]:
    """Horizontal and vertical seismic coefficients."""
    if v["horizontal_coefficient"] is not None:
        horizontal = v["horizontal_coefficient"]
    elif v["ground_acceleration"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give ground_acceleration or horizontal_coefficient.",
            hint="The ground acceleration at the surface as a share of g.",
        )
    elif v["code"] == "en1998":
        horizontal = v["ground_acceleration"] / {"moves_300": 2.0, "moves_200": 1.5, "fixed": 1.0}[v["movement"]]
    else:
        top = v["ground_acceleration"] * (1.2 if v["hard_rock"] == "yes" else 1.0)
        height, factor = v["height"] / FOOT, 1.0
        if height > 70.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the height factor of the manual holds up to 70 ft (21.3 m).",
                hint="Give horizontal_coefficient from a site study.",
            )
        if height > 20.0 and v["one_second_acceleration"] is not None:
            factor = min(1.0 + 0.01 * height * (0.5 * v["one_second_acceleration"] / top - 1.0), 1.0)
            factor = min(factor * (1.2 if v["hard_rock"] == "yes" else 1.0), 1.0)
        horizontal = top * factor * (1.0 if v["movement"] == "fixed" else 0.5)
    vertical = 0.0 if v["code"] == "gec3" else horizontal * (0.5 if v["strong_vertical"] == "yes" else 0.33)
    return horizontal, vertical


def _formula(v, ctx):
    kh, kv = coefficient(v)
    h, b = v["height"], v["base_width"]
    phi = math.atan(math.tan(math.radians(v["friction_angle"])) / v["material_factor"])
    psi, beta, delta = math.radians(v["back_angle"]), math.radians(v["slope"]), math.radians(v["wall_friction_angle"])
    if delta > 2.0 / 3.0 * math.radians(v["friction_angle"]) * (1.0 + 1e-9) and v["code"] == "en1998":
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: EN 1998-5 allows a wall friction angle of at most two thirds of the friction angle.",
            hint="Lower wall_friction_angle.",
        )
    if beta > phi:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the slope is steeper than the design friction angle, so it slides without an earthquake.",
            hint="Make the slope flatter.",
        )
    calm = earth_factor(phi, delta, psi, beta, 0.0)
    still = 0.5 * v["soil_unit_weight"] * calm * h**2
    best = None
    for sign in (1.0, -1.0):
        share = 1.0 + sign * kv
        theta = math.atan(kh / share)
        factor = earth_factor(phi, delta, psi, beta, theta)
        total = 0.5 * v["soil_unit_weight"] * share * factor * h**2
        across, down = math.sin(psi - delta), math.cos(psi - delta)
        lever = still * h / 3.0 + (total - still) * v["increment_height"] * h
        normal = v["wall_weight"] * share + total * down
        push = total * across + kh * v["wall_weight"]
        height = lever / total
        reach = b - height / math.tan(psi)
        resisting = v["wall_weight"] * share * v["weight_arm"] + total * down * reach
        tipping = lever * across + kh * v["wall_weight"] * v["weight_height"]
        slide, tip = v["friction"] * normal / push, resisting / tipping
        middle = (resisting - tipping) / normal
        case = {
            "sliding_safety": slide,
            "overturning_safety": tip,
            "earth_force": total,
            "earth_factor": factor,
            "earth_height": height,
            "earthquake_angle": math.degrees(theta),
            "vertical_load": normal,
            "horizontal_load": push,
            "wall_inertia": kh * v["wall_weight"],
            "eccentricity": b / 2.0 - middle,
            "vertical_sign": sign,
        }
        if beta > phi - theta:
            case["steep"] = 1.0
        if best is None or min(slide, tip) < min(best["sliding_safety"], best["overturning_safety"]):
            best = case
    if best.pop("steep", None):
        ctx.warn(
            "slope_too_steep",
            "In the earthquake the slope behind the wall is no longer stable. The formula then gives only a rough force.",
        )
    for name, word in (("sliding_safety", "sliding"), ("overturning_safety", "overturning")):
        if best[name] < 1.0 - 1e-9:
            ctx.warn(name.split("_")[0] + "_fails", f"The safety against {word} is {best[name]:.3g}, less than 1.")
    if best["eccentricity"] > b / 3.0:
        ctx.warn(
            "large_eccentricity",
            "The resultant is more than a third of the base from its middle. Check the bearing capacity (C-2510).",
        )
    if h > 10.0 and v["code"] == "en1998":
        ctx.warn(
            "high_wall",
            "The wall is higher than 10 m. EN 1998-5 asks for a study of the ground motion over the height.",
        )
    return {
        **best,
        "horizontal_coefficient_used": kh,
        "vertical_coefficient": kv,
        "static_force": still,
        "static_factor": calm,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Retaining wall in an earthquake (EN 1998-5 or FHWA GEC 3)",
        version="1.0.0",
        summary="Earth force on a retaining wall in an earthquake by Mononobe-Okabe, and the safety of the wall against sliding and overturning with its own inertia, with the seismic coefficients of EN 1998-5:2004 or of FHWA GEC No. 3.",
        keywords=(
            "retaining wall",
            "earthquake",
            "seismic",
            "mononobe-okabe",
            "pseudo-static",
            "gravity wall",
            "sliding",
            "overturning",
            "Eurocode 8",
            "FHWA",
            "挡土墙",
            "抗震",
            "地震土压力",
            "物部冈部",
            "拟静力法",
            "抗滑移",
            "抗倾覆",
            "重力式挡墙",
        ),
        inputs=(
            Param("code", "Rules for the seismic coefficients.", kind="choice", choices=("en1998", "gec3")),
            positive(
                "ground_acceleration",
                "Peak ground acceleration at the surface as a share of g: α·S to EN 1998-5, F_PGA·PGA to GEC 3.",
                "1",
                "a_s",
                False,
            ),
            Param(
                "movement",
                "What the wall may move in the earthquake: moves_300 up to 300·a_s mm, moves_200 up to 200·a_s mm, fixed for walls that cannot move. GEC 3 halves the force for walls that can move 25 to 50 mm.",
                kind="choice",
                choices=("moves_300", "moves_200", "fixed"),
                default="fixed",
                default_reason="the largest force",
            ),
            Param(
                "strong_vertical",
                "EN 1998-5: is the vertical acceleration more than 0.6 of the horizontal one?",
                kind="choice",
                choices=("no", "yes"),
                default="yes",
                default_reason="the larger vertical coefficient",
            ),
            positive(
                "one_second_acceleration",
                "GEC 3: spectral acceleration at one second, F_v·S_1, as a share of g. It lowers the force on walls higher than 6.1 m.",
                "1",
                "S_v",
                False,
            ),
            Param(
                "hard_rock",
                "GEC 3: does the wall stand on rock of site class A or B?",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="the usual ground",
            ),
            positive(
                "horizontal_coefficient",
                "Own horizontal seismic coefficient. Comes before the rules above.",
                "1",
                "k_h1",
                False,
            ),
            positive("height", "Height of the wall, over which the soil presses.", "m", "H"),
            positive("base_width", "Width of the base.", "m", "B"),
            positive("wall_weight", "Weight of the wall per metre, with the soil on its heel.", "kN/m", "W"),
            positive(
                "weight_arm", "Distance of the centre of that weight from the front edge of the base.", "m", "x_W"
            ),
            positive("weight_height", "Height of the centre of that weight above the base.", "m", "y_W"),
            positive("friction", "Friction factor below the base for the design.", "1", "μ"),
            positive("soil_unit_weight", "Unit weight of the dry or moist soil behind the wall.", "kN/m**3", "γ"),
            Param(
                "friction_angle",
                "Friction angle of the soil behind the wall.",
                unit="deg",
                symbol="φ",
                hard_min=5.0,
                hard_max=50.0,
            ),
            Param(
                "material_factor",
                "Partial factor on tan φ: 1.25 is the value that EN 1998-5 recommends, 1.0 for GEC 3.",
                unit="1",
                symbol="γ_φ",
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param(
                "wall_friction_angle",
                "Friction angle between soil and wall.",
                unit="deg",
                symbol="δ",
                hard_min=0.0,
                hard_max=40.0,
                default=0.0,
                default_reason="no friction, on the safe side",
            ),
            Param(
                "back_angle",
                "Angle of the back of the wall from the horizontal. 90 is vertical; less when the soil lies on the wall.",
                unit="deg",
                symbol="ψ",
                hard_min=45.0,
                hard_max=100.0,
                default=90.0,
                default_reason="vertical back",
            ),
            Param(
                "slope",
                "Slope of the ground behind the wall.",
                unit="deg",
                symbol="β",
                hard_min=0.0,
                hard_max=45.0,
                default=0.0,
                default_reason="level ground",
            ),
            Param(
                "increment_height",
                "Height of the extra force of the earthquake over the height of the wall. 1/3 holds for walls that can turn about their toe.",
                unit="1",
                symbol="η_h",
                hard_min=0.333,
                hard_max=0.6667,
                default=0.5,
                default_reason="EN 1998-5, 7.3.2.3(4)",
            ),
        ),
        outputs=(
            Output("sliding_safety", "Resistance over load for sliding.", "1", "K_s"),
            Output("overturning_safety", "Resistance over load for overturning about the front edge.", "1", "K_o"),
            Output("earth_force", "Earth force in the earthquake per metre, static part included.", "kN/m", "E_d"),
            Output("static_force", "Earth force without the earthquake.", "kN/m", "E_s"),
            Output("earth_factor", "Earth pressure factor in the earthquake.", "1", "K"),
            Output("static_factor", "Earth pressure factor without the earthquake.", "1", "K_0"),
            Output("earth_height", "Height of the earth force above the base.", "m", "z_E"),
            Output("wall_inertia", "Horizontal inertia force of the wall.", "kN/m", "F_h"),
            Output("horizontal_load", "Sum of the horizontal forces.", "kN/m", "H_d"),
            Output("vertical_load", "Vertical load on the base.", "kN/m", "N_d"),
            Output("eccentricity", "Distance of the resultant from the middle of the base.", "m", "e"),
            Output("horizontal_coefficient_used", "Horizontal seismic coefficient.", "1", "k_h"),
            Output("vertical_coefficient", "Vertical seismic coefficient.", "1", "k_v"),
            Output(
                "vertical_sign",
                "Direction of the vertical shaking that governs: 1 adds weight, −1 takes it away.",
                "1",
                "s_v",
            ),
            Output("earthquake_angle", "Angle by which the earthquake turns the weight.", "deg", "θ"),
        ),
        formulas=(
            "k_h = a_s/r, r = 2, 1.5 or 1; k_v = 0.5·k_h or 0.33·k_h, EN 1998-5",
            "k_h = r·α_H·a_s, r = 0.5 or 1; k_v = 0; α_H = 1 + 0.01·H·(0.5·S_v/a_s − 1), H in ft, GEC 3",
            "tan θ = k_h/(1 ± k_v), tan φ_d = tan φ/γ_φ",
            "K = sin²(ψ + φ_d − θ)/(cos θ·sin²ψ·sin(ψ − θ − δ)·(1 + √(sin(φ_d + δ)·sin(φ_d − β − θ)/(sin(ψ − θ − δ)·sin(ψ + β))))²)",
            "E_d = 1/2·γ·(1 ± k_v)·K·H²",
            "z_E = (E_s·H/3 + (E_d − E_s)·η_h·H)/E_d",
            "N_d = W·(1 ± k_v) + E_d·cos(ψ − δ), H_d = E_d·sin(ψ − δ) + k_h·W",
            "K_s = μ·N_d/H_d",
            "K_o = (W·(1 ± k_v)·x_W + E_d·cos(ψ − δ)·(B − z_E/tan ψ))/(E_d·sin(ψ − δ)·z_E + k_h·W·y_W)",
        ),
        assumptions=(
            "The wall moves enough for active pressure in the soil.",
            "The same seismic coefficients act on the wall and on the soil.",
            "The calculation tries both directions of the vertical shaking and gives the worse one. The signs in formula E.1 and in E.6 of the standard do not agree, so downward force goes with k_h/(1 + k_v) as in E.8 to E.11.",
            "The soil in front of the wall is left out.",
        ),
        limitations=(
            SCOPE,
            "The soil behind the wall is dry or drained. Water needs the extra terms of E.6 and E.7.",
            "The back of the wall is one plane. For a wall with a heel use the upright plane through the end of the heel.",
            "For a slope that is not stable in the earthquake the formula gives only a rough value.",
            "EN 1998-5 wants the resistance to be at least the load with design values (1.0). GEC 3 has its own load and resistance factors.",
            "Saturated sand that can lose its strength is not covered (C-2505, C-2506).",
            "Bearing capacity in the earthquake is a check of its own (C-2510).",
        ),
        sources=(
            en1998("7.3.2 and Annex E", "Seismic coefficients and earth force on retaining walls."),
            gec3("11.4 and 11.5", "Seismic coefficient with the height factor."),
        ),
        related=(
            "mechanical/C-9401",
            "mechanical/C-9404",
            "mechanical/C-2510",
            "mechanical/L-1309",
        ),
        formula=_formula,
    )
)

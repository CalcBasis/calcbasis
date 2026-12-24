"""mechanical/C-6406 — Pile socketed in rock (IS 14593)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import is12070, is14593, not_negative, positive

CALC_ID = "mechanical/C-6406"
SCOPE = "Follows IS 14593:1998 for bored cast-in-place piles up to 1.5 m in diameter."
TONNE = 9.80665  # kPa in 1 t/m²
# Figure 1: common logarithm of the strength in t/m², α
STRENGTH = (
    (1.606, 0.814),
    (1.657, 0.729),
    (1.784, 0.591),
    (1.911, 0.486),
    (2.038, 0.397),
    (2.165, 0.330),
    (2.292, 0.272),
    (2.419, 0.228),
    (2.547, 0.192),
    (2.674, 0.158),
    (2.801, 0.127),
    (2.928, 0.107),
    (3.055, 0.089),
    (3.182, 0.074),
    (3.309, 0.060),
    (3.436, 0.049),
    (3.564, 0.042),
    (3.691, 0.033),
    (3.818, 0.029),
    (4.0, 0.020),
)
# Figure 2: mass factor, β
MASS = (
    (0.13, 0.425),
    (0.164, 0.500),
    (0.212, 0.575),
    (0.260, 0.630),
    (0.309, 0.677),
    (0.357, 0.717),
    (0.405, 0.750),
    (0.453, 0.780),
    (0.502, 0.805),
    (0.550, 0.828),
    (0.598, 0.855),
    (0.646, 0.875),
    (0.695, 0.897),
    (0.743, 0.913),
    (0.791, 0.932),
    (0.839, 0.947),
    (0.887, 0.965),
    (0.936, 0.978),
    (1.0, 1.0),
)
# Figure 3: limit pressure and friction, both in t/m²
FRICTION = (
    (0.0, 0.0),
    (5.0, 1.21),
    (13.3, 2.87),
    (21.6, 4.43),
    (29.9, 5.91),
    (38.2, 7.12),
    (46.5, 8.22),
    (54.8, 9.15),
    (63.1, 9.94),
    (71.4, 10.54),
    (79.7, 11.0),
    (88.0, 11.3),
    (96.3, 11.53),
    (104.6, 11.73),
    (112.9, 11.86),
    (121.0, 11.97),
    (129.5, 12.08),
    (137.8, 12.15),
    (150.0, 12.2),
)
TIP = ((0.0, 0.8), (1.0, 2.8), (2.0, 3.6), (3.0, 4.2), (5.0, 4.9), (7.0, 5.2))
SOCKET = {"sound": (1.0, 2.0), "moderately_weathered": (2.0, 3.0), "soft": (3.0, 4.0)}


def _line(x, points):
    for (x1, y1), (x2, y2) in zip(points, points[1:], strict=False):
        if x <= x2:
            return y1 + (y2 - y1) * (x - x1) / (x2 - x1)
    return points[-1][1]


def _formula(v, ctx):
    d, socket, method = v["diameter"], v["socket_length"], v["method"]
    if d > 1.5 * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the standard covers piles up to 1.5 m in diameter.",
            hint="For larger shafts see C-6305.",
        )
    needs = {
        "core_strength": ("rock_strength", "mass_factor"),
        "strong_rock": ("concrete_strength",),
        "pressuremeter": ("limit_pressure", "overburden", "concrete_strength"),
        "shear_strength": ("shear_tip", "shear_side"),
    }[method]
    lost = [k for k in needs if v[k] is None]
    if lost:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: method {method} also needs {', '.join(lost)}.",
            hint="Give them, or choose another method.",
        )
    area, shaft = math.pi * d**2 / 4.0, math.pi * d
    side_length, result = socket, {}
    if method in ("core_strength", "strong_rock"):
        side_factor = v["side_safety_factor"]
        if method == "strong_rock":
            q, joint, alpha, beta, deep = 1000.0 * v["concrete_strength"], 0.3, 0.05, 1.0, 1.0
        else:
            q = 1000.0 * v["rock_strength"]
            level = math.log10(q / TONNE)
            if not 1.606 <= level <= 4.0 + 1e-9:
                raise CalcError(
                    "out_of_scope",
                    f"{CALC_ID}: the chart of α covers rock from 0.4 to 98 MPa.",
                    hint="For rock as strong as concrete use method strong_rock.",
                )
            alpha, beta, deep = _line(level, STRENGTH), _line(v["mass_factor"], MASS), min(0.8 + 0.2 * socket / d, 2.0)
            joint = v["joint_factor"]
            if joint is None:
                gap, wide = v["joint_spacing"], v["joint_opening"]
                if gap is None or wide is None:
                    raise CalcError(
                        "missing_input",
                        f"{CALC_ID}: the factor for the joints needs joint_spacing and joint_opening.",
                        hint="Or give joint_factor from Table 4 of IS 12070.",
                    )
                if gap <= 0.3 or d <= 0.3 or wide >= 10.0:
                    raise CalcError(
                        "out_of_scope",
                        f"{CALC_ID}: the formula needs joints more than 0.3 m apart and open less than 10 mm, and a pile wider than 0.3 m.",
                        hint="Give joint_factor from Table 4 of IS 12070, or use the pressuremeter method.",
                    )
                joint = min((3.0 + gap / d) / (10.0 * math.sqrt(1.0 + 0.3 * wide / gap)), 0.4)
            result |= {"strength_factor": alpha, "mass_side_factor": beta}
        result |= {"joint_factor_used": joint, "depth_factor": deep}
        tip = q * joint * deep * area
        friction = q * alpha * beta / side_factor
        side = friction * shaft * side_length
    else:
        safety = v["safety_factor"]
        if method == "pressuremeter":
            limit, over = v["limit_pressure"], v["overburden"]
            if limit <= over:
                raise CalcError(
                    "invalid_value",
                    f"{CALC_ID}: the limit pressure must be above the overburden pressure.",
                    hint="Both are in kPa at the level of the tip.",
                )
            kb = _line(socket / d, TIP)
            tip = (over + kb * (limit - over)) * area / safety
            tonnes = limit / TONNE
            if v["weathering"] == "highly":
                if tonnes > 150.0 * (1.0 + 1e-9):
                    raise CalcError(
                        "out_of_scope",
                        f"{CALC_ID}: the chart for highly weathered rock ends at a limit pressure of 1471 kPa.",
                        hint="Use weathering moderately if that describes the rock.",
                    )
                friction = _line(tonnes, FRICTION) * TONNE
            else:
                friction = (tonnes / 3.0 + 3.0) * TONNE
            friction = min(friction, 50.0 * v["concrete_strength"]) / safety
            side_length = max(socket - 0.3 - d / 2.0, 0.0)
            result["tip_factor"] = kb
        else:
            tip = 9.0 * v["shear_tip"] * area / safety
            friction = 0.9 * v["shear_side"] / safety
        side = friction * shaft * side_length
        result["ultimate_load"] = (tip + side) * safety
    least = SOCKET[v["rock_kind"]] if v["rock_kind"] is not None else None
    result |= {
        "safe_load": tip + side,
        "tip_load": tip,
        "side_load": side,
        "safe_side_stress": friction,
        "side_length": side_length,
        "socket_ratio": socket / d,
    }
    if least is not None:
        result |= {"least_socket": least[0] * d, "advised_socket": least[1] * d}
        if socket < least[0] * d * (1.0 - 1e-9):
            ctx.warn(
                "short_socket",
                f"Table 1 suggests a socket of {least[0] * d:.3g} to {least[1] * d:.3g} m for this rock.",
            )
    if v["load"] is not None:
        use = 100.0 * v["load"] / (tip + side)
        result["utilization"] = use
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn("overloaded", f"The load is {use:.4g} % of the safe load.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Pile socketed in rock (IS 14593)",
        version="1.0.0",
        summary="Safe load of a bored pile with a socket in rock from the strength of the rock core, for rock as strong as concrete, from the pressuremeter, or from the shear strength of the rock, to IS 14593:1998, 6.5.",
        keywords=(
            "打到岩石里的桩",
            "pile that ends in rock",
            "rock socket",
            "socketed pile",
            "pile in rock",
            "bored pile",
            "pressuremeter",
            "limit pressure",
            "uniaxial compressive strength",
            "side resistance in rock",
            "IS 14593",
            "嵌岩桩",
            "嵌岩灌注桩",
            "岩石单轴抗压强度",
            "旁压试验",
            "极限压力",
            "印度规范",
            "嵌岩段侧阻力",
        ),
        inputs=(
            Param(
                "method",
                "core_strength: sound rock, from the strength of the core. strong_rock: even rock at least as strong as the concrete. pressuremeter: weathered or closely jointed rock. shear_strength: siltstone, mudstone and weathered sandstone.",
                kind="choice",
                choices=("core_strength", "strong_rock", "pressuremeter", "shear_strength"),
            ),
            positive("diameter", "Diameter of the pile in the socket.", "m", "D"),
            positive("socket_length", "Length of the socket in the rock.", "m", "l_s"),
            positive("rock_strength", "core_strength: uniaxial compressive strength of the rock.", "MPa", "q_c", False),
            Param(
                "mass_factor",
                "core_strength: modulus of the rock mass over that of the rock core.",
                unit="1",
                symbol="j",
                hard_min=0.13,
                hard_max=1.0,
                required=False,
            ),
            positive("joint_spacing", "core_strength: spacing of the joints.", "m", "S", False),
            not_negative("joint_opening", "core_strength: opening of the joints.", "mm", "δ", False),
            Param(
                "joint_factor",
                "core_strength: factor from Table 4 of IS 12070, in place of spacing and opening.",
                unit="1",
                symbol="N_t",
                hard_min=0.0,
                hard_max=0.4,
                required=False,
            ),
            positive(
                "side_safety_factor",
                "core_strength and strong_rock: safety factor on the side resistance. 1 gives the formula as it is printed.",
                "1",
                "F_s",
                default=3.0,
                default_reason="the factor N_j for the tip holds a safety factor of 3, while the printed side part shows none",
            ),
            positive(
                "concrete_strength",
                "strong_rock and pressuremeter: safe compressive stress of the concrete.",
                "MPa",
                "σ_cs",
                False,
            ),
            positive(
                "limit_pressure",
                "pressuremeter: limit pressure from two diameters above to two below the tip.",
                "kPa",
                "p_l",
                False,
            ),
            not_negative(
                "overburden", "pressuremeter: overburden pressure at the level of the tip.", "kPa", "p_0", False
            ),
            Param(
                "weathering",
                "pressuremeter: state of the rock.",
                kind="choice",
                choices=("highly", "moderately"),
                default="highly",
                default_reason="gives the smaller friction",
            ),
            not_negative("shear_tip", "shear_strength: shear strength of the rock below the tip.", "kPa", "c_u", False),
            not_negative(
                "shear_side", "shear_strength: mean shear strength of the rock along the socket.", "kPa", "C_s", False
            ),
            positive(
                "safety_factor",
                "pressuremeter and shear_strength: safety factor on the ultimate load.",
                "1",
                "F",
                default=6.0,
                default_reason="least value for static formulas in 6.12.1",
            ),
            Param(
                "rock_kind",
                "Kind of rock, for the socket length of Table 1.",
                kind="choice",
                choices=("sound", "moderately_weathered", "soft"),
                required=False,
            ),
            positive("load", "Working load on the pile, for a check.", "kN", "P", False),
        ),
        outputs=(
            Output("safe_load", "Safe load of the pile.", "kN", "Q_s"),
            Output("utilization", "Load over the safe load.", "percent", "η"),
            Output("tip_load", "Safe load of the tip.", "kN", "Q_b"),
            Output("side_load", "Safe load of the side of the socket.", "kN", "Q_f"),
            Output("ultimate_load", "Ultimate load, pressuremeter and shear_strength.", "kN", "Q_u"),
            Output("safe_side_stress", "Safe side resistance.", "kPa", "f_s"),
            Output("side_length", "Length of the socket that carries friction.", "m", "l_f"),
            Output("joint_factor_used", "Factor for the joints.", "1", "N_j"),
            Output("depth_factor", "Factor for the depth of the socket.", "1", "N_d"),
            Output("strength_factor", "Side factor for the strength of the rock.", "1", "α"),
            Output("mass_side_factor", "Side factor for the jointing of the rock.", "1", "β"),
            Output("tip_factor", "Factor of the limit pressure at the tip.", "1", "K_b"),
            Output("socket_ratio", "Socket over the diameter.", "1", "r_s"),
            Output("least_socket", "Shortest socket of Table 1.", "m", "l_1"),
            Output("advised_socket", "Upper end of Table 1.", "m", "l_2"),
        ),
        formulas=(
            "Q_s = Q_b + Q_f, A_p = π·D²/4, Q_f = f_s·π·D·l_f",
            "core_strength: Q_b = q_c·N_j·N_d·A_p, N_d = 0.8 + 0.2·l_s/D ≤ 2, f_s = q_c·α·β/F_s",
            "N_j = (3 + S/D)/(10·√(1 + 300·δ/S)) ≤ 0.4, or N_t",
            "strong_rock: q_c = σ_cs, N_j = 0.3, N_d = 1, α = 0.05, β = 1",
            "pressuremeter: Q_b = (p_0 + K_b·(p_l − p_0))·A_p/F, l_f = l_s − 0.3 m − D/2",
            "highly: f_l from Figure 3; moderately: f_l = p_l/3 + 3 t/m²; f_s = min(f_l, 0.05·σ_cs)/F",
            "shear_strength: Q_b = 9·c_u·A_p/F, f_s = 0.9·C_s/F",
            "K_b at l_s/D of 0, 1, 2, 3, 5, 7: 0.8, 2.8, 3.6, 4.2, 4.9, 5.2",
        ),
        assumptions=(
            "The rock is sound for at least one diameter below the tip, without holes or soft layers.",
            "The bottom and the sides of the socket are clean.",
        ),
        limitations=(
            SCOPE,
            "The standard calls the first formula the safe load. Its side part shows no safety factor, so the calculation divides it by side_safety_factor.",
            "α, β and the friction for highly weathered rock are read from Figures 1 to 3, within about 3 % of the full scale.",
            "The friction of the soil above the rock is left out, as in the standard for the third method.",
            "The formula for moderately weathered rock is printed in t/m² and turned into kPa here.",
            "The concrete section must carry the load as well (6.5.1.4). The standard asks for a load test on a trial pile.",
        ),
        sources=(
            is14593("6.5.1, 6.12, Tables 1 and 2, Figures 1 to 3", "The four ways to the load and the safety factor."),
            is12070("Table 4", "Factor for the joints."),
        ),
        related=(
            "mechanical/C-6305",
            "mechanical/C-6401",
            "mechanical/C-2306",
        ),
        formula=_formula,
    )
)

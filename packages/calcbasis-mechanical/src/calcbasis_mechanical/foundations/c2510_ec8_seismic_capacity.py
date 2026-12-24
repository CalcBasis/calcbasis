"""mechanical/C-2510 — Seismic bearing capacity of a strip footing (Eurocode 8, Annex F)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._bearing import capacity_factors, en1998
from ._gb import not_negative, positive, zero

CALC_ID = "mechanical/C-2510"
SCOPE = "Follows Eurocode 8 with its recommended values. The National Annex may set others."

GRAVITY = 9.81
# a, b, c, d, e, f, m, k, k', c_T, c_M, c'_M, beta, gamma of Table F.1
_NUMBERS = {
    "clay": (0.70, 1.29, 2.14, 1.81, 0.21, 0.44, 0.21, 1.22, 1.00, 2.00, 2.00, 1.00, 2.57, 1.85),
    "sand": (0.92, 1.25, 0.92, 1.25, 0.41, 0.32, 0.96, 1.00, 0.39, 1.14, 1.01, 1.01, 2.90, 2.80),
}
_MODEL = {"dense_sand": 1.0, "loose_dry_sand": 1.15, "loose_wet_sand": 1.5, "clay": 1.0, "sensitive_clay": 1.15}


def interaction(kind, n, shear, moment, inertia):
    """Left side of expression (F.1) without the −1; infinite when the vertical force alone is too large."""
    a, b, c, d, e, f, m, k, k1, ct, cm, cm1, beta, gamma = _NUMBERS[kind]
    room = (1.0 - m * inertia**k) ** k1 - n if m * inertia**k < 1.0 else -1.0
    if room <= 0.0 or e * inertia >= 1.0 or f * inertia >= 1.0:
        return math.inf
    first = (1.0 - e * inertia) ** ct * (beta * shear) ** ct / (n**a * room**b)
    return first + (1.0 - f * inertia) ** cm1 * (gamma * moment) ** cm / (n**c * room**d)


def _formula(v, ctx):
    soil, b, gamma = v["soil"], v["width"], v["unit_weight"]
    kind = "clay" if "clay" in soil else "sand"
    ground = v["acceleration_ratio"] * v["soil_factor"]
    safe = v["material_factor"]
    if kind == "clay":
        strength = v["undrained_strength"]
        if strength is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: clay needs undrained_strength.",
                hint="For sand that builds up pore pressure use its cyclic undrained strength and soil clay.",
            )
        most = (math.pi + 2.0) * strength / safe * b
        inertia = ground * gamma * b / strength
        worst = [(most, inertia)]
    else:
        angle = v["friction_angle"]
        if angle is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: sand needs friction_angle.",
                hint="Enter the characteristic value; the material factor is applied here.",
            )
        design = math.atan(math.tan(math.radians(angle)) / safe)
        _, nq = capacity_factors(math.degrees(design))
        n_gamma = 2.0 * (nq - 1.0) * math.tan(design)
        inertia = ground / math.tan(design)
        worst = [(0.5 * gamma * (1.0 + s * 0.5 * ground) * b * b * n_gamma, inertia) for s in (-1.0, 1.0)]
    small = v["neglect_inertia"] == "yes"
    if small:
        if kind == "sand" and ground >= 0.1:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the inertia of sand may be left out only for a_g·S below 0.1 g.",
                hint="Leave neglect_inertia at no.",
            )
        worst = [(w[0], 0.0) for w in worst]
        inertia = 0.0
    model = _MODEL[soil]
    checks = []
    for most, force in worst:
        n = model * v["normal_force"] / most
        shear = model * v["shear_force"] / most
        moment = model * v["moment"] / (b * most)
        checks.append((interaction(kind, n, shear, moment, force), most, n, shear, moment))
    value, most, n, shear, moment = max(checks)
    a, _, _, _, _, _, m, k, k1, *_ = _NUMBERS[kind]
    limit = max(1.0 - m * inertia**k, 0.0) ** k1
    result = {
        "largest_capacity": most,
        "normal_ratio": n,
        "shear_ratio": shear,
        "moment_ratio": moment,
        "soil_inertia": inertia,
        "normal_limit": limit,
    }
    if shear > 1.0:
        value = math.inf
    if math.isinf(value):
        ctx.warn(
            "fails", "The vertical force or the inertia of the soil is too large, whatever the moment and the shear."
        )
        return {**result, "passes": 0.0}
    if value > 1.0 + 1e-9:
        ctx.warn("fails", f"The interaction value is {value:.4g}; it must not exceed 1.")
    return {**result, "passes": 1.0 if value <= 1.0 + 1e-9 else 0.0, "interaction": value}


register(
    Calculation(
        id=CALC_ID,
        name="Seismic bearing capacity of a strip footing (Eurocode 8, Annex F)",
        version="1.0.0",
        summary="Checks a shallow strip footing under vertical force, shear, moment and the inertia of the soil with the interaction formula of EN 1998-5, Annex F.",
        keywords=(
            "ground below a strip footing fails in an earthquake Eurocode",
            "strip footing earthquake Eurocode",
            "seismic bearing capacity",
            "Annex F",
            "interaction formula",
            "N-V-M",
            "Pecker",
            "soil inertia",
            "strip footing",
            "抗震地基承载力",
            "N-V-M 相互作用",
            "欧标附录F",
            "条形基础",
            "地震惯性力",
            "EN 1998-5",
        ),
        inputs=(
            Param(
                "soil",
                "Soil below the base; it also sets the model factor of Table F.2. dense_sand includes medium-dense sand, loose_wet_sand is saturated. Take clay for saturated sand that builds up pore pressure.",
                kind="choice",
                choices=("dense_sand", "loose_dry_sand", "loose_wet_sand", "clay", "sensitive_clay"),
            ),
            positive("width", "Width of the strip.", "m", "B"),
            positive("normal_force", "Design vertical force per metre.", "kN/m", "N_Ed"),
            zero("shear_force", "Design shear force per metre, without its sign.", "kN/m", "V_Ed", "no shear force"),
            zero("moment", "Design moment per metre, without its sign.", "kN", "M_Ed", "no moment"),
            positive("unit_weight", "Unit weight of the soil.", "kN/m**3", "γ", hard_max=30.0),
            not_negative(
                "acceleration_ratio",
                "Design ground acceleration on rock a_g as a share of gravity.",
                "1",
                "α",
                hard_max=1.5,
            ),
            Param("soil_factor", "Soil factor S of EN 1998-1.", symbol="S", hard_min=1.0, hard_max=2.0),
            positive("undrained_strength", "Characteristic undrained shear strength of clay.", "kPa", "c_u", False),
            Param(
                "friction_angle",
                "Characteristic effective friction angle of sand.",
                unit="deg",
                symbol="φ",
                hard_min=20.0,
                hard_max=50.0,
                required=False,
            ),
            positive("material_factor", "Partial factor on c_u, or on tan φ.", "1", "γ_M", hard_max=2.0),
            Param(
                "neglect_inertia",
                "yes leaves the inertia of the soil out: allowed in most cases for clay, for sand below 0.1 g.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="counting it is on the safe side",
            ),
        ),
        outputs=(
            Output("passes", "1 when the footing passes, else 0.", "1", "G_p"),
            Output("interaction", "Interaction value, at most 1.", "1", "I_F"),
            Output("largest_capacity", "Capacity under a vertical load in the centre.", "kN/m", "N_max"),
            Output("normal_ratio", "Vertical force ratio.", "1", "n_N"),
            Output("shear_ratio", "Shear force ratio.", "1", "n_V"),
            Output("moment_ratio", "Moment ratio.", "1", "n_M"),
            Output("soil_inertia", "Inertia of the soil without a unit.", "1", "F_i"),
            Output("normal_limit", "Largest vertical force ratio that the inertia of the soil leaves.", "1", "n_L"),
        ),
        formulas=(
            "clay: N_max = (π + 2)·c_u/γ_M·B, F_i = α·S·γ·B/c_u",
            "sand: N_max = 0.5·γ·(1 ± 0.5·α·S)·B²·N_γ, F_i = α·S/tan φ_d",
            "n_N = γ_Rd·N_Ed/N_max, n_V = γ_Rd·V_Ed/N_max",
            "n_M = γ_Rd·M_Ed/(B·N_max)",
            "T_V = (1 − e·F_i)^c_T·(β·n_V)^c_T/(n_N^a·(n_L − n_N)^b)",
            "T_M = (1 − f·F_i)^c_m·(γ_m·n_M)^c_M/(n_N^c·(n_L − n_N)^d)",
            "n_L = (1 − m·F_i^k)^k_1, I_F = T_V + T_M ≤ 1",
        ),
        assumptions=(
            "The strip stands on the surface of even soil; the depth of the base is left out, which is on the safe side.",
            "N_γ = 2·(N_q − 1)·tan φ_d, as in EN 1997-1, Annex D.",
            "The worse direction of the vertical acceleration is used for sand.",
        ),
        limitations=(
            SCOPE,
            "The formula holds for a strip, not for pads.",
            "The annex is informative. The sliding check (C-2509) is still needed.",
        ),
        sources=(
            en1998(
                "Annex F, expressions F.1 to F.8, Tables F.1 and F.2",
                "Interaction formula, its numbers and the model factors.",
            ),
        ),
        related=(
            "mechanical/C-2501",
            "mechanical/C-2509",
            "mechanical/C-1009",
            "mechanical/C-2506",
        ),
        formula=_formula,
    )
)

"""mechanical/T-9303 — pressures in the hopper of a silo (EN 1991-4, section 6)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import GRAVITY, positive

CALC_ID = "mechanical/T-9303"
S = 2.0  # cone and square pyramid
B = 0.2


def mean_pressure(weight: float, height: float, top: float, n: float, x: float) -> float:
    """Mean vertical pressure in kPa at the height x above the apex, expression (6.7)."""
    u = x / height
    if abs(n - 1.0) < 1e-9:
        return -weight * height * u * math.log(u) + top * u
    return weight * height / (n - 1.0) * (u - u**n) + top * u**n


def _formula(v, ctx):
    beta, mu, k = math.radians(v["half_angle"]), v["wall_friction"], v["pressure_ratio"]
    height = v["hopper_height"]
    x = v["level"] if v["level"] is not None else height
    if x > height * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the level lies above the hopper.",
            hint="level counts from the apex of the hopper up to hopper_height at most.",
        )
    limit = (1.0 - k) / (2.0 * mu)
    steep = math.tan(beta) < limit
    cot = 1.0 / math.tan(beta)
    used = mu if steep else (1.0 - k) / 2.0 * cot
    weight = v["bulk_density"] * GRAVITY / 1000.0
    top = v["bottom_factor"] * v["top_pressure"]
    fill = 1.0 - B / (1.0 + math.tan(beta) / used)
    n_fill = S * (1.0 - B) * used * cot
    result = {
        "steep": 1.0 if steep else 0.0,
        "limit_angle": math.degrees(math.atan(limit)),
        "mobilized_friction": used,
        "transition_pressure": top,
        "filling_ratio": fill,
        "vertical_filling": mean_pressure(weight, height, top, n_fill, x),
    }
    normal = fill * result["vertical_filling"]
    result |= {"normal_filling": normal, "friction_filling": used * normal}
    if steep:
        inner, wall = math.radians(v["internal_friction"]), math.atan(mu)
        if wall > inner * (1.0 + 1e-9):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the wall is rougher than the solid itself.",
                hint=f"Use at most tan φ_i = {math.tan(inner):.3g} for the wall friction. The solid slides in itself before.",
            )
        eps = wall + math.asin(min(math.sin(wall) / math.sin(inner), 1.0))
        out = (1.0 + math.sin(inner) * math.cos(eps)) / (1.0 - math.sin(inner) * math.cos(2.0 * beta + eps))
        n_out = S * (out * mu * cot + out) - 2.0
        vertical = mean_pressure(weight, height, top, n_out, x)
        result |= {
            "discharge_ratio": out,
            "vertical_discharge": vertical,
            "normal_discharge": out * vertical,
            "friction_discharge": mu * out * vertical,
        }
    else:
        result |= {
            "discharge_ratio": fill,
            "vertical_discharge": result["vertical_filling"],
            "normal_discharge": normal,
            "friction_discharge": used * normal,
        }
    result["largest_normal"] = max(normal, result["normal_discharge"])
    return result


register(
    Calculation(
        id=CALC_ID,
        name="EN 1991-4 pressures in a silo hopper",
        version="1.0.0",
        summary="Pressure and friction on the wall of a conical or square silo hopper while the silo fills and empties, for steep and shallow hoppers, by section 6 of EN 1991-4.",
        keywords=(
            "EN 1991-4 hopper pressure",
            "silo hopper loads",
            "steep or shallow hopper",
            "Walker discharge pressure",
            "cone pressure during emptying",
            "料斗压力",
            "筒仓漏斗壁压力",
            "漏斗卸料压力",
            "锥斗侧压力",
        ),
        inputs=(
            positive("half_angle", "Angle between hopper wall and the vertical.", "deg", "β", hard_max=85.0),
            positive("hopper_height", "Height from the apex to the top of the hopper.", "m", "h_h"),
            positive(
                "top_pressure", "Vertical pressure of the solid at the top of the hopper after filling.", "kPa", "p_vf"
            ),
            positive("bulk_density", "Bulk density of the solid, upper value.", "kg/m**3", "ρ", hard_max=8000.0),
            positive(
                "wall_friction", "Friction coefficient of the hopper wall, lower value.", None, "μ_h", hard_max=1.5
            ),
            Param(
                "pressure_ratio",
                "Ratio of side to vertical pressure at the vertical wall, lower value.",
                symbol="K",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.99,
            ),
            positive("internal_friction", "Angle of internal friction of the solid.", "deg", "φ_i", hard_max=80.0),
            positive("level", "Height above the apex where the pressures are wanted.", "m", "x", required=False),
            Param(
                "bottom_factor",
                "Factor on the pressure at the top of the hopper.",
                symbol="C_b",
                default=1.0,
                default_reason="EN 1991-4, 6.1.2(3), action assessment classes 2 and 3 without dynamic loads",
                hard_min=1.0,
                hard_max=2.0,
            ),
        ),
        outputs=(
            Output("steep", "1 for a steep hopper, 0 for a shallow one.", "1", "i"),
            Output("limit_angle", "Angle between steep and shallow.", "deg", "β_l"),
            Output("largest_normal", "Largest pressure on the wall at this level.", "kPa", "p_n"),
            Output("normal_filling", "Pressure on the wall after filling.", "kPa", "p_nf"),
            Output("friction_filling", "Friction on the wall after filling.", "kPa", "p_tf"),
            Output("normal_discharge", "Pressure on the wall while emptying.", "kPa", "p_ne"),
            Output("friction_discharge", "Friction on the wall while emptying.", "kPa", "p_te"),
            Output("vertical_filling", "Mean vertical pressure in the solid after filling.", "kPa", "p_v,f"),
            Output("vertical_discharge", "Mean vertical pressure in the solid while emptying.", "kPa", "p_v,e"),
            Output("filling_ratio", "Pressure ratio of the hopper after filling.", "1", "F_f"),
            Output("discharge_ratio", "Pressure ratio of the hopper while emptying.", "1", "F_e"),
            Output("mobilized_friction", "Friction coefficient that acts.", "1", "μ_eff"),
            Output(
                "transition_pressure", "Vertical pressure at the top of the hopper with its factor.", "kPa", "p_vft"
            ),
        ),
        formulas=(
            "steep if tan β < (1 − K)/(2·μ_h) = tan β_l; μ_eff = μ_h if steep, otherwise (1 − K)/(2·tan β)",
            "p_v = γ·h_h/(n − 1)·[x/h_h − (x/h_h)^n] + p_vft·(x/h_h)^n, γ = ρ·g, p_vft = C_b·p_vf",
            "F_f = 1 − 0.2/(1 + tan β/μ_eff), n_f = 1.6·μ_eff·cot β, p_nf = F_f·p_v,f, p_tf = μ_eff·p_nf",
            "F_e = (1 + sin φ_i·cos ε)/(1 − sin φ_i·cos(2β + ε)), ε = φ_w + arcsin(sin φ_w/sin φ_i), φ_w = arctan μ_h",
            "n_e = 2·(F_e·μ_h·cot β + F_e) − 2, p_ne = F_e·p_v,e, p_te = μ_h·p_ne; a shallow hopper has the same loads as after filling",
        ),
        assumptions=(
            "The hopper is a cone or a square pyramid with the outlet in the middle.",
            "Emptying uses the reference method of 6.3.3 (Walker). Annex G has another one by Enstad.",
        ),
        limitations=(
            "These are characteristic values. Partial factors, and the lower and upper values of the solid from Annex E, are up to you.",
            "Wedge-shaped and long rectangular hoppers are not covered. Expression (6.8) as printed does not balance the forces for them.",
            "Read in the edition of 2006 without later corrections. National annexes can differ.",
            "Solids that hold air can act like a liquid and need 6.5. This page does not tell mass flow from funnel flow.",
        ),
        sources=(
            Source(
                title="EN 1991-4:2006, Eurocode 1 — Actions on structures — Silos and tanks",
                publisher="CEN",
                license_status="method_cited",
                year=2006,
                section="6.1.1, 6.1.2, 6.3 and 6.4, expressions (6.1) to (6.9) and (6.16) to (6.30)",
                note="Formulas read from a public PDF copy. The properties of the solids in Table E.1 are inputs.",
            ),
        ),
        related=("mechanical/T-9301", "mechanical/L-1304"),
        formula=_formula,
    )
)

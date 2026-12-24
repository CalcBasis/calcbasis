"""mechanical/C-1418 — Fatigue of a reinforced concrete section (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._concrete import CONCRETE, gb50010
from ._concrete import SCOPE_CONCRETE as SCOPE
from ._gb import not_negative, positive, zero

CALC_ID = "mechanical/C-1418"

# fatigue modulus of the concrete, MPa, Table 4.1.7
_MODULUS = {"C30": 1.30e4, "C35": 1.40e4, "C40": 1.50e4, "C45": 1.55e4, "C50": 1.60e4, "C55": 1.65e4, "C60": 1.70e4}
_PRESSED = (0.68, 0.74, 0.80, 0.86, 0.93, 1.00)
_PULLED = (0.63, 0.66, 0.69, 0.72, 0.74, 0.76, 0.80, 0.90, 1.00)
_RANGE = (175.0, 162.0, 156.0, 149.0, 137.0, 123.0, 106.0, 85.0, 60.0, 31.0)  # HRB400, Table 4.2.6-1


def _step(ratio, factors):
    return factors[min(int(10.0 * ratio + 1e-9), len(factors) - 1)]


def _limit(ratio):
    place = min(10.0 * ratio, 9.0)
    k = min(int(place), 8)
    return _RANGE[k] + (_RANGE[k + 1] - _RANGE[k]) * (place - k)


def _formula(v, ctx):
    b, h0, area = v["width"], v["effective_depth"], v["steel_area"]
    top, cover = v["compression_steel"], v["compression_cover"]
    high, low = v["max_moment"], v["min_moment"]
    if low > high:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the smallest moment is above the largest.",
            hint="Swap max_moment and min_moment.",
        )
    if top > 0.0 and cover is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: compression bars need compression_cover.",
            hint="It is the distance from the pressed edge to the axis of these bars.",
        )
    cover = cover or 0.0
    fc, ft, _ = CONCRETE[v["concrete"]]
    ratio_e = 2.0e5 / _MODULUS[v["concrete"]]
    first = ratio_e * (top + area) / b
    second = 2.0 * ratio_e * (top * cover + area * h0) / b
    x = math.sqrt(first**2 + second) - first
    inertia = b * x**3 / 3.0 + ratio_e * top * (x - cover) ** 2 + ratio_e * area * (h0 - x) ** 2
    ratio = low / high
    press = high * 1e6 * x / inertia
    concrete_limit = _step(ratio, _PRESSED) * fc
    steel = ratio_e * high * 1e6 * (h0 - x) / inertia
    span = steel * (1.0 - ratio)
    weld = 0.8 if v["splice"] == "flash_weld" else 1.0
    steel_limit = weld * _limit(ratio)
    uses = [100.0 * press / concrete_limit, 100.0 * span / steel_limit]
    result = {
        "compression_depth": x,
        "concrete_stress": press,
        "concrete_limit": concrete_limit,
        "steel_range": span,
        "steel_limit": steel_limit,
        "steel_stress": steel,
        "concrete_use": uses[0],
        "steel_use": uses[1],
    }
    if v["max_shear"] is not None:
        shear, least = v["max_shear"], v["min_shear"]
        if least > shear:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the smallest shear force is above the largest.",
                hint="Swap max_shear and min_shear.",
            )
        arm = h0 - x / 3.0
        tension = _step(least / shear, _PULLED) * ft
        tau = shear * 1000.0 / (b * arm)
        result |= {"shear_stress": tau, "tension_limit": tension}
        if tau <= 0.6 * tension * (1.0 + 1e-9):
            result["shear_use"] = 100.0 * tau / (0.6 * tension)
        else:
            if v["stirrup_area"] is None or v["stirrup_spacing"] is None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: the concrete cannot carry this shear force alone; give stirrup_area and stirrup_spacing.",
                    hint="A thicker section can do without stirrups.",
                )
            change = shear - least
            eta = change / shear
            stirrup = (
                max(change * 1000.0 - 0.1 * eta * tension * b * h0, 0.0)
                * v["stirrup_spacing"]
                / (v["stirrup_area"] * arm)
            )
            limit = _limit(least / shear)
            result |= {"stirrup_range": stirrup, "stirrup_limit": limit, "shear_use": 100.0 * stirrup / limit}
        uses.append(result["shear_use"])
    result = {"utilization": max(uses), **result}
    use = result["utilization"]
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn("fatigue", f"The largest fatigue use is {use:.4g} %.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Fatigue of a reinforced concrete section (GB/T 50010)",
        version="1.0.0",
        summary="Fatigue check of a rectangular foundation section under a changing moment and shear force: concrete stress, stress range of the bars and of the stirrups, to GB/T 50010, 6.7.",
        keywords=(
            "fatigue",
            "concrete fatigue",
            "stress range",
            "reinforcement fatigue",
            "machine foundation",
            "wind turbine foundation",
            "cyclic load",
            "疲劳验算",
            "疲劳应力幅",
            "疲劳应力比",
            "混凝土疲劳强度",
            "风机基础",
            "设备基础",
            "GB/T 50010",
        ),
        inputs=(
            Param("concrete", "Concrete grade.", kind="choice", choices=tuple(_MODULUS)),
            positive("width", "Width of the section.", "mm", "b"),
            positive("effective_depth", "Effective depth of the tension bars.", "mm", "h_0"),
            positive("steel_area", "Area of the tension bars, HRB400.", "mm**2", "A_s"),
            zero("compression_steel", "Area of the bars on the pressed side.", "mm**2", "A_s2", "left out"),
            positive(
                "compression_cover", "Distance from the pressed edge to the axis of these bars.", "mm", "a_s2", False
            ),
            positive("max_moment", "Largest moment in the fatigue load case, characteristic values.", "kN*m", "M_max"),
            not_negative("min_moment", "Smallest moment in this load case, in the same direction.", "kN*m", "M_min"),
            positive("max_shear", "Largest shear force in the fatigue load case.", "kN", "V_max", False),
            zero(
                "min_shear",
                "Smallest shear force in this load case.",
                "kN",
                "V_min",
                "the shear force goes back to zero",
            ),
            positive(
                "stirrup_area", "Area of all legs of the stirrups in one section, HRB400.", "mm**2", "A_sv", False
            ),
            positive("stirrup_spacing", "Spacing of the stirrups.", "mm", "s_v", False),
            Param(
                "splice",
                "Are the tension bars joined by flash butt welds?",
                kind="choice",
                choices=("none", "flash_weld"),
                default="none",
                default_reason="no welded joint in the section",
            ),
        ),
        outputs=(
            Output("utilization", "Largest use of all parts.", "percent", "η"),
            Output("concrete_use", "Use of the concrete in compression.", "percent", "η_c"),
            Output("steel_use", "Use of the tension bars.", "percent", "η_s"),
            Output("shear_use", "Use in shear.", "percent", "η_v"),
            Output("concrete_stress", "Largest stress at the pressed edge.", "MPa", "σ_c"),
            Output("concrete_limit", "Fatigue strength of the concrete in compression.", "MPa", "f_cf"),
            Output("steel_range", "Stress range of the tension bars.", "MPa", "Δσ_s"),
            Output("steel_limit", "Limit of the stress range.", "MPa", "Δf_y"),
            Output("steel_stress", "Largest stress of the tension bars.", "MPa", "σ_s"),
            Output("compression_depth", "Depth of the compression zone.", "mm", "x_0"),
            Output("shear_stress", "Shear stress at the neutral axis.", "MPa", "τ_f"),
            Output("tension_limit", "Fatigue strength of the concrete in tension.", "MPa", "f_tf"),
            Output("stirrup_range", "Stress range of the stirrups.", "MPa", "Δσ_v"),
            Output("stirrup_limit", "Limit of the stress range of the stirrups.", "MPa", "Δf_v"),
        ),
        formulas=(
            "b·x_0²/2 + α_E·A_s2·(x_0 − a_s2) = α_E·A_s·(h_0 − x_0), α_E = E_s/E_cf",
            "I_0 = b·x_0³/3 + α_E·A_s2·(x_0 − a_s2)² + α_E·A_s·(h_0 − x_0)²",
            "σ_c = M_max·x_0/I_0 ≤ f_cf = γ_ρ·f_c",
            "Δσ_s = α_E·(M_max − M_min)·(h_0 − x_0)/I_0 ≤ Δf_y",
            "τ_f = V_max/(b·z_0) ≤ 0.6·f_tf, z_0 = h_0 − x_0/3",
            "else Δσ_v = (ΔV − 0.1·η_V·f_tf·b·h_0)·s_v/(A_sv·z_0) ≤ Δf_v, η_V = ΔV/V_max",
        ),
        assumptions=(
            "Plane sections stay plane, the compressed concrete is elastic and the cracked concrete carries no tension.",
            "γ_ρ and the limits of the range follow the ratio of the smallest to the largest stress, here the ratio of the moments or shear forces.",
            "The lever arm z_0 leaves out the bars on the pressed side.",
        ),
        limitations=(
            SCOPE,
            "The moment must keep its direction. A moment that changes its sign needs both faces checked with equation 6.7.5.",
            "Only HRB400 bars have a limit in the standard; HRB500 and fine-grain bars need tests.",
            "The strengths are for about two million cycles of equal size. A foundation of a wind turbine with more cycles needs a check with the whole load spectrum.",
        ),
        sources=(
            gb50010(
                "4.1.6, 4.1.7, 4.2.6 and 6.7.1 to 6.7.9",
                "Fatigue strengths, modulus, stress ranges and section formulas.",
            ),
        ),
        related=(
            "mechanical/C-1403",
            "mechanical/C-1406",
            "mechanical/C-8001",
        ),
        formula=_formula,
    )
)

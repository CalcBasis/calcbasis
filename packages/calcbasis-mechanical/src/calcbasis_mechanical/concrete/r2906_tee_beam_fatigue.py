"""mechanical/R-2906 — Fatigue of a T- or I-section beam (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive, zero
from ..foundations.c1418_concrete_fatigue import _MODULUS, _PRESSED, _PULLED, _limit, _step
from ._beam import (
    CONCRETE,
    SCOPE,
    gb50010,
)

CALC_ID = "mechanical/R-2906"


def _formula(v, ctx):
    b, h0, area = v["width"], v["effective_depth"], v["steel_area"]
    wide, thick = v["flange_width"], v["flange_height"]
    top, near = v["compression_steel"], v["compression_cover"]
    high, low = v["max_moment"], v["min_moment"]
    if wide < b or thick >= h0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the flange must be wider than the web and thinner than the effective depth.",
            hint="Enter the whole width of the flange with the web in it.",
        )
    if low > high:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the smallest moment is above the largest.",
            hint="Swap max_moment and min_moment.",
        )
    if top > 0.0 and near is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: compression bars need compression_cover.",
            hint="It is the distance from the pressed edge to the axis of these bars.",
        )
    near = near or 0.0
    outer = v["outer_depth"] if v["outer_depth"] is not None else h0
    if outer < h0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: outer_depth must not be below effective_depth.",
            hint="It belongs to the layer of bars nearest to the tension edge.",
        )
    fc, ft, _ = CONCRETE[v["concrete"]]
    share = 2.0e5 / _MODULUS[v["concrete"]]

    def depth(width, rest, edge):
        first = share * (top + area) + rest * edge
        second = share * (top * near + area * h0) + rest * edge**2 / 2.0
        return (math.sqrt(first**2 + 2.0 * width * second) - first) / width

    x = depth(wide, 0.0, 0.0)
    if x > thick:
        x = depth(b, wide - b, thick)
    inertia = (wide * x**3 - (wide - b) * max(x - thick, 0.0) ** 3) / 3.0
    inertia += share * (top * (x - near) ** 2 + area * (h0 - x) ** 2)
    ratio = low / high
    press = high * 1e6 * x / inertia
    concrete_limit = _step(ratio, _PRESSED) * fc
    steel = share * high * 1e6 * (outer - x) / inertia
    span = steel * (1.0 - ratio)
    steel_limit = (0.8 if v["splice"] == "flash_weld" else 1.0) * _limit(ratio)
    arm = inertia / (share * area * (h0 - x))
    uses = [100.0 * press / concrete_limit, 100.0 * span / steel_limit]
    result = {
        "compression_depth": x,
        "inertia": inertia,
        "concrete_stress": press,
        "concrete_limit": concrete_limit,
        "steel_stress": steel,
        "steel_range": span,
        "steel_limit": steel_limit,
        "concrete_use": uses[0],
        "steel_use": uses[1],
        "lever_arm": arm,
    }
    if v["max_shear"] is not None:
        shear, least = v["max_shear"], v["min_shear"]
        if least > shear:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the smallest shear force is above the largest.",
                hint="Swap max_shear and min_shear.",
            )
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
                    hint="A wider web can do without stirrups.",
                )
            change = shear - least
            part = max(change * 1000.0 - 0.1 * change / shear * tension * b * h0, 0.0)
            stirrup = part * v["stirrup_spacing"] / (v["stirrup_area"] * arm)
            limit = _limit(least / shear)
            result |= {"stirrup_range": stirrup, "stirrup_limit": limit, "shear_use": 100.0 * stirrup / limit}
        uses.append(result["shear_use"])
    use = max(uses)
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn("fatigue", f"The largest fatigue use is {use:.4g} %.")
    return {"utilization": use, **result}


register(
    Calculation(
        id=CALC_ID,
        name="Fatigue of a T- or I-section beam (GB/T 50010)",
        version="1.0.0",
        summary="Fatigue check of a reinforced concrete beam with a flange, such as a crane beam: concrete stress, stress range of the bars and of the stirrups, to GB/T 50010, 6.7.",
        keywords=(
            "fatigue",
            "T-beam fatigue",
            "crane beam",
            "stress range",
            "cyclic load",
            "reinforcement fatigue",
            "GB/T 50010",
            "疲劳验算",
            "T形截面疲劳",
            "吊车梁疲劳",
            "疲劳应力幅",
            "换算截面惯性矩",
        ),
        inputs=(
            Param(
                "concrete", "Concrete grade.", kind="choice", choices=("C30", "C35", "C40", "C45", "C50", "C55", "C60")
            ),
            positive("width", "Width of the web.", "mm", "b"),
            positive("flange_width", "Width of the pressed flange that counts (R-1409).", "mm", "b'_f"),
            positive("flange_height", "Thickness of the pressed flange.", "mm", "h'_f"),
            positive("effective_depth", "Depth from the pressed edge to the centre of the tension bars.", "mm", "h_0"),
            positive(
                "outer_depth", "Depth to the outermost layer of bars. Leave out for one layer.", "mm", "h_0i", False
            ),
            positive("steel_area", "Area of the tension bars, HRB400.", "mm**2", "A_s"),
            zero("compression_steel", "Area of the bars on the pressed side.", "mm**2", "A'_s", "left out"),
            positive(
                "compression_cover", "Distance from the pressed edge to the axis of these bars.", "mm", "a'_s", False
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
            positive("stirrup_spacing", "Spacing of the stirrups.", "mm", "s", False),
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
            Output("utilization", "Largest of the uses below.", "percent", "η"),
            Output("compression_depth", "Depth of the pressed zone.", "mm", "x_0"),
            Output("inertia", "Second moment of area of the cracked section, in concrete.", "mm**4", "I_0"),
            Output("concrete_stress", "Largest concrete stress.", "MPa", "σ_cc"),
            Output("concrete_limit", "Fatigue strength of the concrete.", "MPa", "f_cf"),
            Output("steel_stress", "Largest stress of the outer bars.", "MPa", "σ_s"),
            Output("steel_range", "Stress range of the outer bars.", "MPa", "Δσ_s"),
            Output("steel_limit", "Allowed stress range of the bars.", "MPa", "Δf_y"),
            Output("concrete_use", "Use of the concrete.", "percent", "η_c"),
            Output("steel_use", "Use of the bars.", "percent", "η_s"),
            Output("lever_arm", "Distance between the push and the pull.", "mm", "z_0"),
            Output("shear_stress", "Shear stress at the neutral axis.", "MPa", "τ"),
            Output("tension_limit", "Fatigue strength of the concrete in tension.", "MPa", "f_tf"),
            Output("stirrup_range", "Stress range of the stirrups.", "MPa", "Δσ_sv"),
            Output("stirrup_limit", "Allowed stress range of the stirrups.", "MPa", "Δf_yv"),
            Output("shear_use", "Use in shear.", "percent", "η_v"),
        ),
        formulas=(
            "α_E = E_s/E_cf, with the fatigue modulus of Table 4.1.7",
            "b'_f·x_0²/2 - (b'_f - b)·(x_0 - h'_f)²/2 + α_E·A'_s·(x_0 - a'_s) = α_E·A_s·(h_0 - x_0)",
            "I_0 = b'_f·x_0³/3 - (b'_f - b)·(x_0 - h'_f)³/3 + α_E·A'_s·(x_0 - a'_s)² + α_E·A_s·(h_0 - x_0)²; without the terms in x_0 - h'_f if x_0 ≤ h'_f",
            "σ_cc = M_max·x_0/I_0 ≤ f_cf",
            "Δσ_s = α_E·(M_max - M_min)·(h_0i - x_0)/I_0 ≤ Δf_y",
            "z_0 = I_0/(α_E·A_s·(h_0 - x_0)), τ = V_max/(b·z_0)",
            "Δσ_sv = (ΔV - 0.1·η_V·f_tf·b·h_0)·s/(A_sv·z_0), ΔV = V_max - V_min, η_V = ΔV/V_max, needed only if τ > 0.6·f_tf",
        ),
        assumptions=(
            "Plane sections stay plane, and concrete carries no tension.",
            "Bars and stirrups are HRB400.",
        ),
        limitations=(
            SCOPE,
            "The moment must keep its direction. If it changes, check each side of the beam.",
            "Use characteristic loads. Crane loads take the dynamic factor (6.7.2).",
            "A flange on the tension side does not count. Prestressed beams follow 6.7.10 and 6.7.11.",
            "C-1418 does the same for a rectangle.",
        ),
        sources=(
            gb50010("6.7.4 to 6.7.9", "Stresses and stress ranges."),
            gb50010("4.1.6, 4.1.7, 4.2.6", "Fatigue strengths and the fatigue modulus."),
        ),
        related=(
            "mechanical/C-1418",
            "mechanical/R-2001",
            "mechanical/R-1409",
        ),
        formula=_formula,
    )
)

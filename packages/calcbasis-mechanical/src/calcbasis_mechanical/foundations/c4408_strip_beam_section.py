"""mechanical/C-4408 — Flange and beam shear of a strip footing (GB 50007)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._concrete import CONCRETE, STEEL, above_c50, gb50010, weak_concrete
from ._concrete import SCOPE_CONCRETE as SCOPE
from ._gb import gb50007, positive, shear_depth_factor

CALC_ID = "mechanical/C-4408"

_SPACING = ((300.0, 150.0, 200.0), (500.0, 200.0, 300.0), (800.0, 250.0, 350.0), (math.inf, 300.0, 400.0))


def _formula(v, ctx):
    fc, ft, _ = CONCRETE[v["concrete"]]
    fy, fyv = STEEL[v["flange_steel"]][1], min(STEEL[v["stirrup_steel"]][1], 360.0)
    whole, b, h, h0 = v["footing_width"] * 1000.0, v["beam_width"], v["beam_height"], v["beam_depth"]
    hf, hf0 = v["flange_height"], v["flange_depth"]
    if b >= whole or h0 >= h or hf0 >= hf or hf > h:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the beam must be narrower than the footing, and every effective depth less than its height.",
            hint="footing_width is in m, the other sizes in mm unless you give other units.",
        )
    out = (whole - b) / 2000.0
    p = v["net_pressure"]
    moment, force = p * out**2 / 2.0, p * out
    strength = 0.7 * shear_depth_factor(hf0) * ft * hf0
    by_moment = moment * 1e6 / (0.9 * fy * hf0)
    least = 0.0015 * 1000.0 * hf
    web = max(h0 - hf, 0.0) / b
    limit = (0.25 - 0.05 * min(max(web - 4.0, 0.0), 2.0) / 2.0) * above_c50(v["concrete"], 1.0, 0.8) * fc * b * h0
    shear, plain = v["beam_shear"] * 1000.0, 0.7 * ft * b * h0
    high = shear > plain * (1.0 + 1e-9)
    needed = max((shear - plain) / (fyv * h0), 0.24 * ft / fyv * b) if high else 0.0
    largest = next(row for row in _SPACING if h <= row[0])[1 if high else 2]
    result = {
        "flange_utilization": 100.0 * force / strength,
        "flange_steel_area": max(by_moment, least),
        "flange_moment": moment,
        "flange_shear": force,
        "flange_strength": strength,
        "steel_by_moment": by_moment,
        "minimum_steel": least,
        "section_utilization": 100.0 * shear / limit,
        "concrete_shear": plain / 1000.0,
        "needed_stirrups": needed,
        "largest_spacing": largest,
    }
    if force > strength * (1.0 + 1e-9):
        ctx.warn("flange_too_thin", "The flange fails in shear at the beam. Make it thicker.")
    if hf < 200.0:
        ctx.warn("flange_below_200", "GB 50007, 8.3.1, asks for a flange of at least 200 mm.")
    if shear > limit * (1.0 + 1e-9):
        ctx.warn("beam_too_small", "The beam is too small for this shear, however many stirrups it gets.")
    given = [v[n] for n in ("stirrup_diameter", "stirrup_legs", "stirrup_spacing")]
    if any(x is not None for x in given):
        if any(x is None for x in given):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: give diameter, legs and spacing of the stirrups together.",
                hint="Leave all three out to get the needed area.",
            )
        size, legs, spacing = given
        ratio = legs * math.pi * size**2 / 4.0 / spacing
        capacity = min(plain + fyv * ratio * h0, limit)
        result.update(given_stirrups=ratio, beam_capacity=capacity / 1000.0, beam_utilization=100.0 * shear / capacity)
        if shear > capacity * (1.0 + 1e-9) or ratio < needed * (1.0 - 1e-9):
            ctx.warn("more_stirrups", f"The stirrups give {ratio:.4g} mm²/mm; {needed:.4g} mm²/mm are needed.")
        if spacing > largest * (1.0 + 1e-9):
            ctx.warn("stirrups_too_far", f"The stirrups may be at most {largest:g} mm apart.")
        if size < (8.0 if h > 800.0 else 6.0):
            ctx.warn("thin_stirrups", "Stirrups need at least 6 mm, and 8 mm in beams above 800 mm.")
    weak_concrete(v["concrete"], v["flange_steel"], ctx)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Flange and beam shear of a strip footing (GB 50007)",
        version="1.0.0",
        summary="Bending and shear of the flange of a strip footing beam, and the stirrups of the beam at the column face, to GB 50007 and GB/T 50010.",
        keywords=(
            "strip footing flange",
            "foundation beam shear",
            "stirrups",
            "inverted T beam",
            "条形基础翼板",
            "基础梁受剪",
            "箍筋",
            "翼板配筋",
            "GB 50007",
        ),
        inputs=(
            positive(
                "net_pressure",
                "Largest soil pressure with load factors, less the weight of the footing and of the soil on it.",
                "kPa",
                "p_j",
            ),
            positive("beam_shear", "Shear of the beam at the column face, with load factors.", "kN", "V"),
            positive("footing_width", "Width of the strip footing.", "m", "b_f"),
            positive("beam_width", "Width of the beam.", "mm", "b"),
            positive("beam_height", "Height of the beam, with the flange.", "mm", "h"),
            positive("beam_depth", "Effective depth of the beam.", "mm", "h_0"),
            positive("flange_height", "Thickness of the flange at the beam.", "mm", "h_f"),
            positive("flange_depth", "Effective depth of the flange at the beam.", "mm", "h_f0"),
            Param("concrete", "Strength grade of the concrete.", kind="choice", choices=tuple(CONCRETE)),
            Param(
                "flange_steel",
                "Grade of the bars across the flange.",
                kind="choice",
                choices=tuple(STEEL),
                default="HRB400",
                default_reason="the usual grade",
            ),
            Param(
                "stirrup_steel",
                "Grade of the stirrups. HRB500 counts with 360 MPa.",
                kind="choice",
                choices=tuple(STEEL),
                default="HRB400",
                default_reason="the usual grade",
            ),
            positive("stirrup_diameter", "Diameter of the stirrups.", "mm", "d_v", False),
            positive("stirrup_legs", "Number of vertical legs in one section.", "1", "n", False),
            positive("stirrup_spacing", "Spacing of the stirrups.", "mm", "s", False),
        ),
        outputs=(
            Output("flange_utilization", "Shear of the flange over its strength.", "percent", "η_f"),
            Output("flange_steel_area", "Bars across the flange, per metre.", "mm**2", "A_s"),
            Output("flange_moment", "Moment of the flange at the beam, per metre.", "kN*m", "M_f"),
            Output("flange_shear", "Shear of the flange at the beam, per metre.", "kN", "V_f"),
            Output("flange_strength", "Shear that the flange carries, per metre.", "kN", "V_fu"),
            Output("steel_by_moment", "Bars that the moment needs, per metre.", "mm**2", "A_m"),
            Output("minimum_steel", "Smallest bars, per metre.", "mm**2", "A_min"),
            Output("section_utilization", "Shear of the beam over the limit of its section.", "percent", "η_b"),
            Output("concrete_shear", "Shear that the beam carries without stirrups.", "kN", "V_c"),
            Output("needed_stirrups", "Area of all legs over the spacing that the shear needs.", "mm", "a_v"),
            Output("largest_spacing", "Largest spacing of the stirrups.", "mm", "s_max"),
            Output("given_stirrups", "Area of all legs over the spacing, as given.", "mm", "a_vg"),
            Output("beam_capacity", "Shear that the beam carries with the given stirrups.", "kN", "V_u"),
            Output("beam_utilization", "Shear over this capacity.", "percent", "η_v"),
        ),
        formulas=(
            "l_f = (b_f − b)/2, M_f = p_j·l_f²/2, V_f = p_j·l_f",
            "V_fu = 0.7·β_hs·f_t·h_f0, β_hs = (800/h_f0)^(1/4), h_f0 from 800 to 2000 mm",
            "A_m = M_f/(0.9·f_y·h_f0), A_min = 0.0015·h_f, A_s = max(A_m, A_min)",
            "η_b = V/(k_w·β_c·f_c·b·h_0), k_w = 0.25 for (h_0 − h_f)/b ≤ 4, 0.2 from 6",
            "V_c = 0.7·f_t·b·h_0",
            "V > V_c: a_v = max((V − V_c)/(f_yv·h_0), 0.24·f_t·b/f_yv)",
            "V_u = V_c + f_yv·a_vg·h_0, η_v = V/V_u",
        ),
        assumptions=(
            "The pressure is even across the footing.",
            "The flange is a cantilever from the face of the beam.",
            "The stirrups stand upright.",
        ),
        limitations=(
            SCOPE,
            "The main bars of the beam follow from its moments, see mechanical/C-4404, C-4405 and C-1403. At least a third of the bottom bars must run through, and all top bars (8.3.1).",
            "Twist of the beam needs its own check.",
            "If the beam concrete is weaker than the column, check the local pressure with mechanical/C-1408.",
        ),
        sources=(
            gb50007("8.2.1, 8.2.9, 8.2.12, 8.3.1 and 8.3.2", "Flange and beam of strip footings."),
            gb50010("6.3.1, 6.3.4 and 9.2.9", "Shear and stirrups of beams."),
        ),
        related=(
            "mechanical/C-4404",
            "mechanical/C-4405",
            "mechanical/C-4005",
            "mechanical/C-1403",
        ),
        formula=_formula,
    )
)

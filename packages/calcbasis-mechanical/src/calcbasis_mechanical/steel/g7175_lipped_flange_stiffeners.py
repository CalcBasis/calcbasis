"""mechanical/G-7175 — lipped flange with intermediate stiffeners, effective width, AISI S100-16 appendix 1, 1.4.2."""

from __future__ import annotations

from math import radians, sin, sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aisi_s100 import E_STEEL, s100
from .g7117_aisi_effective_width import reduction
from .g7158_intermediate_stiffener_width import stiffened_width

CALC_ID = "mechanical/G-7175"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    width, t, f = v["flat_width"], v["thickness"], v["stress"]
    lip, overall = v["lip_flat_width"], v["lip_overall_width"]
    if overall < lip:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: lip_overall_width is below lip_flat_width. No result is returned.",
            hint="The overall width includes the corner.",
        )
    rho_lip, _ = reduction(lip, t, 0.43, f)
    inertia = lip**3 * t * sin(radians(v["lip_angle"])) ** 2 / 12.0
    x = width / t / (1.28 * sqrt(E_STEEL / f))
    plate = stiffened_width(v, CALC_ID, cap=1.0)
    out = {"lip_inertia": inertia / 1e4, "width_to_thickness": width / t}
    if x <= 0.328:
        return out | {
            "effective_width": v["gross_area"] / t,
            "effective_area": v["gross_area"],
            "effective_lip": rho_lip * lip,
            "governing_rule": 0.0,
            "adequate_inertia": 0.0,
            "inertia_ratio": 1.0,
        }
    adequate = t**4 * min(399.0 * (x - 0.328) ** 3, 115.0 * x + 5.0)
    ratio = min(inertia / adequate, 1.0)
    limit = 90.0 if ratio >= 1.0 else 60.0
    if width / t > limit:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: b_o/t = {width / t:.0f} is above {limit:g}, the limit for this lip. No result is returned.",
            hint="Use a longer lip or a narrower flange. The Direct Strength Method goes to 160.",
        )
    if overall / width > 0.8:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: D/b_o = {overall / width:.2f} is above 0.8, the end of table 1.3-1. No result is returned.",
            hint="Use a shorter lip.",
        )
    exponent = max(0.582 - x / 4.0, 1.0 / 3.0)
    factor = 3.57 if overall / width <= 0.25 else 4.82 - 5.0 * overall / width
    k_lip = min(factor * ratio**exponent + 0.43, 4.0)
    out |= {
        "effective_lip": rho_lip * lip * ratio,
        "adequate_inertia": adequate / 1e4,
        "inertia_ratio": ratio,
        "lip_coefficient": k_lip,
    }
    if k_lip < 4.0:
        rho, slenderness = reduction(width, t, k_lip, f)
        ctx.warn(
            "stiffener_ignored",
            "The lip gives a coefficient below 4, so the standard ignores the intermediate stiffeners.",
        )
        return out | {
            "effective_width": rho * width,
            "effective_area": rho * width * t,
            "governing_rule": 1.0,
            "reduction": rho,
            "slenderness": slenderness,
            "buckling_coefficient": k_lip,
            "web_side_part": rho * width * (1.0 - ratio / 2.0),
            "lip_side_part": rho * width * ratio / 2.0,
        }
    keep = ("effective_width", "effective_area", "reduction", "slenderness", "buckling_coefficient")
    return out | {name: plate[name] for name in keep} | {"governing_rule": 1.0 + plate["governing_mode"]}


register(
    Calculation(
        id=CALC_ID,
        name="Effective width of a lipped flange with intermediate stiffeners (AISI S100)",
        version="1.0.0",
        summary=(
            "Effective width of a uniformly compressed flange with a lip on one edge and one or two intermediate stiffeners, "
            "as in wide C- and Z-sections: when the stiffeners count, and which buckling mode governs."
        ),
        keywords=(
            "edge-stiffened element with intermediate stiffener effective width",
            "lipped flange with intermediate stiffener",
            "AISI S100 1.4.2",
            "C-section wide flange stiffener ignored k less than 4",
            "卷边翼缘 中间加劲肋 有效宽度",
            "带中间加劲肋的卷边槽钢 翼缘 AISI S100",
            "边缘加劲板件 加劲肋 屈曲系数 美标",
        ),
        inputs=(
            Param(
                "flat_width",
                "Total flat width of the flange with its stiffeners, without the corners.",
                unit="mm",
                symbol="b_o",
                **_POS,
            ),
            Param("largest_sub_width", "Largest flat width beside a stiffener.", unit="mm", symbol="b_p", **_POS),
            Param("thickness", "Thickness.", unit="mm", symbol="t", **_POS),
            Param("gross_area", "Gross area of the flange with its stiffeners.", unit="mm^2", symbol="A_g", **_POS),
            Param("adjoining_width", "Width of the web.", unit="mm", symbol="h", **_POS),
            Param("stress", "Uniform compressive stress in the flange.", unit="MPa", symbol="f", **_POS),
            Param("lip_flat_width", "Flat width of the lip.", unit="mm", symbol="d", **_POS),
            Param("lip_overall_width", "Overall width of the lip with its corner.", unit="mm", symbol="D", **_POS),
            Param(
                "lip_angle",
                "Angle between the lip and the flange.",
                unit="deg",
                symbol="θ",
                default=90.0,
                default_reason="A lip at a right angle.",
                hard_min=40.0,
                hard_max=140.0,
            ),
            Param(
                "stiffeners",
                "Intermediate stiffeners, one row each.",
                kind="table",
                min_rows=1,
                max_rows=2,
                fields=(
                    Param("position", "Distance from the edge of the flange.", unit="mm", symbol="c", **_POS),
                    Param("area", "Area of the stiffener.", unit="mm^2", symbol="A_s", **_POS),
                    Param(
                        "inertia",
                        "Moment of inertia about the plane of the flat parts.",
                        unit="mm^4",
                        symbol="I_sp",
                        **_POS,
                    ),
                ),
            ),
            Param(
                "brace_spacing",
                "Distance between supports that keep the whole flange from buckling. Left out: none.",
                unit="mm",
                symbol="L_br",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("effective_width", "Effective width of the flange.", "mm", "b_e"),
            Output("effective_area", "Effective area of the flange.", "mm^2", "A_e"),
            Output("effective_lip", "Effective width of the lip.", "mm", "d_s"),
            Output(
                "governing_rule",
                "0 = fully effective, 1 = stiffeners ignored, 2 = local beside the stiffeners, 3 = whole flange.",
                "1",
            ),
            Output("web_side_part", "Effective part at the web, when the stiffeners are ignored.", "mm", "b_2"),
            Output("lip_side_part", "Effective part at the lip, when the stiffeners are ignored.", "mm", "b_1"),
            Output("reduction", "Reduction factor.", "1", "ρ", intermediate=True),
            Output("slenderness", "Slenderness.", "1", "λ", intermediate=True),
            Output("buckling_coefficient", "Plate buckling coefficient used.", "1", "k", intermediate=True),
            Output("lip_coefficient", "Coefficient that the lip allows.", "1", "k_l", intermediate=True),
            Output("lip_inertia", "Moment of inertia of the lip.", "cm^4", "I_s", intermediate=True),
            Output("adequate_inertia", "Adequate moment of inertia of the lip.", "cm^4", "I_a", intermediate=True),
            Output("inertia_ratio", "Lip inertia over the adequate value, up to 1.", "1", "R_I", intermediate=True),
            Output("width_to_thickness", "Flat width over thickness.", "1", "b_o/t", intermediate=True),
        ),
        formulas=(
            "b_o/t ≤ 0.328·S: fully effective, S = 1.28·√(E/f)",
            "k_l = c_D·R_I^n + 0.43 ≤ 4, n = 0.582 − (b_o/t)/(4·S) ≥ 1/3",
            "c_D = 3.57 (D/b_o ≤ 0.25), 4.82 − 5·D/b_o (up to 0.8)",
            "R_I = I_s/I_a ≤ 1, I_s = d³·t·sin²θ/12",
            "I_a = 399·t⁴·[(b_o/t)/S − 0.328]³ ≤ t⁴·[115·(b_o/t)/S + 5]",
            "k_l < 4: b_e = ρ·b_o with k = k_l, b_1 = b_e·R_I/2, b_2 = b_e − b_1",
            "k_l = 4: b_e = ρ·A_g/t with k = min(R_w·k_d, k_loc), R_w ≤ 1",
            "k_loc = 4·(b_o/b_p)², R_w = (11 − b_o/h)/5 ≥ 0.5",
            "k_d as in mechanical/G-7158, ρ = (1 − 0.22/λ)/λ ≤ 1, λ = √(f/F_cr)",
            "F_cr = k·π²·E/(12·(1 − 0.3²))·(t/b_o)²",
            "d_s = ρ_l·d·R_I, with ρ_l of the lip for k = 0.43",
        ),
        assumptions=(
            "The flange is uniformly compressed and joins the web on its other edge.",
            "The lip counts as an evenly compressed free edge with k = 0.43, a little on the safe side.",
            "For deflections, enter the stress under service load instead of the stress at the strength.",
        ),
        limitations=(
            "Simple lips only, and at most two intermediate stiffeners (table B4.1-1).",
            "b_o/t up to 90, or 60 when the lip is smaller than adequate.",
            "Without a lip, or with webs on both edges, use mechanical/G-7117 or mechanical/G-7158.",
        ),
        sources=(s100("appendix 1, 1.3, 1.4.1.2 and 1.4.2, table B4.1-1"),),
        related=("mechanical/G-7117", "mechanical/G-7158", "mechanical/G-7176"),
        formula=_formula,
    )
)

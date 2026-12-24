"""mechanical/A-5208 — webs of built-up girders (IS 8147:1976)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, Param, register

from ._en1999 import EPS, bad, choice, load, need, positive
from ._is8147 import IS_NOTE, MODULUS, is8147, shear_buckling

CALC_ID = "mechanical/A-5208"


def _exponent(ratio):
    """Exponent n of figure 13, given at stress ratios 1, 0 and -1; straight lines between them."""
    return 1.41 - 0.41 * ratio if ratio >= 0.0 else 1.41 - 0.59 * ratio


def _formula(v, ctx):
    ratio = v["clear_depth"] / v["thickness"]
    largest = v["shear_permissible"]
    first, second = 590.0 / sqrt(largest), 1100.0 / sqrt(largest)
    needed = "none" if ratio <= first * (1.0 + EPS) else "upright" if ratio <= second * (1.0 + EPS) else "both"
    out = {"web_ratio": ratio, "limit_first": first, "limit_second": second}
    order = ("none", "upright", "both")
    if order.index(v["stiffeners"]) < order.index(needed):
        words = "upright stiffeners" if needed == "upright" else "upright and lengthwise stiffeners"
        ctx.warn("stiffeners", f"The code asks for {words} at this web depth over thickness.")
    if v["stiffeners"] == "none":
        shear = min(0.85 * largest, shear_buckling(v["clear_depth"], v["thickness"], None, MODULUS.default))
        if v["shear_average_permissible"] is not None:
            raise bad("Figure 14 is for stiffened webs.", "Leave out shear_average_permissible.")
    else:
        shear = min(0.85 * largest, need(v, "shear_average_permissible", "A web with stiffeners"))
        out["least_flange_inertia"] = 0.00035 * need(v, "spacing", "A web with stiffeners") * v["thickness"] ** 3
    out["allowable_shear"] = shear
    n = _exponent(v["stress_ratio"])
    parts = v["compression_stress"] / v["compression_permissible"], v["shear_stress"] / shear
    out |= {"exponent": n, "bending_use": parts[0], "shear_use": parts[1], "utilization": parts[0] ** n + parts[1] ** 2}
    if out["utilization"] > 1.0 + EPS:
        ctx.warn("limit_exceeded", "The web does not pass the check.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Webs of built-up aluminium girders (IS 8147)",
        version="1.0.0",
        summary=(
            "Need for upright and lengthwise stiffeners and check of the web of a built-up aluminium girder "
            "under bending, axial force and shear, by IS 8147."
        ),
        keywords=(
            "IS 8147 plate girder web stiffeners C1 C2",
            "built-up aluminium beam web stress",
            "aluminium girder web d/t limit stiffeners",
            "铝合金 印标 组合梁 腹板 加劲",
            "铝合金 IS 8147 板梁 腹板应力",
        ),
        inputs=(
            positive("clear_depth", "Clear depth of the web between fillets or toes of the flange angles.", "mm", "d"),
            positive("thickness", "Thickness of the web.", "mm", "t"),
            choice(
                "stiffeners",
                "Stiffeners of the web: none, upright, or both upright and lengthwise.",
                "none",
                "upright",
                "both",
            ),
            positive("spacing", "Spacing of the upright stiffeners.", "mm", "b", required=False),
            positive("shear_permissible", "Permissible largest shear stress of the alloy (A-1113).", "MPa", "p_q"),
            positive(
                "shear_average_permissible",
                (
                    "For a web with stiffeners: permissible average shear stress of this panel, read from figure 14 "
                    "of the code."
                ),
                "MPa",
                "p_14",
                required=False,
            ),
            load("shear_stress", "Average shear stress: force over overall depth times web thickness.", "MPa", "f_q"),
            load(
                "compression_stress",
                "Largest compressive stress in the panel from bending and axial load.",
                "MPa",
                "f_1",
            ),
            Param(
                "stress_ratio",
                "Stress at the other edge of the panel over this stress; negative for tension.",
                unit="1",
                symbol="f_2/f_1",
                hard_min=-1.0,
                hard_max=1.0,
            ),
            positive(
                "compression_permissible",
                (
                    "Permissible compressive stress of the panel: figure 11 for pure bending; otherwise the smaller "
                    "of k_b·t²/d² (figure 12, see A-4303) and the value for the flange."
                ),
                "MPa",
                "p_1",
            ),
        ),
        outputs=(
            Output("utilization", "Result of the check; at most 1.", "1", "U"),
            Output("web_ratio", "Web depth over thickness.", "1", "d/t"),
            Output("limit_first", "Above this ratio upright stiffeners are needed.", "1", "C_1"),
            Output("limit_second", "Above this ratio a lengthwise stiffener is needed too.", "1", "C_2"),
            Output("allowable_shear", "Permissible average shear stress.", "MPa", "p_q,av"),
            Output("bending_use", "Compressive stress over its permissible value.", "1", "U_1"),
            Output("shear_use", "Shear stress over its permissible value.", "1", "U_q"),
            Output("exponent", "Exponent for the compression part.", "1", "n"),
            Output(
                "least_flange_inertia",
                (
                    "Least second moment of area of the compression flange about the axis normal to the web, for "
                    "the stresses of stiffened webs."
                ),
                "mm**4",
                "I_f,min",
            ),
        ),
        formulas=(
            "C_1 = 590/√p_q, C_2 = 1100/√p_q",
            "d/t ≤ C_1: no stiffeners; ≤ C_2: upright; above: upright and lengthwise",
            ("no stiffeners: p_q,av = min(0.85·p_q, 5.35·π²·E/(12·(1 − 0.33²))·(t/d)²), E = 68900 N/mm²"),
            "with stiffeners: p_q,av = min(0.85·p_q, p_14)",
            "n = 1.0 for f_2/f_1 = 1, 1.41 for 0, 2.0 for −1; straight lines between",
            "U = (f_1/p_1)ⁿ + (f_q/p_q,av)²",
            "I_f,min = 0.00035·b·t³",
        ),
        assumptions=(
            "Stresses are elastic and come from working loads without load factors.",
            (
                "Flanges and stiffeners give the web no restraint against twisting; the code allows better "
                "methods that count it."
            ),
        ),
        limitations=(
            IS_NOTE,
            "The stiffeners must meet the rules of A-5304.",
            ("With a lengthwise stiffener check the panel above and the panel below it, each with its own stresses."),
            ("The code gives the values of figures 11 and 14 only as curves, so you must read them yourself."),
        ),
        sources=(is8147("8.3.3.2, 8.3.7 and table 9", "Webs of built-up beams."),),
        related=(
            "mechanical/A-5304",
            "mechanical/A-4303",
            "mechanical/A-3407",
            "mechanical/A-5201",
        ),
        formula=_formula,
    )
)

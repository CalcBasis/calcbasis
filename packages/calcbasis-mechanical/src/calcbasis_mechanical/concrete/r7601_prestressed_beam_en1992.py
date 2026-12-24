"""mechanical/R-7601 — Prestressed beam in bending and shear (EN 1992-1-1)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive, zero
from ._abroad import (
    ALPHA_CC,
    CYLINDER,
    ES,
    SCOPE_EN,
    TEE_WIDTHS,
    block,
    check_range,
    en1992,
    en_shear,
    en_tension,
)

CALC_ID = "mechanical/R-7601"


def _formula(v, ctx):
    f, d, ep = v["concrete_strength"], v["tendon_depth"], v["tendon_modulus"]
    has_bars = v["bar_area"] > 0.0
    if has_bars and (v["bar_depth"] is None or v["yield_strength"] is None):
        raise CalcError(
            "missing_input", f"{CALC_ID}: bars need bar_depth and yield_strength.", hint="Or leave bar_area out."
        )
    fyk = v["yield_strength"] or 500.0
    check_range("en1992", f, fyk, CALC_ID)
    rules = block("en1992", f, fyk, v["long_term_factor"])
    web, wide, thick = v["width"], v["flange_width"], v["flange_thickness"]
    if (wide is None) != (thick is None):
        raise CalcError(
            "missing_input", f"{CALC_ID}: a flange needs flange_width and flange_thickness.", hint="Enter both or none."
        )
    if wide is None:
        wide, thick = web, 0.0
    if wide < web:
        raise CalcError("invalid_value", f"{CALC_ID}: the flange is narrower than the web.", hint="Check flange_width.")
    fpd = v["proof_strength"] / 1.15
    held = v["effective_stress"]
    if held > v["proof_strength"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_stress is above proof_strength.",
            hint="Take off all losses (mechanical/R-7008).",
        )
    ds = v["bar_depth"] if has_bars else d
    fyd = fyk / 1.15
    bonded = v["bond"] == "bonded"

    def stresses(x):
        tendon = min(held + ep * rules.strain * max(d - x, 0.0) / x, fpd) if bonded else min(held + 100.0, fpd)
        bar = max(min(ES * rules.strain * (ds - x) / x, fyd), -fyd) if has_bars else 0.0
        return tendon, bar

    def push(x):
        deep = rules.depth * x
        flange = (wide - web) * min(deep, thick)
        return rules.stress * (web * deep + flange), rules.stress * (
            web * deep * deep / 2.0 + flange * min(deep, thick) / 2.0
        )

    low, high = 1e-6 * d, max(d, ds) / rules.depth
    for _ in range(200):
        x = (low + high) / 2.0
        tendon, bar = stresses(x)
        if push(x)[0] < tendon * v["tendon_area"] + bar * v["bar_area"]:
            low = x
        else:
            high = x
    if x >= min(d, ds):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the whole depth to the steel is pressed.",
            hint="Use less steel or a larger section.",
        )
    tendon, bar = stresses(x)
    pull = tendon * v["tendon_area"] * d + bar * v["bar_area"] * ds
    moment = (pull - push(x)[1]) / 1e6
    if bonded and tendon < fpd * (1.0 - 1e-6):
        ctx.warn(
            "tendon_below_design_strength",
            "The tendons do not reach their design strength before the concrete fails. The beam breaks with little warning.",
        )
    # shear without links
    reach = (v["tendon_area"] * d + v["bar_area"] * ds) / (v["tendon_area"] + v["bar_area"])
    area = v["concrete_area"]
    push_stress = held * v["tendon_area"] / area
    fcd = v["long_term_factor"] * f / 1.5
    if push_stress > 0.6 * f:
        ctx.warn("concrete_stress_high", "The mean compression from the prestress is above 0.6·f_ck.")
    counted = min(push_stress, 0.2 * fcd)
    ratio = (v["bar_area"] + (v["tendon_area"] if bonded else 0.0)) / (web * reach)
    cracked = (en_shear(f, 100.0 * ratio, reach) + 0.15 * counted) * web * reach / 1000.0
    result = {
        "moment_strength": moment,
        "pressed_depth": x,
        "tendon_stress": tendon,
        "mean_compression": push_stress,
        "shear_cracked": cracked,
        "steel_ratio": 100.0 * ratio,
    }
    if has_bars:
        result["bar_stress"] = bar
    if (v["second_moment"] is None) != (v["first_moment"] is None):
        raise CalcError(
            "missing_input", f"{CALC_ID}: second_moment and first_moment belong together.", hint="Enter both or none."
        )
    if v["second_moment"] is not None:
        pull_strength = en_tension(f)
        result["shear_uncracked"] = (
            v["second_moment"]
            * web
            / v["first_moment"]
            * math.sqrt(pull_strength**2 + v["transfer_share"] * push_stress * pull_strength)
            / 1000.0
        )
    if v["moment"] is not None:
        result["moment_utilization"] = 100.0 * v["moment"] / moment
        if v["moment"] > moment * (1.0 + 1e-9):
            ctx.warn("overloaded", "The moment is above the bending strength.")
    if v["shear"] is not None:
        result["shear_utilization"] = 100.0 * v["shear"] / cracked
        if v["shear"] > cracked * (1.0 + 1e-9):
            ctx.warn(
                "links_needed",
                "The shear force is above the strength of the cracked section without links. Calculate links, or show that the section stays uncracked.",
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Prestressed beam in bending and shear (EN 1992-1-1)",
        version="1.0.0",
        summary="Bending strength of a rectangular or T-section with tendons and bars, and its shear strength without links, to EN 1992-1-1, 5.10.8, 6.1 and 6.2.2.",
        keywords=(
            "prestressed beam",
            "bending strength",
            "shear strength",
            "bonded tendons",
            "unbonded tendons",
            "EN 1992",
            "Eurocode 2",
            "预应力梁",
            "受弯承载力",
            "受剪承载力",
            "欧洲规范",
        ),
        inputs=(
            positive("moment", "Design moment, with the secondary moment of a continuous beam.", "kN*m", "M_Ed", False),
            positive(
                "shear",
                "Design shear force. The upward pull of inclined tendons may be taken off.",
                "kN",
                "V_Ed",
                False,
            ),
            positive("width", "Width of the web, or of a rectangle.", "mm", "b_w"),
            *TEE_WIDTHS,
            positive("tendon_area", "Area of the tendons.", "mm**2", "A_p"),
            positive("tendon_depth", "Distance from the pressed edge to the tendons.", "mm", "d_p"),
            positive("effective_stress", "Stress of the tendons after all losses (mechanical/R-7008).", "MPa", "σ_pm"),
            positive(
                "proof_strength",
                "Characteristic 0.1 % proof stress of the tendons, about 0.9 of the tensile strength.",
                "MPa",
                "f_p01",
            ),
            Param(
                "tendon_modulus",
                "Modulus of the tendons.",
                unit="MPa",
                symbol="E_p",
                default=195000.0,
                default_reason="strand (3.3.6)",
                hard_min=180000.0,
                hard_max=215000.0,
            ),
            Param(
                "bond",
                "bonded: in the concrete or in grouted ducts. unbonded: free to slide in its sheath.",
                kind="choice",
                choices=("bonded", "unbonded"),
                default="bonded",
                default_reason="tendons that are grouted or cast in",
            ),
            zero("bar_area", "Area of the bars in tension.", "mm**2", "A_s", "no bars counted"),
            positive("bar_depth", "Distance from the pressed edge to these bars.", "mm", "d_s", False),
            positive("yield_strength", "Characteristic yield strength of these bars.", "MPa", "f_yk", False),
            CYLINDER,
            ALPHA_CC,
            positive("concrete_area", "Area of the whole concrete section.", "mm**2", "A_c"),
            positive(
                "second_moment",
                "Second moment of area of the section. For the uncracked section.",
                "mm**4",
                "I",
                False,
            ),
            positive(
                "first_moment",
                "First moment of the area above the centroid, about the centroid.",
                "mm**3",
                "S",
                False,
            ),
            Param(
                "transfer_share",
                "Share of the prestress that has reached the concrete: distance from the end over the upper transfer length for pre-tensioned tendons.",
                unit="1",
                symbol="α_l",
                default=1.0,
                default_reason="behind the transfer length, or post-tensioned",
                hard_min=0.0,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("moment_strength", "Bending strength.", "kN*m", "M_Rd"),
            Output("moment_utilization", "Moment over the bending strength.", "percent", "η_M"),
            Output("pressed_depth", "Depth of the neutral axis.", "mm", "x"),
            Output("tendon_stress", "Stress of the tendons at failure.", "MPa", "σ_p"),
            Output("bar_stress", "Stress of the bars at failure.", "MPa", "σ_s"),
            Output("mean_compression", "Mean compression of the concrete from the prestress.", "MPa", "σ_cp"),
            Output("steel_ratio", "Steel ratio for the shear strength.", "percent", "ρ_l"),
            Output("shear_cracked", "Shear strength without links where bending cracks the section.", "kN", "V_Rc"),
            Output("shear_utilization", "Shear force over this strength.", "percent", "η_V"),
            Output(
                "shear_uncracked",
                "Shear strength without links where the section stays uncracked in bending.",
                "kN",
                "V_Ru",
            ),
        ),
        formulas=(
            "σ_p = σ_pm + E_p·ε_cu·(d_p − x)/x ≤ f_p01/1.15, unbonded: σ_p = σ_pm + 100 MPa ≤ f_p01/1.15",
            "σ_s = E_s·ε_cu·(d_s − x)/x, within ±f_yk/1.15",
            "F_c(x) = σ_p·A_p + σ_s·A_s, F_c is the stress η·α_cc·f_ck/1.5 on the area down to λ·x",
            "M_Rd = σ_p·A_p·d_p + σ_s·A_s·d_s − F_c·y_c, y_c is the depth of its centre",
            "V_Rc = (v_c + 0.15·σ_c)·b_w·d, σ_c = min(σ_cp, 0.2·f_cd), σ_cp = σ_pm·A_p/A_c",
            "v_c = max(0.12·k·(100·ρ_l·f_ck)^(1/3), 0.035·k^1.5·√f_ck), k = 1 + √(200 mm/d) ≤ 2",
            "ρ_l = (A_s + A_p)/(b_w·d) ≤ 2 %, without A_p if unbonded, d is the centre of A_p and A_s",
            "V_Ru = (I·b_w/S)·√(f_ctd² + α_l·σ_cp·f_ctd), f_ctd = 0.7·f_ctm/1.5",
            "η_M = M_Ed/M_Rd, η_V = V_Ed/V_Rc",
        ),
        assumptions=(
            "Plane sections stay plane. The tendons yield at a flat line, so no strain limit is needed.",
            "The small strain that brings the concrete beside the tendon back to zero stress is left out, which is safe.",
            "The partial factor of the prestress is 1.0.",
        ),
        limitations=(
            SCOPE_EN,
            "For sections with the pressed flange at the edge. Ducts in the web make it thinner for shear (6.2.3 (6)) and must be taken off the width.",
            "The strength of the uncracked section holds only where the tension from bending stays below f_ctk,0.05/1.5, for single spans. It is the value at the centroid. In sections whose web gets thinner elsewhere check that place too.",
            "Links, and the truss with prestress, are not covered.",
        ),
        sources=(
            en1992("5.10.8, 6.1, 3.3.6", "Bending with tendons."),
            en1992("6.2.2", "Shear without links, Expressions (6.2) to (6.4)."),
        ),
        related=(
            "mechanical/R-7008",
            "mechanical/R-2501",
            "mechanical/R-2502",
            "mechanical/R-7101",
        ),
        formula=_formula,
    )
)

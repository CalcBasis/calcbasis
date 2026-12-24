"""mechanical/R-7105 — Prestressed members in tension and in compression (JGJ 369)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._concrete import stability
from ..foundations._gb import not_negative, positive, zero
from ._beam import (
    BARS,
    CONCRETE,
    CONCRETE_GRADE,
    STEEL,
    gb50010,
    limit_depth,
    stress_block,
)
from ._column import solve
from ._prestress import (
    MODULUS,
    jgj369,
    limit_depth_prestress,
)

CALC_ID = "mechanical/R-7105"


def _eccentric(v, ctx, b, h, fc, fy):
    """Strength of 5.4.2 in N at the eccentricity of the design forces, and what belongs to it."""
    grade = v["concrete"]
    alpha, beta = stress_block(grade)
    bars, tendons, near_bars, near_tendons = v["bar_area"], v["tendon_area"], v["near_bar_area"], v["near_tendon_area"]
    fpy, zero_stress, press = v["design_strength"], v["zero_stress"], v["press_strength"]
    if zero_stress > fpy:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: zero_stress is above the design strength.",
            hint="It is the stress of the tendon when the concrete next to it has no stress.",
        )
    far, near = v["edge"], v["near_edge"] if v["near_edge"] is not None else v["edge"]
    depth = h - far
    if far >= h / 2.0 or near >= h / 2.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the steel must lie in its own half of the section.",
            hint="edge and near_edge are measured to the nearer face.",
        )
    limits = []
    if bars > 0.0:
        limits.append(limit_depth(grade, v["steel"]))
    if tendons > 0.0:
        limits.append(limit_depth_prestress(grade, fpy, zero_stress, v["tendon_modulus"]))
    if not limits:
        raise CalcError(
            "missing_input", f"{CALC_ID}: the pulled side has no steel.", hint="Enter bar_area or tendon_area."
        )
    limit = min(limits)
    first = 1000.0 * v["moment"] / v["force"]  # mm
    extra = max(20.0, h / 30.0)
    start = first + extra
    arm = start + h / 2.0 - far
    stress = alpha * fc * b
    top = fy * near_bars + (press - zero_stress) * near_tendons

    def steel(x):
        share = (x / depth - beta) / (limit - beta)
        plain = fy if x <= limit * depth else min(max(fy * share, -fy), fy)
        tendon = (
            fpy if x <= limit * depth else min(max((fpy - zero_stress) * share + zero_stress, zero_stress - press), fpy)
        )
        return plain * bars + tendon * tendons

    def balance(x):  # moments about the line of the force
        return stress * x * (arm - depth + x / 2.0) + top * (arm - depth + near) - steel(x) * arm

    low = max(depth - arm, 0.0)
    if balance(low) >= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the steel on the pushed side alone balances the force.",
            hint="Use less steel on that side.",
        )
    x = h if balance(h) <= 0.0 else solve(balance, low, h)
    strength = (stress * x * (depth - x / 2.0) + top * (depth - near)) / arm
    if near_bars + near_tendons > 0.0 and x < 2.0 * near:
        lever = start - h / 2.0 + near
        if lever > 0.0:
            strength = steel(x) * (h - far - near) / lever
            ctx.warn(
                "top_steel_not_at_yield",
                "The pressed zone is too thin for the steel on the pushed side, so moments are taken about that steel.",
            )
    small = x > limit * depth
    out = {
        "pressed_depth": x,
        "relative_depth": x / depth,
        "limit_ratio": limit,
        "eccentricity": start,
        "extra_eccentricity": extra,
        "case": 2.0 if small else 1.0,
    }
    if 1000.0 * v["force"] > fc * b * h:
        back = h / 2.0 - near - (first - extra)
        reach = h - near
        if back > 0.0:
            second = (
                fc * b * h * (reach - h / 2.0)
                + fy * bars * (reach - far)
                + (press - zero_stress) * tendons * (reach - far)
            ) / back
            out["far_side_strength"] = second / 1000.0
            if second < strength:
                strength = second
                ctx.warn("far_side", "The side away from the force crushes first (5.4.2-5). Put more bars there.")
    return strength, out


def _formula(v, ctx):
    b, h = v["width"], v["height"]
    fc = CONCRETE[v["concrete"]][0]
    fy = STEEL[v["steel"]][1]
    bars = v["bar_area"] + v["near_bar_area"]
    tendons = v["tendon_area"] + v["near_tendon_area"]
    force = 1000.0 * v["force"]
    if bars + tendons <= 0.0:
        raise CalcError("missing_input", f"{CALC_ID}: the member has no steel.", hint="Enter bar_area or tendon_area.")
    if bars + tendons >= 0.1 * b * h:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the steel takes more than a tenth of the section.", hint="Areas are in mm²."
        )
    result = {}
    if v["loading"] == "tension":
        strength = fy * bars + v["design_strength"] * tendons
    elif v["loading"] == "compression":
        if v["free_length"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a member in compression needs free_length.",
                hint="Effective length for buckling, in m.",
            )
        slender = 1000.0 * v["free_length"] / min(b, h)
        factor = stability(slender)
        if factor is None:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the slenderness is {slender:.3g}. The table ends at 50.",
                hint="Use a thicker or shorter member.",
            )
        ratio = bars / (b * h)
        area = b * h - (bars if ratio > 0.03 else 0.0)
        strength = 0.9 * factor * (fc * area + min(fy, 400.0) * bars)
        result.update({"stability_factor": factor, "slenderness": slender})
    else:
        if v["moment"] is None or v["edge"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a push with a moment needs moment and edge.",
                hint="edge is the distance from the steel on the pulled side to its face.",
            )
        strength, more = _eccentric(v, ctx, b, h, fc, fy)
        result.update(more)
    if force > strength * (1.0 + 1e-9):
        ctx.warn("too_weak", "The force is above the strength of the member.")
    result.update({"strength": strength / 1000.0, "utilization": 100.0 * force / strength})
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Prestressed members in tension and in compression (JGJ 369)",
        version="1.0.0",
        summary="Strength of a rectangular prestressed member under a central pull, a central push or a push with a moment, with plain bars and tendons on both sides, to JGJ 369, 5.3.1, 5.4.1 and 5.4.2.",
        keywords=(
            "prestressed column",
            "prestressed tie",
            "axial tension",
            "axial compression",
            "eccentric compression",
            "tendons",
            "预应力受拉构件",
            "预应力柱",
            "偏心受压",
            "轴心受压",
            "正截面承载力",
            "JGJ 369",
        ),
        inputs=(
            Param(
                "loading",
                "tension: central pull. compression: central push. eccentric: push with a moment.",
                kind="choice",
                choices=("tension", "compression", "eccentric"),
            ),
            positive("force", "Axial force, design value, always above zero.", "kN", "N"),
            not_negative("moment", "eccentric: moment, design value, with second-order effects.", "kN*m", "M", False),
            positive("width", "Width of the section.", "mm", "b"),
            positive("height", "Height of the section, in the direction of the moment.", "mm", "h"),
            CONCRETE_GRADE,
            BARS,
            zero(
                "bar_area",
                "Area of the plain bars on the side away from the force, or all bars for a central force.",
                "mm**2",
                "A_s",
                "no plain bars there",
            ),
            zero(
                "tendon_area",
                "Area of the tendons on that side, or all tendons for a central force.",
                "mm**2",
                "A_p",
                "no tendons there",
            ),
            zero(
                "near_bar_area",
                "eccentric: area of the plain bars on the pushed side.",
                "mm**2",
                "A'_s",
                "no plain bars there",
            ),
            zero(
                "near_tendon_area",
                "eccentric: area of the tendons on the pushed side.",
                "mm**2",
                "A'_p",
                "no tendons there",
            ),
            positive(
                "edge", "eccentric: from the centre of the steel on the pulled side to its face.", "mm", "a", False
            ),
            positive(
                "near_edge",
                "eccentric: from the centre of the steel on the pushed side to its face. Left out: the same as a.",
                "mm",
                "a'",
                False,
            ),
            Param(
                "design_strength",
                "Design strength of the tendons in tension. 1320 MPa for strands of 1860 MPa.",
                unit="MPa",
                symbol="f_py",
                default=1320.0,
                default_reason="strands of 1860 MPa, Table 4.2.3-2 of GB/T 50010",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "press_strength",
                "Design strength of the tendons in compression. 390 MPa for strands.",
                unit="MPa",
                symbol="f'_py",
                default=390.0,
                default_reason="strands, Table 4.2.3-2 of GB/T 50010",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "zero_stress",
                "eccentric: stress of the tendons when the concrete next to them has no stress, after all losses (mechanical/R-7201).",
                unit="MPa",
                symbol="σ_p0",
                default=1000.0,
                default_reason="a usual value; enter your own",
                hard_min=0.0,
            ),
            MODULUS,
            positive("free_length", "compression: effective length for buckling.", "m", "l_0", False),
        ),
        outputs=(
            Output("strength", "Strength at this eccentricity.", "kN", "N_u"),
            Output("utilization", "Force over strength.", "percent", "η"),
            Output("stability_factor", "Factor for buckling.", "1", "φ"),
            Output("slenderness", "Free length over the smaller side.", "1", "λ"),
            Output("pressed_depth", "Depth of the pressed zone.", "mm", "x"),
            Output("relative_depth", "Depth of the pressed zone over the effective depth.", "1", "ξ"),
            Output("limit_ratio", "Ratio at which the steel just reaches its strength.", "1", "ξ_b"),
            Output("eccentricity", "Eccentricity with the added one.", "mm", "e_i"),
            Output("extra_eccentricity", "Added eccentricity.", "mm", "e_a"),
            Output("case", "1: the steel on the pulled side reaches its strength. 2: it does not.", "1", "c"),
            Output("far_side_strength", "Strength of the side away from the force, for N > f_c·b·h.", "kN", "N_f"),
        ),
        formulas=(
            "Tension: N_u = f_y·A_s + f_py·A_p",
            "Compression: N_u = 0.9·φ·(f_c·A + f'_y·A_s), A = b·h, less A_s if the bars are above 3 % of the section",
            "Eccentric: N_u = α_1·f_c·b·x + f'_y·A'_s − σ_s·A_s − (σ_p0 − f'_py)·A'_p − σ_p·A_p",
            "N_u·e = α_1·f_c·b·x·(h_0 − x/2) + f'_y·A'_s·(h_0 − a') − (σ_p0 − f'_py)·A'_p·(h_0 − a')",
            "e = e_i + h/2 − a, e_i = M/N + e_a, e_a = max(20 mm, h/30), h_0 = h − a",
            "ξ = x/h_0 > ξ_b: σ_s = f_y·(ξ − β_1)/(ξ_b − β_1), σ_p = (f_py − σ_p0)·(ξ − β_1)/(ξ_b − β_1) + σ_p0, else f_y and f_py",
            "x < 2·a': N_u = (f_y·A_s + f_py·A_p)·(h − a − a')/(e_i − h/2 + a')",
            "N_f = [f_c·b·h·(h/2 − a') + f'_y·A_s·(h − a − a') − (σ_p0 − f'_py)·A_p·(h − a − a')]/e', e' = h/2 − a' − (M/N − e_a)",
        ),
        assumptions=(
            "On each side the bars and the tendons have the same centre, and σ_p0 is the same on both sides.",
            "The strength is found for a force and a moment that grow together, so M/N stays the same.",
            "Tendons do not count under a central push, as in equation 5.4.1.",
        ),
        limitations=(
            "Follows JGJ 369-2016. No newer edition was found in December 2026; check before use.",
            "The moment must already hold the second-order effects (mechanical/R-4101).",
            "A column with a moment also needs a check as a centrally pushed member in the other direction.",
            "In a continuous structure with strong restraint the secondary axial force of the prestress must be added to N, and its secondary moment to M.",
            "Cracks need their own check (mechanical/R-7202 or R-7204).",
        ),
        sources=(
            jgj369("5.3.1", "Tension."),
            jgj369("5.4.1, 5.4.2 and 5.1.9", "Compression."),
            gb50010("6.2.7 and 6.2.15", "Limit of the pressed zone and factor for buckling."),
        ),
        related=(
            "mechanical/R-7101",
            "mechanical/R-7201",
            "mechanical/R-4102",
        ),
        formula=_formula,
    )
)

"""mechanical/R-7305 — Beam or slab with retard-bonded tendons (JGJ 387)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import _LIBRARY, _MOHURD, _read, not_negative, positive
from ._beam import (
    BARS,
    CONCRETE,
    CONCRETE_GRADE,
    STEEL,
    TOP_FLANGE,
    flanges,
    gb50010,
    limit_depth,
    modulus_of_concrete,
    need_together,
)
from ._prestress import (
    CONTROL,
    DESIGN_STRENGTH,
    MODULUS,
    bending,
    limit_depth_prestress,
)

CALC_ID = "mechanical/R-7305"
jgj387 = _read(
    "JGJ 387-2017, Technical specification for concrete structures prestressed with retard-bonded tendons",
    _MOHURD,
    2017,
    _LIBRARY + "d8b6bdef8c.html",
)


def _formula(v, ctx):
    b, h = v["width"], v["height"]
    wide, thick, _, _ = flanges({**v, "tension_flange_width": None, "tension_flange_height": None}, CALC_ID)
    con, ultimate = v["control_stress"], v["tendon_strength"]
    share = con / ultimate
    if share > 0.8 * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the stress at the jack is {100.0 * share:.4g} % of the strength.",
            hint="The rules for relaxation end at 80 %.",
        )
    if v["slip_loss"] is not None:
        slip = v["slip_loss"]
    elif v["angle"] > 0.0:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a curved tendon needs slip_loss.",
            hint="Friction holds the slip near the anchor. Take the loss at this section from mechanical/R-7002.",
        )
    else:
        slip = v["slip"] / (v["length"] * 1000.0) * v["tendon_modulus"]
    friction = con * (1.0 - math.exp(-(v["wobble"] * v["distance"] + v["friction"] * v["angle"])))
    relaxation = 0.0
    if share > 0.7:
        relaxation = 0.2 * (share - 0.575) * con
    elif share > 0.5:
        relaxation = 0.125 * (share - 0.5) * con
    cube_now, press = v["cube_at_stressing"], v["concrete_stress"]
    if press > 0.5 * cube_now * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the stress of the concrete is above half of its cube strength.",
            hint="Wait for a higher strength or use less prestress (4.2.6).",
        )
    area = b * h + (wide - b) * thick
    ratio = (v["tendon_area"] + v["bar_area"]) / area
    creep = (55.0 + 300.0 * press / cube_now) / (1.0 + 15.0 * ratio)
    if v["dry_air"] == "yes":
        creep *= 1.3
    total = max(slip + friction + relaxation + creep, 80.0)
    left = con - total
    if left <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the losses use up the whole prestress.",
            hint="Use a longer tendon or a higher stress at the jack.",
        )
    result = {
        "slip_part": slip,
        "friction_loss": friction,
        "relaxation_loss": relaxation,
        "creep_loss": creep,
        "total_loss": total,
        "effective_stress": left,
    }
    fc, fy = CONCRETE[v["concrete"]][0], STEEL[v["steel"]][1]
    level = h - v["tendon_edge"]
    pull = left * v["tendon_area"] + fy * v["bar_area"]
    if level <= thick:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the tendon lies outside the section or in the flange.",
            hint="Check height and tendon_edge.",
        )
    if pull > fc * wide * thick:
        index = (pull - fc * (wide - b) * thick) / (fc * b * level)
    else:
        index = pull / (fc * wide * level)
    if index > 0.4 * (1.0 + 1e-9):
        ctx.warn("index_too_large", "The steel index should not be above 0.4. Use a larger section or less steel.")
    loaded, whole = v["loaded_length"], v["tendon_length"]
    if not need_together(
        CALC_ID, "Both belong to a tendon over several spans.", loaded_length=loaded, tendon_length=whole
    ):
        loaded = whole = 1.0
    if loaded > whole * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the loaded length cannot be above the tendon length.",
            hint="Add only the spans with live load.",
        )
    gain = max(
        (240.0 - 335.0 * index) * (0.45 + 5.5 * h / 1000.0 / v["span"]) * loaded / whole,
        50.0 if v["three_spans"] == "yes" else 0.0,
    )
    strength = v["design_strength"]
    early = min(left + gain, strength)
    result |= {"steel_index": index, "stress_gain": gain, "early_stress": early}

    def bend(stress, limit, watch):
        return bending(
            CALC_ID,
            watch,
            v["concrete"],
            h,
            (b, wide, thick),
            (fy * v["bar_area"], v["bar_edge"]),
            (stress * v["tendon_area"], v["tendon_edge"]),
            (0.0, 0.0),
            (0.0, 0.0),
            limit,
        )

    soft = bend(early, limit_depth(v["concrete"], v["steel"]), ctx)
    zero = left + v["tendon_modulus"] / (modulus_of_concrete(v["concrete"])) * press
    limit = min(
        limit_depth(v["concrete"], v["steel"]),
        limit_depth_prestress(v["concrete"], strength, min(zero, strength), v["tendon_modulus"]),
    )
    hard = bend(strength, limit, ctx)
    result |= {
        "early_strength": soft["moment_strength"],
        "moment_strength": hard["moment_strength"],
        "pressed_depth": hard["pressed_depth"],
    }
    for name, against, code in (
        ("early_moment", "early_strength", "too_weak_early"),
        ("moment", "moment_strength", "too_weak"),
    ):
        if v[name] is not None:
            use = 100.0 * v[name] / result[against]
            result["early_utilization" if name == "early_moment" else "utilization"] = use
            if use > 100.0 * (1.0 + 1e-9):
                ctx.warn(
                    code,
                    "The moment is above the bending strength"
                    + (" before the resin is hard." if name == "early_moment" else "."),
                )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Beam or slab with retard-bonded tendons (JGJ 387)",
        version="1.0.0",
        summary="Losses of prestress of tendons in a slow-setting resin, and the bending strength before and after the resin is hard, to JGJ 387-2017.",
        keywords=(
            "retard-bonded",
            "slow-bonded tendon",
            "buffer-bonded",
            "post-tensioned",
            "prestress loss",
            "tendon stress",
            "epoxy",
            "JGJ 387",
            "缓粘结预应力",
            "缓粘结钢绞线",
            "胶粘剂固化",
            "预应力损失",
            "受弯承载力",
        ),
        inputs=(
            positive("width", "Width of the section, or of its web.", "mm", "b"),
            positive("height", "Height of the section.", "mm", "h"),
            *TOP_FLANGE,
            CONCRETE_GRADE,
            positive("tendon_area", "Area of the tendons.", "mm**2", "A_p"),
            not_negative("tendon_edge", "Distance from the centre of the tendons to the pulled edge.", "mm", "a_p"),
            positive("tendon_strength", "Characteristic strength of the strand, such as 1860 MPa.", "MPa", "f_ptk"),
            DESIGN_STRENGTH,
            CONTROL,
            MODULUS,
            not_negative("bar_area", "Area of the plain bars in the tension zone.", "mm**2", "A_s"),
            not_negative("bar_edge", "Distance from the centre of these bars to the pulled edge.", "mm", "a_s"),
            BARS,
            positive("length", "Distance between the two anchors.", "m", "l"),
            Param(
                "slip",
                "Slip at the anchor: 5 mm if the wedges are pushed in, 6 to 8 mm if not.",
                unit="mm",
                symbol="a",
                default=5.0,
                default_reason="wedges pushed in",
                hard_min=0.0,
                hard_max=20.0,
            ),
            not_negative(
                "slip_loss",
                "Loss from the slip at this section, for a curved tendon (mechanical/R-7002).",
                "MPa",
                "σ_l1",
                False,
            ),
            not_negative("distance", "Distance from the jack to this section.", "m", "x"),
            not_negative("angle", "All angles of the tendon from the jack to this section, added up.", "rad", "θ"),
            Param(
                "wobble",
                "Friction factor for the wobble of one metre.",
                unit="1/m",
                symbol="κ",
                default=0.006,
                default_reason="Table 4.2.4, strand of 15.2 mm",
                hard_min=0.0,
                hard_max=0.1,
            ),
            Param(
                "friction",
                "Friction factor between tendon and sheath.",
                unit="1",
                symbol="μ",
                default=0.12,
                default_reason="Table 4.2.4, strand of 15.2 mm",
                hard_min=0.0,
                hard_max=1.0,
            ),
            positive(
                "cube_at_stressing", "Cube strength of the concrete when the tendons are stressed.", "MPa", "f'_cu"
            ),
            not_negative(
                "concrete_stress",
                "Pressure in the concrete at the tendons right after stressing, after slip and friction.",
                "MPa",
                "σ_pc",
            ),
            Param(
                "dry_air",
                "yes: the air has a humidity below 40 %.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="normal air",
            ),
            positive("span", "Span of the member.", "m", "l_0"),
            positive(
                "loaded_length",
                "Length of the spans with live load, for a tendon over several spans.",
                "m",
                "l_2",
                False,
            ),
            positive("tendon_length", "Length of the tendon between its anchors over all spans.", "m", "l_1", False),
            Param(
                "three_spans",
                "yes: a continuous member with three or more spans.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="one or two spans",
            ),
            positive("early_moment", "Design moment before the resin is hard.", "kN*m", "M_1", False),
            positive("moment", "Design moment after the resin is hard.", "kN*m", "M", False),
        ),
        outputs=(
            Output("slip_part", "Loss from the slip of the anchor.", "MPa", "σ_l1s"),
            Output("friction_loss", "Loss from friction.", "MPa", "σ_l2"),
            Output("relaxation_loss", "Loss from relaxation of the strand.", "MPa", "σ_l4"),
            Output("creep_loss", "Loss from creep and shrinkage of the concrete.", "MPa", "σ_l5"),
            Output("total_loss", "All losses, at least 80 MPa.", "MPa", "σ_l"),
            Output("effective_stress", "Stress of the tendons after all losses.", "MPa", "σ_pe"),
            Output("steel_index", "Index of all steel.", "1", "ξ_p"),
            Output("stress_gain", "Rise of the stress up to failure while the resin is soft.", "MPa", "Δσ_p"),
            Output("early_stress", "Stress of the tendons at failure while the resin is soft.", "MPa", "σ_pu"),
            Output("early_strength", "Bending strength before the resin is hard.", "kN*m", "M_u1"),
            Output("moment_strength", "Bending strength after the resin is hard.", "kN*m", "M_u"),
            Output("pressed_depth", "Depth of the pressed zone after the resin is hard.", "mm", "x_c"),
            Output("early_utilization", "Moment over strength before the resin is hard.", "percent", "η_1"),
            Output("utilization", "Moment over strength after the resin is hard.", "percent", "η"),
        ),
        formulas=(
            "σ_l1 = a/l·E_p for a straight tendon",
            "σ_l2 = σ_con·(1 − e^(−(κ·x + μ·θ)))",
            "σ_l4 = 0.125·(σ_con/f_ptk − 0.5)·σ_con up to 0.7·f_ptk, 0.2·(σ_con/f_ptk − 0.575)·σ_con up to 0.8·f_ptk",
            "σ_l5 = (55 + 300·σ_pc/f'_cu)/(1 + 15·ρ), ρ = (A_p + A_s)/A_n",
            "σ_pe = σ_con − max(Σσ_l, 80 MPa)",
            "ξ_p = (σ_pe·A_p + f_y·A_s)/(f_c·b·h_p)",
            "Δσ_p = (240 − 335·ξ_p)·(0.45 + 5.5·h/l_0)·l_2/l_1",
            "σ_pu = σ_pe + Δσ_p ≤ f_py",
            "M_u1 with σ_pu·A_p, M_u with f_py·A_p: α_1·f_c·b·x_c = f_y·A_s + σ·A_p, M = α_1·f_c·b·x_c·(h_0 − x_c/2)",
        ),
        assumptions=(
            "While the resin is soft the tendon can slide, so it counts as unbonded. Later it is bonded.",
            "The gross section stands for A_n.",
            "The stress σ_p0 for the limit of the pressed zone is σ_pe + E_p/E_c·σ_pc.",
            "A flange on the pressed side counts as in 5.2.5. If the zone stays in the flange, its width replaces b in ξ_p.",
        ),
        limitations=(
            "Follows JGJ 387-2017. Check that no newer edition is in force before use.",
            "The resin must be hard before the full design load may count on M_u. Ask the maker for the time at your temperature.",
            "Stressing must be done inside the time that the resin allows. Hold the load at the jack to break the sticking of the resin (4.2.4).",
            "The moments must include the secondary moment of a continuous member (mechanical/R-7111).",
            "Shear, cracks and the check M_u ≥ M_cr of 5.1.4 are not covered.",
        ),
        sources=(
            jgj387("4.2.1 to 4.2.8 and 5.2.1 to 5.2.5", "Losses, stress before hardening and bending."),
            gb50010("6.2.7 and 6.2.10", "Limit of the pressed zone and bending."),
        ),
        related=(
            "mechanical/R-7102",
            "mechanical/R-7101",
            "mechanical/R-7007",
            "mechanical/R-7002",
        ),
        formula=_formula,
    )
)

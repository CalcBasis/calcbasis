"""mechanical/L-8112 — plan and vertical irregularity by GB/T 50011 Tables 3.4.3-1 and 3.4.3-2."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb_seismic_sources import gb50011

CALC_ID = "mechanical/L-8112"

# (input, plan?, test, text)
CHECKS = (
    ("torsion_ratio", True, lambda x: x > 1.2, "torsional irregularity (ratio > 1.2)"),
    ("reentrant_ratio", True, lambda x: x > 0.30, "re-entrant corner (recess > 30 %)"),
    ("floor_width_ratio", True, lambda x: x < 0.50, "floor discontinuity (effective width < 50 %)"),
    ("floor_opening_ratio", True, lambda x: x > 0.30, "floor discontinuity (opening > 30 %)"),
    ("stiffness_ratio_above", False, lambda x: x < 0.70, "soft storey (stiffness < 70 % of the storey above)"),
    ("stiffness_ratio_three", False, lambda x: x < 0.80, "soft storey (stiffness < 80 % of the mean of three above)"),
    ("setback_ratio", False, lambda x: x > 0.25, "setback (> 25 % of the storey below)"),
    ("shear_capacity_ratio", False, lambda x: x < 0.80, "weak storey (shear capacity < 80 % of the storey above)"),
)


def _formula(v, ctx):
    given = [c for c in CHECKS if v[c[0]] is not None]
    transfer = v["discontinuous_vertical_members"]
    if not given and transfer is None:
        raise CalcError("missing_input", f"{CALC_ID}: give at least one indicator to check.",
                        hint="Each ratio of Tables 3.4.3-1 and 3.4.3-2 is optional; give the ones you have.")  # fmt: skip
    found = [(plan, text) for name, plan, test, text in given if test(v[name])]
    if transfer == "yes":
        found.append((False, "discontinuous vertical members (forces carried by transfer members)"))
    plan_n = sum(1 for p, _ in found if p)
    vert_n = len(found) - plan_n
    # Two floor-discontinuity rows and two soft-storey rows describe one type each.
    types = {t.split(" (")[0] for _, t in found}
    if found:
        ctx.warn("irregular", "Irregular: " + "; ".join(t for _, t in found) + ".")
        if len(types) > 1:
            ctx.warn("several_types", "More than one irregularity type: 3.4.3 item 3 may class the building as "
                     "specially irregular, depending on how far the limits are exceeded.")  # fmt: skip
    else:
        ctx.warn("regular", "No listed irregularity is exceeded by the indicators given.")
    if v["torsion_ratio"] is not None and v["torsion_ratio"] > 1.5:
        ctx.warn("torsion_above_1_5", "3.4.4 item 1: the torsion ratio should not exceed 1.5 (may be relaxed "
                 "when the largest drift is far below the limit).")  # fmt: skip
    return {"irregularity_types": float(len(types)), "plan_irregularities": float(plan_n),
            "vertical_irregularities": float(vert_n)}  # fmt: skip


def _ratio(name, text, symbol):
    return Param(name, text, unit="1", symbol=symbol, required=False, hard_min=0.0)


register(
    Calculation(
        id=CALC_ID,
        name="Plan and vertical irregularity check (GB 50011 Table 3.4.3)",
        version="1.0.0",
        summary=(
            "Check of the plan irregularities (torsion ratio above 1.2, re-entrant corner above 30 %, floor "
            "discontinuity) and vertical irregularities (soft storey below 70 % or 80 %, setback above 25 %, "
            "discontinuous vertical members, weak storey below 80 %) of GB/T 50011-2010 (2024 edition) Tables "
            "3.4.3-1 and 3.4.3-2, with the 1.5 torsion limit of 3.4.4."
        ),
        keywords=(
            "GB 50011",
            "irregularity",
            "torsion ratio",
            "soft storey",
            "weak storey",
            "规则性判定",
            "扭转位移比",
            "侧向刚度比",
            "受剪承载力比",
            "平面不规则",
            "竖向不规则",
            "抗震",
        ),  # fmt: skip
        inputs=(
            _ratio(
                "torsion_ratio",
                "Largest over mean storey displacement (or drift) under the specified "
                "lateral forces with accidental eccentricity.",
                "δ_max/δ_avg",
            ),  # fmt: skip
            _ratio("reentrant_ratio", "Recess size over the overall plan size in that direction.", "b/B"),
            _ratio("floor_width_ratio", "Effective floor width over the typical floor width.", "b_e/b"),
            _ratio("floor_opening_ratio", "Opening area over the floor area.", "A_o/A"),
            _ratio("stiffness_ratio_above", "Lateral stiffness over that of the storey above.", "K_i/K_i+1"),
            _ratio(
                "stiffness_ratio_three", "Lateral stiffness over the mean of the three storeys above.", "K_i/K_avg3"
            ),  # fmt: skip
            _ratio(
                "setback_ratio",
                "Horizontal setback over the dimension of the storey below (not top or roof structures).",
                "Δb/B",
            ),  # fmt: skip
            _ratio(
                "shear_capacity_ratio", "Storey shear capacity over that of the storey above.", "V_ui/V_ui+1"
            ),  # fmt: skip
            Param(
                "discontinuous_vertical_members",
                "yes if columns, walls or braces sit on transfer beams or trusses.",
                kind="choice",
                choices=("yes", "no"),
                required=False,
            ),  # fmt: skip
        ),
        outputs=(
            Output("irregularity_types", "Number of irregularity types found.", "1", "n_irr"),
            Output("plan_irregularities", "Plan indicators exceeded.", "1", "n_plan"),
            Output("vertical_irregularities", "Vertical indicators exceeded.", "1", "n_vert"),
        ),
        formulas=(
            "plan: δ_max/δ_avg > 1.2; b/B > 0.30; b_e/b < 0.50 or A_o/A > 0.30",
            "vertical: K_i/K_i+1 < 0.70 or K_i/K_avg3 < 0.80; Δb/B > 0.25; transfer; V_ui/V_ui+1 < 0.80",
        ),
        assumptions=("Applies to concrete, steel and mixed steel-concrete buildings (3.4.3 item 1).",),
        limitations=(
            "Masonry, single-storey factories, large-span roofs and underground structures follow their own "
            "chapters (3.4.3 item 2).",
            "Whether several irregularities make the building specially irregular is a judgement (3.4.3 item 3).",
        ),
        sources=(
            gb50011(
                "3.4.3, Tables 3.4.3-1 and 3.4.3-2; 3.4.4 item 1",
                "Torsion: max/mean elastic displacement or drift under the specified lateral forces with "
                "accidental eccentricity above 1.2; re-entrant: recess above 30 % of the projected size; "
                "floor discontinuity: effective width below 50 % or opening above 30 % of the floor area or a "
                "large offset; soft storey: below 70 % of the storey above or 80 % of the mean of three above, "
                "setback above 25 % (except top or small roof structures); discontinuous vertical members; "
                "weak storey: shear capacity below 80 % of the storey above. 3.4.4: ratio not above 1.5.",
            ),  # fmt: skip
        ),
        related=("mechanical/L-8105", "mechanical/L-8103"),
        formula=_formula,
    )
)

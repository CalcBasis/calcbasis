"""mechanical/C-4202 — One-way and punching shear of a pad footing (ACI 318-95)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._codes import PSI, aci318, check_range, root_psi, slab_shear_strength
from ._codes import SCOPE_CODES as SCOPE
from ._gb import positive
from ._pad import CENTRED, FULL_MOMENT, WEIGHT, pad_inputs, read_pad

CALC_ID = "mechanical/C-4202"


def _formula(v, ctx):
    f = v["concrete_strength"]
    check_range("aci318_95", f, None, CALC_ID)
    pad = read_pad(v, CALC_ID)
    d = pad.d
    strip = slab_shear_strength("aci318_95", f, 0.0, d)[0]
    force_l, force_b = pad.shear_l(d), pad.shear_b(d)
    use_l = 100.0 * force_l / (strip * pad.width * d)
    use_b = 100.0 * force_b / (strip * pad.length * d)
    stress, around, force, by_shear, polar = pad.eccentric_shear()
    ratio = max(pad.c1, pad.c2) / min(pad.c1, pad.c2)
    factor = min(4.0, 2.0 + 4.0 / ratio, 40.0 * d / around + 2.0)
    strength = 0.85 * factor * root_psi(f) * PSI
    use = 100.0 * stress / strength
    top = max(use, use_l, use_b)
    if top > 100.0 * (1.0 + 1e-9):
        ctx.warn(
            "shear_too_high",
            f"The shear uses {top:.4g} % of the strength: make the footing thicker or the concrete stronger.",
        )
    if d < 152.4 * (1.0 - 1e-9):
        ctx.warn("too_thin", "The footing needs at least 152 mm (6 in) above its bottom steel (15.7).")
    return {
        "utilization": top,
        "punching_utilization": use,
        "one_way_utilization_l": use_l,
        "one_way_utilization_b": use_b,
        "punching_stress": stress,
        "punching_strength": strength,
        "punching_force": force / 1e3,
        "punching_perimeter": around,
        "strength_factor": factor,
        "moment_share": by_shear,
        "polar_property": polar,
        "one_way_force_l": force_l / 1e3,
        "one_way_force_b": force_b / 1e3,
        "one_way_strength": strip,
        "effective_depth": d,
    }


register(
    Calculation(
        id=CALC_ID,
        name="One-way and punching shear of a pad footing (ACI 318-95)",
        version="1.0.0",
        summary="Shear of a pad footing without stirrups, across the whole width and around the column, with a column moment, to ACI 318-95, 11.12 and 15.5.",
        keywords=(
            "punching shear",
            "two-way shear",
            "one-way shear",
            "beam shear",
            "unbalanced moment",
            "pad footing",
            "ACI 318",
            "独立基础抗剪",
            "冲切",
            "单向受剪",
            "不平衡弯矩",
            "美标冲切",
        ),
        inputs=(
            *pad_inputs(),
            positive("concrete_strength", "Specified cylinder strength of the footing concrete.", "MPa", "f_ck"),
        ),
        outputs=(
            Output("utilization", "Largest of the three shear stresses over its strength.", "percent", "η"),
            Output("punching_utilization", "Two-way shear stress over its strength.", "percent", "η_p"),
            Output("one_way_utilization_l", "One-way shear along the length.", "percent", "η_1"),
            Output("one_way_utilization_b", "One-way shear along the width.", "percent", "η_2"),
            Output("punching_stress", "Largest two-way shear stress, with the moment.", "MPa", "v_u"),
            Output("punching_strength", "Two-way design strength.", "MPa", "v_c"),
            Output("punching_force", "Load that the perimeter around the column carries.", "kN", "V_u"),
            Output("punching_perimeter", "Perimeter at d/2 from the column.", "mm", "b_0"),
            Output("strength_factor", "Factor on √f_ck in psi.", "1", "k_c"),
            Output("moment_share", "Part of the moment that goes over in shear.", "1", "γ_v"),
            Output("polar_property", "Property of the critical section for the moment.", "mm**4", "J_c"),
            Output("one_way_force_l", "Shear force at d from the column, along the length.", "kN", "V_1"),
            Output("one_way_force_b", "The same along the width.", "kN", "V_2"),
            Output("one_way_strength", "One-way design strength.", "MPa", "v_c1"),
            Output("effective_depth", "Effective depth.", "mm", "d"),
        ),
        formulas=(
            "q = N/(B·L), q_m = 6·M/(B·L²), d = h − a_s",
            "V_1 = B·l_v·(q + q_m·(1 − l_v/L)), l_v = (L − c_1)/2 − d, V_2 = L·q·((B − c_2)/2 − d)",
            "v_c1 = 0.85·2·√f_ck in psi, η_1 = V_1/(B·d·v_c1), η_2 = V_2/(L·d·v_c1)",
            "b_0 = 2·(c_1 + c_2 + 2·d), V_u = N − q·(c_1 + d)·(c_2 + d)",
            "v_u = V_u/(b_0·d) + γ_v·M·(c_1 + d)/(2·J_c)",
            "γ_v = 1 − 1/(1 + 2/3·√((c_1 + d)/(c_2 + d)))",
            "J_c = d·(c_1 + d)³/6 + (c_1 + d)·d³/6 + d·(c_2 + d)·(c_1 + d)²/2",
            "v_c = 0.85·k_c·√f_ck, k_c = min(4, 2 + 4/β_c, 40·d/b_0 + 2)",
            "β_c = long side over short side of the column",
        ),
        assumptions=(CENTRED, WEIGHT, FULL_MOMENT, "The effective depth is the mean of the two layers of bars."),
        limitations=(
            SCOPE,
            "Newer editions of ACI 318 lower the strength of thick footings with little steel. This calculation does not.",
            "For a round column enter the square of the same area, see mechanical/C-4201.",
            "Moments in both directions at once are not covered.",
        ),
        sources=(
            aci318(
                "9.3.2.3, 11.3.1.1, 11.12.1, 11.12.2.1, 11.12.6, 13.5.3.2 and 15.5",
                "Shear in footings and transfer of moment.",
            ),
        ),
        related=(
            "mechanical/C-4201",
            "mechanical/C-4203",
            "mechanical/C-1407",
            "mechanical/C-4301",
        ),
        formula=_formula,
    )
)

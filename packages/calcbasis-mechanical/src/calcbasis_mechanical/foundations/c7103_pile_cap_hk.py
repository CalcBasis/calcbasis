"""mechanical/C-7103 — Pile cap: bending or truss, shear and punching (Hong Kong code)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._cap_grid import CAP_INPUTS, read_cap
from ._codes import YIELD_STRENGTH, bending_steel, check_range, hk_concrete, slab_minimum_steel, slab_shear_strength
from ._gb import positive

CALC_ID = "mechanical/C-7103"
SCOPE = "Follows the Hong Kong concrete code of 2013 (2020 edition). Concrete strengths are cube strengths."


def _formula(v, ctx):
    f, fy = v["concrete_strength"], v["yield_strength"]
    check_range("hk2013", f, fy, CALC_ID)
    cap = read_cap(v, CALC_ID)
    d, size = cap.d, cap.diameter
    most = min(0.8 * math.sqrt(f), 7.0)
    result, uses, strengths = {}, {}, []
    for k, name in ((0, "x"), (1, "y")):
        wide = cap.sides[1 - k]
        face = cap.column[k] / 2.0
        if v["theory"] == "bending":
            moment = cap.moment(k, face)
            first = bending_steel("hk2013", f, fy, moment, wide, d, CALC_ID) if moment > 0.0 else 0.0
        else:
            moment = cap.moment(k, 0.0)
            first = moment / d / (0.87 * fy)
            result[f"tie_{name}"] = moment / d / 1000.0
        steel = max(first, slab_minimum_steel("hk2013", f, fy, wide, d, cap.h))
        strength = slab_shear_strength("hk2013", f, 100.0 * steel / (wide * d), d)[0]
        strengths.append(strength)
        worst = force = 0.0
        for side in (1.0, -1.0):
            for place, _ in cap.piles:
                line = side * place[k] - 0.3 * size
                away = line - face
                if away <= 0.0:
                    continue
                beyond = [(p, r) for p, r in cap.piles if side * p[k] >= line * (1.0 - 1e-9)]
                if v["shear_spread"] == "even":
                    total, across, gain = sum(r for _, r in beyond), wide, 1.0
                else:
                    middle = place[1 - k]
                    reach = min(d, 1.5 * size)
                    others = [abs(p[1 - k] - middle) / 2.0 for p, _ in beyond if abs(p[1 - k] - middle) > size / 2.0]
                    half = min([reach, *others])
                    low, high = max(middle - half, -wide / 2.0), min(middle + half, wide / 2.0)
                    across = high - low
                    total = sum(r for p, r in beyond if abs(p[1 - k] - middle) <= size / 2.0)
                    gain = max(2.0 * d / away, 1.0)
                stress = total / (across * d)
                use = max(stress / (strength * gain), stress / most)
                if use > worst:
                    worst, force = use, total
        uses[f"shear_use_{name}"] = 100.0 * worst
        result |= {
            f"steel_{name}": steel,
            f"moment_{name}": moment / 1e6,
            f"shear_{name}": force / 1000.0,
            f"shear_strength_{name}": strength,
        }
    around = 2.0 * (cap.column[0] + cap.column[1])
    uses["column_use"] = 100.0 * cap.load / (around * d) / most
    apart = cap.spacing()
    if apart > 3.0 * size * (1.0 + 1e-9):
        away = min([1.5 * d, *(cap.sides[k] / 2.0 - cap.column[k] / 2.0 for k in (0, 1))])
        outside = sum(r for p, r in cap.piles if any(abs(p[k]) > cap.column[k] / 2.0 + away for k in (0, 1)))
        stress = outside / ((around + 8.0 * away) * d)
        uses["punching_use"] = 100.0 * stress / (sum(strengths) / 2.0 * 1.5 * d / away)
        result |= {"punching_force": outside / 1000.0, "punching_perimeter": around + 8.0 * away}
        ctx.warn(
            "wide_spacing",
            "The piles stand more than 3 diameters apart. Only the bars within 1.5 diameters of a pile centre count for a truss (6.7.3.1).",
        )
    top = max(uses.values())
    if top > 100.0 * (1.0 + 1e-9):
        ctx.warn(
            "shear_too_high",
            f"The shear uses {top:.4g} % of the strength without links: make the cap thicker or add bending steel.",
        )
    return {
        "utilization": top,
        **uses,
        **result,
        "column_stress": cap.load / (around * d),
        "stress_limit": most,
        "pile_spacing": apart / 1000.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Pile cap: bending or truss, shear and punching (Hong Kong code)",
        version="1.0.0",
        summary="Steel, shear at 20 % of the pile diameter inside the pile, stress at the column face and punching of a pile cap to the Hong Kong concrete code of 2013, 6.7.3.",
        keywords=(
            "pile cap",
            "Hong Kong concrete code",
            "shear enhancement",
            "critical section",
            "truss analogy",
            "bending theory",
            "punching shear",
            "桩承台",
            "香港混凝土守则",
            "承台受剪",
            "剪力增强",
            "桁架法",
            "承台冲切",
            "临界截面",
        ),
        inputs=(
            Param(
                "theory",
                "bending: moments at the column face. truss: ties between the pile centres below the middle of the column.",
                kind="choice",
                choices=("bending", "truss"),
            ),
            Param(
                "shear_spread",
                "even: the shear spreads over the whole width and no enhancement is used. strips: each pile loads its own strip, and the strength near the column rises with 2·d/a_v.",
                kind="choice",
                choices=("even", "strips"),
                default="even",
                default_reason="the simple analysis of a stiff cap (6.7.3.3 b)",
            ),
            *CAP_INPUTS,
            positive("concrete_strength", "Cube strength of the concrete.", "MPa", "f_cu"),
            YIELD_STRENGTH,
        ),
        outputs=(
            Output("utilization", "Largest use of the shear strength.", "percent", "η"),
            Output("shear_use_x", "Use of the strength on the sections across x.", "percent", "η_x"),
            Output("shear_use_y", "The same across y.", "percent", "η_y"),
            Output("column_use", "Stress at the column face over its limit.", "percent", "η_c"),
            Output("punching_use", "Punching at 1.5·d, for piles more than 3 diameters apart.", "percent", "η_p"),
            Output("steel_x", "Steel of the bars along x, over the width of the cap.", "mm**2", "A_sx"),
            Output("steel_y", "Steel of the bars along y.", "mm**2", "A_sy"),
            Output("moment_x", "Moment across x: at the column face, or in the middle for a truss.", "kN*m", "M_x"),
            Output("moment_y", "The same across y.", "kN*m", "M_y"),
            Output("tie_x", "Tie force along x (truss).", "kN", "T_x"),
            Output("tie_y", "Tie force along y (truss).", "kN", "T_y"),
            Output("shear_x", "Shear on the section that decides, across x.", "kN", "V_x"),
            Output("shear_y", "The same across y.", "kN", "V_y"),
            Output("shear_strength_x", "Shear strength v_c for the bars along x.", "MPa", "v_cx"),
            Output("shear_strength_y", "The same for the bars along y.", "MPa", "v_cy"),
            Output("column_stress", "Shear stress at the column face.", "MPa", "v_col"),
            Output("stress_limit", "Limit of any shear stress.", "MPa", "v_lim"),
            Output("punching_force", "Load that punches at 1.5·d.", "kN", "V_p"),
            Output("punching_perimeter", "Perimeter at 1.5·d.", "mm", "u"),
            Output("pile_spacing", "Smallest distance between two piles.", "m", "s_p"),
        ),
        formulas=(
            "section across x at |x_i| − 0.3·d_p, a_v = |x_i| − 0.3·d_p − c_1/2",
            "V_x = Σ R_j of all piles beyond the section",
            "even: v = V_x/(B·d) ≤ v_c",
            "strips: v = R/(w·d) ≤ v_c·2·d/a_v, w ≤ 2·d and ≤ 3·d_p",
            "v_c = 0.79·ρ^(1/3)·(400/d)^(1/4)/1.25·(f_cu/25)^(1/3), ρ in percent",
            "v_lim = min(0.8·√f_cu, 7 MPa), v_col = Σ R_i/(2·(c_1 + c_2)·d)",
            "bending: M_x = Σ R_i·(|x_i| − c_1/2), A_sx from M_x",
            "truss: T_x = Σ R_i·|x_i|/d, A_sx = T_x/(0.87·f_y)",
            "s_p > 3·d_p: V_p/(u·d) ≤ v_c, u at 1.5·d from the column",
        ),
        assumptions=(
            "The column stands in the middle of the cap.",
            "The nodes of the truss lie at the middle of the column on top and at the pile centres in the bars, with the height d.",
            "In strips, piles behind each other load the same strip, and two strips do not overlap.",
        ),
        limitations=(
            SCOPE,
            "Torsion of a stiff cap under uneven loads (6.7.3.5) and links are not covered.",
            "The ties need full anchorage beyond the piles (6.7.3.3 f).",
            "Use strips only when an analysis shows how the shear spreads over the width (6.7.3.3 c).",
        ),
        sources=(hk_concrete("6.7.3, 6.1.2.5, 6.1.3.5 and 6.1.5.7", "Pile caps, shear near supports and punching."),),
        related=(
            "mechanical/C-7101",
            "mechanical/C-7102",
            "mechanical/C-7104",
            "mechanical/C-4306",
        ),
        formula=_formula,
    )
)

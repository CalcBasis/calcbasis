"""mechanical/C-7104 — Pile cap: bending, shear and punching (IS 2911, IS 456)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._cap_grid import CAP_INPUTS, read_cap
from ._codes import YIELD_STRENGTH, bending_steel, check_range, is456, slab_minimum_steel, slab_shear_strength
from ._gb import is2911, positive

CALC_ID = "mechanical/C-7104"
SCOPE = "Follows IS 2911 (Part 1):2010 and IS 456:2000. Concrete strengths are cube strengths."


def _formula(v, ctx):
    f, fy = v["concrete_strength"], v["yield_strength"]
    check_range("is456", f, fy, CALC_ID)
    cap = read_cap(v, CALC_ID)
    d, h, size = cap.d, cap.h, cap.diameter

    def share(outside: float) -> float:
        return min(max(outside / size + 0.5, 0.0), 1.0)

    def spread(k: int) -> float:
        # moment in the middle with the loads spread at 45 degrees to half the height of the cap
        best = 0.0
        for side in (1.0, -1.0):
            total = 0.0
            for place, load in cap.piles:
                low, high = side * place[k] - (size + h) / 2.0, side * place[k] + (size + h) / 2.0
                if high > 0.0:
                    start = max(low, 0.0)
                    total += load / (high - low) * (high**2 - start**2) / 2.0
            best = max(best, total - cap.load * (cap.column[k] + h) / 8.0)
        return best

    result, uses = {}, {}
    for k, name in ((0, "x"), (1, "y")):
        wide, face = cap.sides[1 - k], cap.column[k] / 2.0
        at_face, middle = cap.moment(k, face), spread(k)
        moment = max(at_face, middle)
        first = bending_steel("is456", f, fy, moment, wide, d, CALC_ID) if moment > 0.0 else 0.0
        steel = max(first, slab_minimum_steel("is456", f, fy, wide, d, h))
        strength = slab_shear_strength("is456", f, 100.0 * steel / (wide * d), d, h)[0]
        force = max(sum(r * share(s * p[k] - face - d) for p, r in cap.piles) for s in (1.0, -1.0))
        uses[f"shear_use_{name}"] = 100.0 * force / (wide * d * strength)
        result |= {
            f"steel_{name}": steel,
            f"moment_{name}": at_face / 1e6,
            f"spread_moment_{name}": middle / 1e6,
            f"shear_{name}": force / 1000.0,
            f"shear_strength_{name}": strength,
        }
    basic = 0.25 * math.sqrt(f)
    around = 2.0 * (cap.column[0] + cap.column[1]) + 4.0 * d
    punch = sum(r * share(max(abs(p[k]) - (cap.column[k] + d) / 2.0 for k in (0, 1))) for p, r in cap.piles)
    strength = min(0.5 + min(cap.column) / max(cap.column), 1.0) * basic
    uses["column_use"] = 100.0 * punch / (around * d * strength)
    ring, single = size + d, []
    for place, load in cap.piles:
        ex, ey = (cap.sides[k] / 2.0 - abs(place[k]) for k in (0, 1))
        length = min(math.pi * ring, math.pi * ring / 2.0 + 2.0 * min(ex, ey), math.pi * ring / 4.0 + ex + ey)
        single.append((100.0 * load / (length * d * basic), length))
    uses["pile_use"], length = max(single)
    top = max(uses.values())
    if top > 100.0 * (1.0 + 1e-9):
        ctx.warn(
            "shear_too_high",
            f"The shear uses {top:.4g} % of the strength without stirrups: make the cap thicker or add bending steel.",
        )
    over = min(cap.sides[k] / 2.0 - abs(p[k]) - size / 2.0 for p, _ in cap.piles for k in (0, 1))
    if over < 150.0 * (1.0 - 1e-9):
        ctx.warn("small_overhang", f"The cap reaches {over:.4g} mm past the outer pile and needs 150 mm (6.12.5).")
    if punch < 0.5 * cap.load:
        ctx.warn(
            "deep_cap",
            "Most of the load goes straight into the piles near the column. Check a truss as well (mechanical/C-7105).",
        )
    return {
        "utilization": top,
        **uses,
        **result,
        "punching_force": punch / 1000.0,
        "column_perimeter": around,
        "punching_strength": strength,
        "pile_perimeter": length,
        "overhang": over,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Pile cap: bending, shear and punching (IS 2911, IS 456)",
        version="1.0.0",
        summary="Steel in both directions, one-way shear with only part of the load for piles near the section, and punching of the column and of single piles, to IS 2911 (Part 1), 6.12, and IS 456:2000, 34.2.4.",
        keywords=(
            "design a pile cap to the Indian code",
            "pile cap Indian code",
            "pile cap",
            "IS 456",
            "IS 2911",
            "limit state",
            "punching shear",
            "one-way shear",
            "pile reaction",
            "load dispersion",
            "桩承台",
            "印度规范承台",
            "承台受剪",
            "承台冲切",
            "桩反力折减",
            "承台配筋",
        ),
        inputs=(
            *CAP_INPUTS,
            positive("concrete_strength", "Cube strength of the concrete.", "MPa", "f_ck"),
            YIELD_STRENGTH,
        ),
        outputs=(
            Output("utilization", "Largest use of the shear strength.", "percent", "η"),
            Output("shear_use_x", "Use of the strength on the section across x.", "percent", "η_x"),
            Output("shear_use_y", "The same across y.", "percent", "η_y"),
            Output("column_use", "Punching around the column.", "percent", "η_c"),
            Output("pile_use", "Punching around the pile that decides.", "percent", "η_p"),
            Output("steel_x", "Steel of the bars along x, over the width of the cap.", "mm**2", "A_sx"),
            Output("steel_y", "Steel of the bars along y.", "mm**2", "A_sy"),
            Output("moment_x", "Moment at the column face across x.", "kN*m", "M_x"),
            Output("moment_y", "The same across y.", "kN*m", "M_y"),
            Output("spread_moment_x", "Moment in the middle with the loads spread at 45°, across x.", "kN*m", "M_ox"),
            Output("spread_moment_y", "The same across y.", "kN*m", "M_oy"),
            Output("shear_x", "Shear at d from the column across x.", "kN", "V_x"),
            Output("shear_y", "The same across y.", "kN", "V_y"),
            Output("shear_strength_x", "Shear strength for the bars along x.", "MPa", "τ_cx"),
            Output("shear_strength_y", "The same for the bars along y.", "MPa", "τ_cy"),
            Output("punching_force", "Load that punches around the column.", "kN", "V_p"),
            Output("column_perimeter", "Perimeter at d/2 from the column.", "mm", "b_0"),
            Output("punching_strength", "Punching strength around the column.", "MPa", "τ_p"),
            Output("pile_perimeter", "Perimeter around the pile that decides.", "mm", "b_p"),
            Output("overhang", "Smallest distance from a pile to the edge of the cap.", "mm", "e_o"),
        ),
        formulas=(
            "share of a pile = t/d_p + 0.5, from 0 to 1, t: centre beyond the section",
            "V_x = Σ share·R_i at c_1/2 + d, η_x = V_x/(B·d·τ_cx)",
            "M_x = Σ R_i·(x_i − c_1/2)",
            "M_ox: pile loads on x_i ± (d_p + h)/2, column load on ± (c_1 + h)/2, moment at x = 0",
            "A_sx from the larger of M_x and M_ox, at least 0.12 % of B·h (Fe 415, Fe 500)",
            "V_p = Σ share·R_i at d/2 from the column, b_0 = 2·(c_1 + c_2) + 4·d",
            "τ_p = min(0.5 + β, 1)·0.25·√f_ck, β = short over long side",
            "pile: R_i/(b_p·d) ≤ 0.25·√f_ck",
            "b_p = min(π·(d_p + d), π·(d_p + d)/2 + 2·e, π·(d_p + d)/4 + e_x + e_y)",
        ),
        assumptions=(
            "The column stands in the middle of the cap, and the loads are factored (limit state method).",
            "IS 2911 lets the loads spread at 45° to half the height of the cap. The larger of the moment at the column face and of this moment sizes the bars.",
            "For the perimeter of a pile at an edge or a corner the shortest of the three lines is used.",
        ),
        limitations=(
            SCOPE,
            "The rise of the shear strength close to a support (IS 456, 40.5) is not used.",
            "The cap needs 60 mm of cover, and the piles reach 75 mm into it (6.12.6 and 6.12.7).",
            "Column moments must already be in the pile loads (mechanical/C-6001).",
        ),
        sources=(
            is2911("6.12", "Spread of the loads, overhang and cover of a pile cap."),
            is456("31.6.3, 34.2.3, 34.2.4 and 40.2", "Critical sections, share of the piles and shear strengths."),
        ),
        related=(
            "mechanical/C-7101",
            "mechanical/C-7103",
            "mechanical/C-4307",
            "mechanical/C-7105",
        ),
        formula=_formula,
    )
)

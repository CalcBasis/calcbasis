"""mechanical/C-5301 — Punching of a raft below an inner, edge or corner column (ACI 318-95)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._codes import PSI, aci318, check_range, root_psi
from ._codes import SCOPE_CODES as SCOPE
from ._gb import not_negative, positive, zero

CALC_ID = "mechanical/C-5301"
_FACTOR = {"inner": 40.0, "edge": 30.0, "corner": 20.0}


def _formula(v, ctx):
    f, d, h, where = v["concrete_strength"], v["effective_depth"], v["height"], v["column_place"]
    check_range("aci318_95", f, None, CALC_ID)
    if d >= h:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_depth must be below height.",
            hint="effective_depth is measured to the centre of the bars.",
        )
    c1, c2 = v["column_x"], v["column_x"] if v["column_y"] is None else v["column_y"]
    out = [v["edge_distance_x"], v["edge_distance_y"]]
    wanted = {"inner": 0, "edge": 1, "corner": 2}[where]
    for i, name in enumerate(("edge_distance_x", "edge_distance_y")):
        if i < wanted and out[i] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a column at the {where} needs {name}.",
                hint="Distance from the column face to the edge of the raft. Use 0 when they are flush.",
            )
        if i >= wanted and out[i] is not None:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: {name} does not belong to a column of the kind {where}.",
                hint="An edge column has its free edge in x, a corner column in x and y.",
            )
    # legs of the critical section, lengths from the inner face line
    free = [i < wanted for i in (0, 1)]
    b = [c + (d / 2.0 + out[i] if free[i] else d) for i, c in enumerate((c1, c2))]
    # counts of the sides that run along x and along y
    along_x, along_y = 1 if free[1] else 2, 1 if free[0] else 2
    around = along_x * b[0] + along_y * b[1]
    area = around * d
    # from the inner corner: centre of the section, of the column and of the area inside
    middle = [
        along_x * b[0] ** 2 / 2.0 / around if free[0] else b[0] / 2.0,
        along_y * b[1] ** 2 / 2.0 / around if free[1] else b[1] / 2.0,
    ]
    inside = b[0] * b[1]
    force = v["column_load"] * 1e3 - v["soil_pressure"] / 1e3 * inside
    if force <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the soil inside the critical section carries the whole column load.",
            hint="Nothing punches. Check the pressure and the column load.",
        )
    stress = force / area
    result, moved = {}, 0.0
    for i, c, name in ((0, c1, "x"), (1, c2, "y")):
        counts, others = (along_x, along_y) if i == 0 else (along_y, along_x)
        near = middle[i]
        polar = counts * (d * b[i] ** 3 / 12.0 + b[i] * d**3 / 12.0 + b[i] * d * (b[i] / 2.0 - near) ** 2)
        polar += b[1 - i] * d * near**2 + (others - 1) * b[1 - i] * d * (b[i] - near) ** 2
        share = 1.0 - 1.0 / (1.0 + 2.0 / 3.0 * math.sqrt(b[i] / b[1 - i]))
        # moment about the centre of the section, positive when it presses the inner side down
        moment = v[f"moment_{name}"] * 1e6
        moment += v["column_load"] * 1e3 * (near - (c + d) / 2.0) - v["soil_pressure"] / 1e3 * inside * (
            near - b[i] / 2.0
        )
        far = near if moment >= 0.0 else b[i] - near
        moved += share * abs(moment) * far / polar
        result |= {
            f"transfer_moment_{name}": moment / 1e6,
            f"shear_share_{name}": share,
            f"polar_property_{name}": polar,
            f"bending_moment_{name}": (1.0 - share) * abs(moment) / 1e6,
        }
    stress += moved
    factor = min(4.0, 2.0 + 4.0 * min(c1, c2) / max(c1, c2), _FACTOR[where] * d / around + 2.0)
    strength = 0.85 * factor * root_psi(f) * PSI
    use = 100.0 * stress / strength
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn(
            "shear_too_high",
            f"The shear uses {use:.4g} % of the strength: make the raft thicker or the concrete stronger.",
        )
    if d < 152.4 * (1.0 - 1e-9):
        ctx.warn("too_thin", "The raft needs at least 152 mm (6 in) above its bottom steel (15.7).")
    for i in range(wanted):
        if out[i] >= max(4.0 * h, 2.0 * d) * (1.0 - 1e-9):
            ctx.warn(
                "edge_far_away",
                "The free edge is far from the column. Check the column as inner too; the smaller strength decides.",
            )
            break
    return {
        "utilization": use,
        "shear_stress": stress,
        "shear_strength": strength,
        "direct_stress": force / area,
        "punching_force": force / 1e3,
        "perimeter": around,
        "strength_factor": factor,
        **result,
        "bending_width_x": c2 + 3.0 * h,
        "bending_width_y": c1 + 3.0 * h,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Punching of a raft below an inner, edge or corner column (ACI 318-95)",
        version="1.0.0",
        summary="Two-way shear of a raft or combined footing around a column in the middle, at an edge or at a corner, with moments in both directions, to ACI 318-95, 11.12 and 15.10.",
        keywords=(
            "raft punching",
            "mat foundation",
            "edge column",
            "corner column",
            "unbalanced moment",
            "two-way shear",
            "critical section",
            "polar moment",
            "ACI 318",
            "筏板冲切",
            "边柱冲切",
            "角柱冲切",
            "不平衡弯矩",
            "美标筏板",
            "临界截面",
        ),
        inputs=(
            Param(
                "column_place",
                "Place of the column on the raft: inside, at one edge (free edge in x) or at a corner.",
                kind="choice",
                choices=("inner", "edge", "corner"),
            ),
            positive("column_load", "Factored load of the column.", "kN", "N_u"),
            Param(
                "moment_x",
                "Factored moment at the column centre along x, positive when it presses the inner side of the raft down.",
                unit="kN*m",
                symbol="M_x",
                default=0.0,
                default_reason="no moment in the column",
            ),
            Param(
                "moment_y",
                "The same along y.",
                unit="kN*m",
                symbol="M_y",
                default=0.0,
                default_reason="no moment in the column",
            ),
            zero(
                "soil_pressure",
                "Factored soil pressure below the column, without the weight of the raft. It takes part of the load away.",
                "kPa",
                "q_u",
                "leaving it out is on the safe side for an inner column",
            ),
            positive("column_x", "Side of the column along x, towards the free edge of an edge column.", "mm", "c_1"),
            positive("column_y", "Side of the column along y. Leave out for a square column.", "mm", "c_2", False),
            not_negative("edge_distance_x", "From the column face to the free edge in x.", "mm", "a_x", False),
            not_negative(
                "edge_distance_y", "From the column face to the free edge in y, at a corner.", "mm", "a_y", False
            ),
            positive("height", "Thickness of the raft.", "mm", "h"),
            positive("effective_depth", "Mean effective depth.", "mm", "d"),
            positive("concrete_strength", "Cylinder strength of the concrete.", "MPa", "f_c"),
        ),
        outputs=(
            Output("utilization", "Shear stress over the strength.", "percent", "η"),
            Output("shear_stress", "Largest shear stress, with the moments.", "MPa", "v_u"),
            Output("shear_strength", "Two-way design strength.", "MPa", "v_c"),
            Output("direct_stress", "Part of the stress from the force alone.", "MPa", "v_0"),
            Output("punching_force", "Load that the critical section carries.", "kN", "V_u"),
            Output("perimeter", "Length of the critical section.", "mm", "b_0"),
            Output("strength_factor", "Factor on √f_c in psi.", "1", "k_c"),
            Output("transfer_moment_x", "Moment about the centre of the critical section along x.", "kN*m", "M_gx"),
            Output("transfer_moment_y", "The same along y.", "kN*m", "M_gy"),
            Output("shear_share_x", "Part of this moment that goes over in shear, along x.", "1", "γ_x"),
            Output("shear_share_y", "The same along y.", "1", "γ_y"),
            Output("polar_property_x", "Property of the critical section along x.", "mm**4", "J_x"),
            Output("polar_property_y", "The same along y.", "mm**4", "J_y"),
            Output("bending_moment_x", "Part that the bars near the column take in bending, along x.", "kN*m", "M_bx"),
            Output("bending_moment_y", "The same along y.", "kN*m", "M_by"),
            Output("bending_width_x", "Width in which these bars along x must lie.", "mm", "w_x"),
            Output("bending_width_y", "The same along y.", "mm", "w_y"),
        ),
        formulas=(
            "inner: b_1 = c_1 + d, free edge: b_1 = c_1 + d/2 + a_x, b_2 in the same way",
            "b_0 = n_x·b_1 + n_y·b_2, n = 1 or 2 sides",
            "V_u = N_u − q_u·b_1·b_2",
            "M_gx = M_x + N_u·(e_1 − (c_1 + d)/2) − q_u·b_1·b_2·(e_1 − b_1/2)",
            "e_1 = n_x·b_1²/(2·b_0) at a free edge, else b_1/2",
            "J_x = n_x·(d·b_1³/12 + b_1·d³/12 + b_1·d·(b_1/2 − e_1)²) + b_2·d·e_1² + (n_y − 1)·b_2·d·(b_1 − e_1)²",
            "γ_x = 1 − 1/(1 + 2/3·√(b_1/b_2))",
            "v_u = V_u/(b_0·d) + γ_x·M_gx·e_1/J_x + γ_y·M_gy·e_2/J_y",
            "v_c = 0.85·k_c·√f_c, k_c = min(4, 2 + 4/β_c, α_s·d/b_0 + 2)",
            "α_s = 40 inner, 30 edge, 20 corner, w_x = c_2 + 3·h",
        ),
        assumptions=(
            "The stress changes in a straight line over the critical section (11.12.6.2).",
            "The stresses from both moments are added at one corner. That is on the safe side.",
            "The loads are factored and the weight of the raft is left out.",
        ),
        limitations=(
            SCOPE,
            "The direct design method for slabs must not be used for rafts and combined footings (15.10.2). Take the moments and pressures from an analysis.",
            "Openings near the column and stirrups are not covered.",
            "Check one-way shear as well, for example with mechanical/C-4202.",
        ),
        sources=(
            aci318(
                "11.12.1.2, 11.12.2.1, 11.12.6, 13.5.3.2 and 15.10",
                "Shear around a column with moment transfer, rules for rafts.",
            ),
        ),
        related=(
            "mechanical/C-4202",
            "mechanical/C-7101",
            "mechanical/C-5102",
            "mechanical/C-4302",
        ),
        formula=_formula,
    )
)

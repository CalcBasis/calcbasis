"""mechanical/C-5102 — Punching of a flat raft below a column with a moment (GB 50007)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50007, gb55003, jgj6, positive, punching_depth_factor, zero
from ._raft_slab import depth_in_metres, inner_section, shear_share

CALC_ID = "mechanical/C-5102"
SCOPE = "Follows GB 50007-2011, 8.4.7 and Appendix P, and JGJ 6-2011, 6.2.2."


def _formula(v, ctx):
    place, hc, bc = v["column_place"], v["column_length"], v["column_width"]
    _, h0 = depth_in_metres(v, CALC_ID)
    load, p, own = v["load"], v["net_pressure"], v["column_moment"]
    a1, a2 = v["overhang"], v["side_overhang"]
    if (place == "interior" and (a1 or a2)) or (place == "edge" and a2):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: this overhang does not belong to an {place} column.",
            hint="overhang is for edge and corner columns, side_overhang only for corner columns.",
        )
    if a1 > (h0 + 0.5 * bc) * (1.0 + 1e-9) or a2 > (h0 + 0.5 * hc) * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the raft reaches so far past the column that the column counts as an inner one.",
            hint="Choose column_place interior.",
        )
    if place == "interior":
        c1, c2 = hc + h0, bc + h0
        perimeter, inertia, reach = inner_section(c1, c2, h0)
        soil = p * (hc + 2.0 * h0) * (bc + 2.0 * h0)
        raised, turning = 1.0, own
    else:
        c1 = a1 + hc + h0 / 2.0
        if place == "edge":
            c2, legs, raised = bc + h0, 2.0, 1.1
        else:
            c2, legs, raised = a2 + bc + h0 / 2.0, 1.0, 1.2
        perimeter = legs * c1 + c2
        mid = legs * c1**2 / 2.0 / perimeter
        reach = c1 - mid
        inertia = legs * (c1 * h0**3 / 12.0 + c1**3 * h0 / 12.0 + c1 * h0 * (c1 / 2.0 - mid) ** 2) + c2 * h0 * mid**2
        soil = p * c1 * c2
        turning = load * (reach - a1 - hc / 2.0) - soil * (reach - c1 / 2.0) + own
    force = load - soil
    if force <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the ground inside the critical section carries the whole load.",
            hint="Check load and net_pressure. The column then does not punch through the raft.",
        )
    share = shear_share(c1, c2)
    even = raised * force / (perimeter * h0)
    turned = share * abs(turning) * reach / inertia
    ratio = min(max(max(hc, bc) / min(hc, bc), 2.0), 4.0)
    depth = punching_depth_factor(v["height"])
    strength = 0.7 * (0.4 + 1.2 / ratio) * depth * v["tensile_strength"]
    if v["combination"] == "earthquake":
        strength /= 0.85
    stress = (even + turned) / 1000.0
    use = 100.0 * stress / strength
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn(
            "punching_exceeded",
            f"The shear stress uses {use:.4g} % of the strength. Make the raft thicker, or add a column base or punching steel.",
        )
    if v["height"] < 500.0:
        ctx.warn("raft_too_thin", "A flat raft must be at least 500 mm thick (8.4.7).")
    return {
        "utilization": use,
        "max_stress": stress,
        "strength": strength,
        "stress_by_load": even / 1000.0,
        "stress_by_moment": turned / 1000.0,
        "punching_force": raised * force,
        "unbalanced_moment": abs(turning),
        "shear_share": share,
        "perimeter": perimeter,
        "section_length": c1,
        "section_width": c2,
        "edge_distance": reach,
        "section_inertia": inertia,
        "side_ratio": ratio,
        "depth_factor": depth,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Punching of a flat raft below a column with a moment (GB 50007)",
        version="1.0.0",
        summary="Largest shear stress around an inner, edge or corner column on a flat raft, from the load and the unbalanced moment, against the punching strength of GB 50007-2011, 8.4.7 and Appendix P.",
        keywords=(
            "raft punching",
            "punching shear",
            "unbalanced moment",
            "edge column",
            "corner column",
            "flat raft",
            "critical section",
            "筏板冲切",
            "柱下冲切",
            "不平衡弯矩",
            "边柱",
            "角柱",
            "冲切临界截面",
            "平板式筏基",
            "GB 50007",
        ),
        inputs=(
            Param(
                "column_place",
                "Place of the column on the raft. edge: the free edge runs across the direction of the moment.",
                kind="choice",
                choices=("interior", "edge", "corner"),
                default="interior",
                default_reason="a column with raft all around it",
            ),
            positive("load", "Design axial load of the column.", "kN", "N"),
            positive(
                "net_pressure",
                "Net design pressure of the ground, without the weight of the raft and of the fill on it.",
                "kPa",
                "p_n",
            ),
            Param(
                "column_moment",
                "Design moment at the foot of the column. For edge and corner columns it is positive when it pushes the outer edge down.",
                unit="kN*m",
                symbol="M_c",
                default=0.0,
                default_reason="no moment in the column",
            ),
            positive("column_length", "Side of the column in the direction of the moment.", "m", "h_c"),
            positive("column_width", "Side of the column across the moment.", "m", "b_c"),
            positive("height", "Thickness of the raft.", "mm", "h"),
            positive("effective_depth", "Effective depth of the raft.", "mm", "h_0"),
            positive("tensile_strength", "Design tensile strength of the concrete (GB/T 50010).", "MPa", "f_t"),
            zero(
                "overhang",
                "Raft beyond the outer face of an edge or corner column, in the direction of the moment.",
                "m",
                "a_1",
                "the column stands flush with the edge of the raft",
            ),
            zero(
                "side_overhang",
                "Raft beyond the other outer face of a corner column.",
                "m",
                "a_2",
                "the column stands flush with the edge of the raft",
            ),
            Param(
                "combination",
                "Combination of the loads: basic, or with an earthquake.",
                kind="choice",
                choices=("basic", "earthquake"),
                default="basic",
                default_reason="loads without an earthquake",
            ),
        ),
        outputs=(
            Output("utilization", "Largest shear stress over the strength.", "percent", "η"),
            Output("max_stress", "Largest shear stress on the critical section.", "MPa", "τ_max"),
            Output("strength", "Stress that the concrete carries.", "MPa", "τ_R"),
            Output("stress_by_load", "Part of the stress from the load.", "MPa", "τ_F"),
            Output("stress_by_moment", "Part of the stress from the moment.", "MPa", "τ_M"),
            Output(
                "punching_force",
                "Load less the pressure of the ground inside, with the factor for edge and corner columns.",
                "kN",
                "F_l",
            ),
            Output("unbalanced_moment", "Moment about the centre of the critical section.", "kN*m", "M_unb"),
            Output("shear_share", "Part of the moment that shear carries.", "1", "α_s"),
            Output("perimeter", "Length of the critical section.", "m", "u_m"),
            Output("section_length", "Side of the critical section along the moment.", "m", "c_1"),
            Output("section_width", "Side across the moment.", "m", "c_2"),
            Output("edge_distance", "From the centre of the critical section to its most stressed edge.", "m", "c_AB"),
            Output("section_inertia", "Polar second moment of the critical section.", "m**4", "I_s"),
            Output("side_ratio", "Long side of the column over the short one, between 2 and 4.", "1", "β_s"),
            Output("depth_factor", "Factor for thick rafts.", "1", "β_hp"),
        ),
        formulas=(
            "τ_max = F_l/(u_m·h_0) + α_s·M_unb·c_AB/I_s",
            "τ_R = 0.7·(0.4 + 1.2/β_s)·β_hp·f_t, over 0.85 with an earthquake",
            "α_s = 1 − 1/(1 + 2/3·√(c_1/c_2))",
            "interior: c_1 = h_c + h_0, c_2 = b_c + h_0, u_m = 2·(c_1 + c_2)",
            "interior: I_s = c_1·h_0³/6 + c_1³·h_0/6 + c_2·h_0·c_1²/2",
            "interior: F_l = N − p_n·(h_c + 2·h_0)·(b_c + 2·h_0), c_AB = c_1/2",
            "edge: c_1 = a_1 + h_c + h_0/2, c_2 = b_c + h_0, n = 2, k = 1.1",
            "corner: c_1 as edge, c_2 = a_2 + b_c + h_0/2, n = 1, k = 1.2",
            "edge, corner: u_m = n·c_1 + c_2, X = n·c_1²/(2·u_m), c_AB = c_1 − X",
            "I_s = n·(c_1·h_0³/12 + c_1³·h_0/12 + c_1·h_0·(c_1/2 − X)²) + c_2·h_0·X²",
            "F_l = k·(N − P), P = p_n·c_1·c_2",
            "M_unb = |N·(c_AB − a_1 − h_c/2) − P·(c_AB − c_1/2) + M_c|",
        ),
        assumptions=(
            "The shear stress from the moment grows in a straight line from the centre of the critical section.",
            "The pressure of the ground is even below the column.",
        ),
        limitations=(
            SCOPE,
            "One direction of moment at a time. For a corner column, and for moments both ways, check each direction.",
            "An edge column with a moment along the free edge is not covered.",
            "The strength counts no punching steel.",
            "GB 55003-2021, 6.3.1, now makes the punching check mandatory in place of GB 50007, 8.4.6.",
        ),
        sources=(
            gb50007(
                "8.4.7 and Appendix P",
                "Stress, strength and critical sections; the commentary gives the moment of edge columns and the earthquake case.",
            ),
            jgj6(
                "6.2.2 and Appendix D",
                "The same rules. Equation D.0.1-17 gives the centre of the section of a corner column.",
            ),
            gb55003("6.3.1", "A flat raft must resist punching."),
        ),
        related=(
            "mechanical/C-5103",
            "mechanical/C-5104",
            "mechanical/C-4101",
            "mechanical/C-5106",
        ),
        formula=_formula,
    )
)

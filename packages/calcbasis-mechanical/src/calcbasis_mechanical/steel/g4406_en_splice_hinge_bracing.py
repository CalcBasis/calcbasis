"""mechanical/G-4406 — local bracing forces at splices and at plastic hinges, EN 1993-1-1 5.3.3(4) and 6.3.5.2."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-4406"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
LOCATIONS = ("splice", "plastic_hinge")

EN_1993 = Source(
    title="EN 1993-1-1:2005, Eurocode 3: Design of steel structures, part 1-1",
    publisher="CEN",
    license_status="method_cited",
    section="5.3.3(1), (3), (4), (5), Figure 5.7; 6.3.5.2(3), (4), (5)",
    note="α_m = √(0.5(1 + 1/m)). At splices of beams or compression members the bracing system resists a local "
    "force α_m·N_Ed/100 from each spliced member (Figure 5.7: Φ = α_m·Φ_0, Φ_0 = 1/200, 2ΦN_Ed = α_m·N_Ed/100), "
    "transmitted to the adjacent restraint points; external loads are added but the imperfection forces of 5.3.3(1) "
    "may be omitted. For a beam N_Ed = M_Ed/h (5.14). At rotated plastic hinges the bracing system also resists "
    "Q_m = 1.5·α_m·N_f,Ed/100 at each stabilized member (6.67), N_f,Ed being the force in the compressed flange; the "
    "connection of the compression flange to the restraint resists at least 2.5 % of N_f,Ed, without other loads; "
    "the restraint may be within h/2 of the hinge. Method cited; text not reproduced. Checked against the text of "
    "EN 1993-1-1:2005 (BS EN copy with the corrigenda) on 2026-12-19; clause numbers differ in the 2022 edition.",
)


def _formula(v, ctx):
    loc, m = v["location"], v["members"]
    if loc not in LOCATIONS:
        raise CalcError("invalid_value", "location is not recognised.", hint="Use splice or plastic_hinge.")
    force = v["axial_force"]
    if force is None:
        if v["design_moment"] is None or v["depth"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: give the axial force, or the beam moment and depth for N = M_Ed/h. No result is returned.",
                hint="For a plastic hinge the force is the compression flange force N_f,Ed.",
            )
        force = v["design_moment"] / (v["depth"] / 1000.0)
    alpha_m = math.sqrt(0.5 * (1.0 + 1.0 / m))
    out = {"member_factor": alpha_m, "force_used": force}
    if loc == "splice":
        local = alpha_m * force / 100.0
        out["local_force"] = local
        out["kink_angle"] = alpha_m / 200.0
        out["total_local_force"] = local * m
    else:
        local = 1.5 * alpha_m * force / 100.0
        out["local_force"] = local
        out["total_local_force"] = local * m
        out["flange_connection_force"] = 0.025 * force
        if v["depth"] is not None:
            out["restraint_distance"] = v["depth"] / 2.0
    if v["bracing_resistance"] is not None:
        out["utilization"] = out["total_local_force"] / v["bracing_resistance"]
        if out["utilization"] > 1.0:
            ctx.warn(
                "resistance_exceeded", f"The local forces are {out['utilization']:.2f} times the resistance given."
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Local bracing forces at splices and plastic hinges (EN 1993-1-1 5.3.3(4), 6.3.5.2)",
        version="1.0.0",
        summary=(
            "Local forces a bracing system has to take where compression members or beams are spliced "
            "(α_m·N_Ed/100 per member, EN 1993-1-1 5.3.3(4)) and at rotated plastic hinges (Q_m = 1.5·α_m·N_f,Ed/100, "
            "6.3.5.2(5)), with the 2.5 % force for the connection of the compression flange to its restraint."
        ),
        keywords=(
            "EN 1993-1-1 5.3.3(4)",
            "6.3.5.2",
            "bracing force at splice",
            "plastic hinge restraint force",
            "Qm 1.5 alpha_m",
            "2.5 % flange force",
            "欧标",
            "拼接处支撑力",
            "塑性转动截面支撑",
            "受压翼缘侧向支撑",
        ),
        inputs=(
            Param("location", "splice or plastic_hinge.", kind="choice", choices=LOCATIONS),
            Param(
                "axial_force",
                "Splice: compression force N_Ed in each spliced member. Plastic hinge: force N_f,Ed in the compressed "
                "flange.",
                unit="kN",
                symbol="N_Ed",
                required=False,
                **_POS,
            ),
            Param(
                "design_moment",
                "Beam moment M_Ed, used as N = M_Ed/h when no force is given.",
                unit="kN*m",
                symbol="M_Ed",
                required=False,
                **_POS,
            ),
            Param("depth", "Overall depth h of the beam.", unit="mm", symbol="h", required=False, **_POS),
            Param(
                "members",
                "Number m of members braced by the system at that point.",
                unit="1",
                symbol="m",
                default=1.0,
                default_reason="one member, no reduction (α_m = 1)",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "bracing_resistance",
                "Resistance of the bracing at that point, to check against. Optional.",
                unit="kN",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("local_force", "Local force from one member: α_m·N_Ed/100 (splice) or Q_m (plastic hinge).", "kN"),
            Output("total_local_force", "m times the local force.", "kN"),
            Output(
                "flange_connection_force",
                "2.5 % of N_f,Ed for the flange-to-restraint connection (plastic hinge).",
                "kN",
            ),
            Output("restraint_distance", "h/2, the largest distance of the restraint from the hinge.", "mm"),
            Output("utilization", "Total local force / bracing resistance.", "1"),
            Output("member_factor", "α_m = √(0.5(1 + 1/m)).", "1", "α_m", intermediate=True),
            Output("force_used", "N_Ed or M_Ed/h used.", "kN", intermediate=True),
            Output("kink_angle", "Φ = α_m/200 at the splice.", "1", "Φ", intermediate=True),
        ),
        formulas=(
            "α_m = √(0.5(1 + 1/m));   beam: N_Ed = M_Ed/h",
            "splice: local force = α_m·N_Ed/100 = 2ΦN_Ed,   Φ = α_m/200",
            "plastic hinge: Q_m = 1.5·α_m·N_f,Ed/100;   flange connection ≥ 0.025·N_f,Ed",
        ),
        assumptions=(
            "Taking all m members as spliced, or hinged, at the same point gives the total local force.",
            "External loads on the bracing are added by the user (5.3.3(5)); the 2.5 % connection force is not combined "
            "with other loads.",
        ),
        limitations=(
            "The distributed imperfection force q_d of 5.3.3(1) is G-4405.",
            "Plastic hinge clauses are marked B in the standard (buildings).",
        ),
        sources=(EN_1993,),
        related=("mechanical/G-4405", "mechanical/G-4503", "mechanical/G-4401"),
        formula=_formula,
    )
)

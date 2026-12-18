"""mechanical/G-2003 — strength of an axially tensioned member, GB 50017 clause 7.1.1."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-2003"

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures",
    publisher="MOHURD",
    license_status="method_cited",
    section="7.1.1",
    note="Gross-section yielding N/A ≤ f and net-section fracture N/A_n ≤ 0.7·f_u; for friction-type "
    "high-strength bolted connections the net-section force is reduced by (1 − 0.5·n_1/n) for the load "
    "already passed by friction ahead of the holes. Method cited; text not reproduced. "
    "Checked against a public online copy of the text of GB 50017-2017 on 2026-12-18.",
)


def _formula(v, ctx):
    area, f = v["area"], v["design_strength"]
    a_net, fu = v["net_area"], v["ultimate_strength"]
    n, n1 = v["bolts_total"], v["bolts_first_row"]
    if (a_net is None) != (fu is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: net_area and ultimate_strength go together for the net-section check; one was given "
            "without the other.",
            hint="Give both for a member with holes, or neither for a member without holes.",
        )
    if (n is None) != (n1 is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: bolts_total and bolts_first_row go together; one was given without the other.",
            hint="Give both for a friction-type high-strength bolted connection, or neither.",
        )
    gross = area * f / 1000.0
    out = {"gross_capacity": gross, "capacity": gross}
    factor = 1.0
    if n is not None:
        if a_net is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the bolt counts only affect the net-section check, which needs net_area and "
                "ultimate_strength.",
                hint="Add net_area and ultimate_strength, or leave the bolt counts out.",
            )
        if n1 > n:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID} does not apply to these inputs: {n1:g} bolts in the checked row cannot exceed the "
                f"{n:g} bolts on one side of the joint. No result is returned.",
                hint="bolts_total is the number of bolts on one side of the joint; bolts_first_row is how "
                "many of them are in the section checked.",
            )
        factor = 1.0 - 0.5 * n1 / n
    if a_net is not None:
        if a_net > area:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID} does not apply to these inputs: the net area ({a_net:g} mm²) is larger than the "
                f"gross area ({area:g} mm²). No result is returned.",
                hint="net_area is the gross area less the holes.",
            )
        net = 0.7 * fu * a_net / factor / 1000.0
        out["net_capacity"] = net
        out["net_force_factor"] = factor
        out["capacity"] = min(gross, net)
        if net < gross:
            ctx.warn("net_section_governs", "Fracture of the net section governs, not yielding of the gross section.")
    force = v["axial_force"]
    if force is not None:
        out["gross_stress"] = force * 1000.0 / area
        if a_net is not None:
            out["net_stress"] = factor * force * 1000.0 / a_net
        out["utilization"] = force / out["capacity"]
        if out["utilization"] > 1.0:
            ctx.warn("strength_not_satisfied", f"The axial force is {out['utilization']:.2f} times the capacity.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Axial tension strength (GB 50017)",
        version="1.0.0",
        summary=(
            "Strength of a steel member in axial tension by GB 50017-2017 clause 7.1.1: yielding of the gross "
            "section, N/A ≤ f, and fracture of the net section at the holes, N/A_n ≤ 0.7·f_u. For a "
            "friction-type high-strength bolted connection the net-section force is reduced for the share "
            "already transferred by friction ahead of the first row of holes. It returns both capacities, the "
            "governing one and, with the force, the stresses and utilization."
        ),
        keywords=(
            "GB 50017",
            "axial tension",
            "tension member strength",
            "net section fracture",
            "gross section yielding",
            "0.7 fu",
            "friction type high strength bolt",
            "国标",
            "钢结构设计标准",
            "轴心受拉",
            "受拉构件",
            "净截面断裂",
            "毛截面屈服",
            "摩擦型高强度螺栓",
            "孔前传力",
        ),
        inputs=(
            Param(
                "area", "Gross cross-sectional area.", unit="mm**2", symbol="A", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "design_strength",
                "Design value f of the steel strength in tension for the grade and thickness group, for example "
                "215 MPa for Q235 up to 16 mm (GB 50017 table 4.4.1). No default: it depends on the steel.",
                unit="MPa",
                symbol="f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "net_area",
                "Net area at the holes. Optional: left out, the member has no holes and only the gross section "
                "is checked.",
                unit="mm**2",
                symbol="A_n",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "ultimate_strength",
                "Minimum tensile strength f_u of the steel, for example 370 MPa for Q235 or 470 MPa for Q355. "
                "Needed with net_area.",
                unit="MPa",
                symbol="f_u",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bolts_total",
                "Friction-type high-strength bolted connection only: number of bolts on one side of the joint.",
                symbol="n",
                required=False,
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "bolts_first_row",
                "Friction-type connection only: number of those bolts in the section checked (the first row).",
                symbol="n_1",
                required=False,
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "axial_force",
                "Design axial tension N. Optional.",
                unit="kN",
                symbol="N",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),  # fmt: skip
        outputs=(
            Output("capacity", "Axial tension the member can carry, the smaller of the two.", "kN", "N_max"),
            Output("gross_capacity", "Gross-section yielding capacity A·f.", "kN"),
            Output("net_capacity", "Net-section fracture capacity (when the net area is given).", "kN"),
            Output("utilization", "N / capacity (when the force is given); must not exceed 1.", "1"),
            Output("gross_stress", "N/A (when the force is given), to compare with f.", "MPa", "σ"),
            Output("net_stress", "Net-section stress (when given), to compare with 0.7·f_u.", "MPa", "σ_n"),
            Output(
                "net_force_factor",
                "1 − 0.5·n_1/n for a friction-type connection, otherwise 1.",
                "1",
                intermediate=True,
            ),
        ),
        formulas=(
            "gross section: σ = N/A ≤ f",
            "net section: σ_n = N/A_n ≤ 0.7·f_u",
            "friction-type high-strength bolts: σ_n = (1 − 0.5·n_1/n)·N/A_n ≤ 0.7·f_u",
            "N_max = min(A·f, 0.7·f_u·A_n/(1 − 0.5·n_1/n))",
        ),
        assumptions=(
            "Concentric tension, with the whole cross-section connected.",
            "For a friction-type connection, half of each first-row bolt's share has passed by friction ahead of the hole.",
        ),
        limitations=(
            "Members connected through part of the section need the effective net area factor of clause 7.1.3.",
            "No slenderness limit (clause 7.4.7) and no block tearing of the connection.",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-2002", "mechanical/G-2302"),
        formula=_formula,
    )
)

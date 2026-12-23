"""mechanical/A-4405 — forces on bracing of aluminium beams and columns (EN 1999-1-1)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, register

from ._en1999 import EN_NOTE, en1999, load, need, outside, positive

CALC_ID = "mechanical/A-4405"


def _formula(v, ctx):
    count, length = v["members"], v["length"]
    if v["force"] is not None:
        force = v["force"]
    else:
        force = need(v, "moment", "Without a force the calculation") / need(v, "depth", "The force in a flange") * 1.0e3
    row = sqrt(0.5 * (1.0 + 1.0 / count))
    bow = row * length / 500.0
    pull = 8.0 * count * force * 1.0e3 / length**2  # load per mm of sideways displacement
    outer = v["external_load"]  # kN/m = N/mm
    if v["bracing_inertia"] is not None:
        give = 5.0 * length**4 / (384.0 * v["bracing_modulus"] * v["bracing_inertia"])
        if pull * give >= 1.0:
            raise outside(CALC_ID, "the bracing is too soft to hold the members.", "Use a stiffer bracing.")
        load_ = pull * (bow + give * outer) / (1.0 - pull * give)
        sag = give * (load_ + outer)
    else:
        sag = v["bracing_deflection"]
        load_ = pull * (bow + sag)
        if sag == 0.0:
            ctx.warn(
                "no_deflection",
                "The bracing is taken as stiff. Enter its inertia or deflection, or use second-order theory.",
            )
    total = load_ + outer
    return {
        "stabilizing_load": load_,
        "bracing_moment": total * length**2 / 8.0e6,
        "bracing_reaction": total * length / 2.0e3,
        "splice_force": row * force * count / 100.0,
        "initial_bow": bow,
        "deflection": sag,
        "member_force": force,
        "member_factor": row,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Forces on the bracing of aluminium beams and columns (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Even load that a bracing must carry to hold a row of aluminium beams or columns in line, by "
            "Eurocode 9, with the deflection of the bracing and the local force at splices."
        ),
        keywords=(
            "bracing force aluminium beams lateral restraint",
            "equivalent stabilizing force q0 aluminum roof bracing",
            "bracing imperfection EN 1999 5.3.3",
            "铝合金 支撑系统 等效力",
            "欧标 铝合金 檩条支撑 稳定力",
        ),
        inputs=(
            positive("members", "Number of members held by the bracing.", "1", "m", whole=True),
            positive("length", "Span of the bracing.", "mm", "L"),
            load(
                "force", "Design compression force in each member or compression flange.", "kN", "N_Ed", required=False
            ),
            load("moment", "Without a force: largest design moment in each beam.", "kN*m", "M_Ed", required=False),
            positive("depth", "Total depth of the beams.", "mm", "h", required=False),
            load(
                "external_load",
                "Other load on the bracing, such as wind.",
                "kN/m",
                "q",
                default=0.0,
                default_reason="No other load.",
            ),
            positive(
                "bracing_inertia", "Second moment of area of the bracing as a beam.", "mm**4", "I_b", required=False
            ),
            positive(
                "bracing_modulus",
                "Elastic modulus of the bracing.",
                "MPa",
                "E_b",
                default=70000.0,
                default_reason="Bracing of aluminium.",
            ),
            load(
                "bracing_deflection",
                "Deflection of the bracing under all its load, if you do not give the inertia.",
                "mm",
                "δ_q",
                default=0.0,
                default_reason="Correct only with second-order theory or a very stiff bracing.",
            ),
        ),
        outputs=(
            Output("stabilizing_load", "Even load from the members on the bracing.", "kN/m", "q_0"),
            Output("bracing_moment", "Largest moment in the bracing with all load.", "kN*m", "M_b"),
            Output("bracing_reaction", "Reaction of the bracing with all load.", "kN", "R_b"),
            Output("splice_force", "Local force where all members are spliced at one point.", "kN", "F_s"),
            Output("initial_bow", "Initial bow of the members.", "mm", "e_0"),
            Output("deflection", "Deflection of the bracing.", "mm", "δ"),
            Output("member_force", "Compression force in one member.", "kN", "N"),
            Output("member_factor", "Factor for the number of members.", "1", "α_m"),
        ),
        formulas=(
            "α_m = √(0.5·(1 + 1/m)), e_0 = α_m·L/500",
            "q_0 = m·N·8·(e_0 + δ)/L², N = N_Ed or M_Ed/h",
            "δ = 5·(q_0 + q)·L⁴/(384·E_b·I_b), or δ_q",
            "M_b = (q_0 + q)·L²/8, R_b = (q_0 + q)·L/2",
            "F_s = α_m·m·N/100",
        ),
        assumptions=("All members carry the same force. The bracing is simply supported over L.",),
        limitations=(
            EN_NOTE,
            (
                "The deflection leaves out the shear flexibility of a truss bracing; make its inertia smaller "
                "to allow for it."
            ),
            "At a splice check the local force with the other loads, but without q_0.",
        ),
        sources=(en1999("5.3.3", "Imperfection for analysis of bracing systems."),),
        related=(
            "mechanical/A-4403",
            "mechanical/A-4404",
            "mechanical/A-3102",
        ),
        formula=_formula,
    )
)

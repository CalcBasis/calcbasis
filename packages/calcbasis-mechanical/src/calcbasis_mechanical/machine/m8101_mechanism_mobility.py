"""mechanical/M-8101 — degrees of freedom of a mechanism (Chebychev-Gruebler-Kutzbach)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/M-8101"

MOBILITY = Source(
    title="Count of freedoms and constraints of a chain of rigid bodies",
    license_status="own_derivation",
    note="Every moving body has 3 freedoms in a plane and 6 in space. A joint that leaves f freedoms takes away 3 - f or 6 - f. "
    "The count is known by the names Chebychev, Gruebler and Kutzbach.",
)


def _count(name: str, text: str, symbol: str) -> Param:
    return Param(
        name, text, symbol=symbol, default=0, default_reason="no such joint", whole=True, hard_min=0, hard_max=100000
    )


def _formula(v, ctx):
    planar = v["motion"] == "planar"
    links = int(v["links"])
    joints = [int(v[f"joints_{k}"]) for k in range(1, 6)]
    if planar and any(joints[2:]):
        raise CalcError(
            "conflicting_inputs",
            f"{CALC_ID}: a joint in a plane leaves one or two freedoms.",
            hint="Leave out joints_3, joints_4 and joints_5, or set motion to spatial.",
        )
    total = sum(joints)
    if total < links - 1:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: {total} joints cannot connect {links} links.",
            hint=f"At least {links - 1} joints are needed. Count the frame as a link and a pin that holds three links as two joints.",
        )
    space = 3 if planar else 6
    freedoms = sum((k + 1) * n for k, n in enumerate(joints))
    count = space * (links - 1 - total) + freedoms
    mobility = count - int(v["idle_freedoms"]) + int(v["redundant_constraints"])
    result = {"mobility": mobility, "count": count, "joints": total, "loops": total - links + 1}
    if mobility < 0:
        ctx.warn(
            "overconstrained",
            f"The count is {mobility}: too many constraints. The parts fit only without errors of length and angle, or the "
            "mechanism moves only because of special dimensions.",
        )
    elif mobility == 0:
        ctx.warn("structure", "The count is 0: this is a fixed structure, unless special dimensions let it move.")
    if v["drives"] is not None and int(v["drives"]) != mobility:
        less = int(v["drives"]) < mobility
        ctx.warn(
            "drives_do_not_match",
            f"{int(v['drives'])} drives for {mobility} freedoms: "
            + ("the motion is not determined." if less else "the drives work against each other."),
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Degrees of freedom of a mechanism",
        version="1.0.0",
        summary="Count of the freedoms of a planar or spatial mechanism from the number of links and joints (Gruebler, Kutzbach).",
        keywords=(
            "mobility",
            "degrees of freedom mechanism",
            "Gruebler",
            "Kutzbach",
            "kinematic chain",
            "机构自由度",
            "运动链",
            "运动副",
        ),
        inputs=(
            Param(
                "motion",
                "Planar: all parts move in parallel planes. Spatial: they move freely in space.",
                kind="choice",
                choices=("planar", "spatial"),
                default="planar",
                default_reason="most linkages are planar",
            ),
            Param("links", "Number of links, the frame included.", symbol="n", whole=True, hard_min=2, hard_max=100000),
            _count("joints_1", "Joints that leave one freedom: pins, sliders, screws.", "j_1"),
            _count("joints_2", "Joints that leave two: cam and gear contacts in a plane, cylindrical joints.", "j_2"),
            _count("joints_3", "Joints that leave three: ball joints, flat faces (spatial only).", "j_3"),
            _count("joints_4", "Joints that leave four: a ball in a groove (spatial only).", "j_4"),
            _count("joints_5", "Joints that leave five: a ball on a face (spatial only).", "j_5"),
            Param(
                "idle_freedoms",
                "Freedoms that do not change the motion, such as a roller turning about its own axis.",
                symbol="f_i",
                default=0,
                default_reason="no idle freedom",
                whole=True,
                hard_min=0,
            ),
            Param(
                "redundant_constraints",
                "Constraints that only repeat others, such as a second guide in line with the first one.",
                symbol="s",
                default=0,
                default_reason="no repeated constraint",
                whole=True,
                hard_min=0,
            ),
            Param("drives", "Number of drives, for a check.", symbol="k", required=False, whole=True, hard_min=0),
        ),
        outputs=(
            Output("mobility", "Degrees of freedom.", "1", "F"),
            Output("count", "The count before idle freedoms and repeated constraints.", "1", "F_0"),
            Output("joints", "Number of joints.", "1", "j"),
            Output("loops", "Number of independent closed loops.", "1", "L"),
        ),
        formulas=(
            "planar: F_0 = 3·(n − 1 − j) + j_1 + 2·j_2, j = j_1 + j_2",
            "spatial: F_0 = 6·(n − 1 − j) + j_1 + 2·j_2 + 3·j_3 + 4·j_4 + 5·j_5",
            "F = F_0 − f_i + s, L = j − n + 1",
        ),
        assumptions=("Links are rigid.", "A pin that joins m links counts as m − 1 joints."),
        limitations=(
            "The count looks only at numbers. Special dimensions, such as parallel cranks of equal length, can move although the "
            "count says they cannot.",
        ),
        sources=(MOBILITY,),
        related=("mechanical/M-8102", "mechanical/M-8104"),
        formula=_formula,
    )
)

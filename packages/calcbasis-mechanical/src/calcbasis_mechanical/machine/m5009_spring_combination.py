"""mechanical/M-5009 — springs in series and in parallel."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive

CALC_ID = "mechanical/M-5009"

SHARING = Source(
    title="Springs in series and in parallel",
    license_status="own_derivation",
    note="Side by side all springs have the same deflection and the rates add. In a row all springs carry the same force "
    "and the deflections add, so the reciprocals of the rates add.",
)


def _formula(v, ctx):
    rows = v["springs"]
    if v["force"] is not None and v["deflection"] is not None:
        raise CalcError(
            "conflicting_inputs",
            f"{CALC_ID}: force and deflection are both given.",
            hint="Give one of them; the other follows from the rate. Leave out both to get only the rate.",
        )
    count = sum(row["count"] for row in rows)
    side_by_side = v["arrangement"] == "parallel"
    if side_by_side:
        total = sum(row["rate"] * row["count"] for row in rows)
    else:
        total = 1.0 / sum(row["count"] / row["rate"] for row in rows)
    result = {"rate": total, "spring_count": count}
    if v["force"] is None and v["deflection"] is None:
        return result
    force = v["force"] if v["force"] is not None else v["deflection"] * total
    travel = force / total
    rates = [row["rate"] for row in rows]
    result["total_force"] = force
    result["total_deflection"] = travel
    result["largest_spring_force"] = max(rates) * travel if side_by_side else force
    result["largest_spring_deflection"] = travel if side_by_side else force / min(rates)
    result["energy"] = force * travel / 2000.0
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Springs in series and parallel",
        version="1.0.0",
        summary=(
            "Total rate of springs side by side or in a row, with the force and the deflection of the spring that gets the most."
        ),
        keywords=(
            "springs in series",
            "springs in parallel",
            "combined spring rate",
            "total stiffness",
            "equivalent spring constant",
            "弹簧串联",
            "弹簧并联",
            "组合刚度",
        ),
        inputs=(
            Param(
                "arrangement",
                "parallel: side by side, all with the same deflection. series: in a row, all with the same force.",
                kind="choice",
                choices=("parallel", "series"),
            ),
            Param(
                "springs",
                "The springs, one row for each different rate.",
                kind="table",
                fields=(
                    positive("rate", "Rate of one spring.", "N/mm", "R_i"),
                    Param(
                        "count",
                        "Number of springs with this rate.",
                        symbol="N_i",
                        default=1.0,
                        default_reason="one spring",
                        hard_min=1.0,
                        whole=True,
                    ),
                ),
            ),
            positive("force", "Force on the whole set.", "N", "F", required=False),
            positive("deflection", "Deflection of the whole set, in place of the force.", "mm", "s", required=False),
        ),
        outputs=(
            Output("rate", "Rate of the whole set.", "N/mm", "R"),
            Output("spring_count", "Number of springs.", "1", "N"),
            Output("total_force", "Force on the set.", "N", "F"),
            Output("total_deflection", "Deflection of the set.", "mm", "s"),
            Output("largest_spring_force", "Force on the spring that carries the most.", "N", "F_i"),
            Output("largest_spring_deflection", "Deflection of the spring that moves the most.", "mm", "s_i"),
            Output("energy", "Energy stored in the set.", "J", "W"),
        ),
        formulas=(
            "parallel: R = Σ N_i·R_i, F_i = R_i·s",
            "series: 1/R = Σ N_i/R_i, s_i = F/R_i",
            "s = F/R, W = F·s/2",
        ),
        assumptions=(
            "Straight spring lines without preload; springs side by side all start to move at the same time.",
            "The parts between the springs stay rigid and do not tilt.",
        ),
        limitations=(
            "Springs with different free lengths or preload share the force differently.",
            "Check every single spring with the force and the deflection it gets, for example with mechanical/M-5101.",
        ),
        sources=(SHARING,),
        related=("mechanical/M-5101", "mechanical/M-5114", "mechanical/M-5201"),
        formula=_formula,
    )
)

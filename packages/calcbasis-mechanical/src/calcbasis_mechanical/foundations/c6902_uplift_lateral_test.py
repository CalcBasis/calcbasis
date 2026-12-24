"""mechanical/C-6902 — Pile uplift and lateral tests (JGJ 106)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import jgj106, not_negative, positive

CALC_ID = "mechanical/C-6902"
SCOPE = "Follows JGJ 106-2014 and GB 50007-2011. GB 55003-2021 overrides them where they differ; regional codes may set other values."
_DEPTHS = (2.4, 2.6, 2.8, 3.0, 3.5, 4.0)
_SHIFT = (3.526, 3.163, 2.905, 2.727, 2.502, 2.441)


def _factor(reduced: float) -> float:
    if reduced >= 4.0:
        return _SHIFT[-1]
    for a, b, p, q in zip(_DEPTHS, _DEPTHS[1:], _SHIFT, _SHIFT[1:], strict=False):
        if reduced <= b:
            return p + (q - p) * (reduced - a) / (b - a)
    return _SHIFT[-1]


def _formula(v, ctx):
    rows = [(r["load"], r["movement"]) for r in v["readings"]]
    for (a, b), (c, d) in zip(rows, rows[1:], strict=False):
        if c <= a or d < b:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the loads must grow from row to row, and the movements must not shrink.",
                hint="Give the loading steps only.",
            )
    crack = v["cracking_load"]
    if v["test"] == "uplift":
        ultimate, found, before = None, 0.0, None
        for i, (load, up) in enumerate(rows):
            step = up - (rows[i - 1][1] if i else 0.0)
            if before is not None and before > 0.0 and step > 5.0 * before:
                ultimate, found = rows[i - 1][0], 1.0
                break
            if up > 100.0:
                ultimate, found = rows[i - 1][0] if i else load, 2.0
                break
            before = step
        if ultimate is None:
            ultimate = rows[-1][0]
            ctx.warn(
                "not_failed",
                f"The pile was not pulled out. The ultimate load is at least {ultimate:.4g} kN, and this load is used.",
            )
        if v["bar_strength"] is not None and v["bar_strength"] < ultimate:
            ultimate, found = v["bar_strength"], 3.0
        usable = ultimate / 2.0
        if v["cracks_allowed"] == "no":
            if crack is None:
                ctx.warn(
                    "no_cracking_load",
                    "Without cracking_load the pile is taken as free of cracks up to half of the ultimate load.",
                )
            else:
                usable = min(usable, crack)
        return {"characteristic_value": usable, "ultimate_load": ultimate, "criterion": found}
    if v["rigidity"] is None or v["pile_size"] is None or v["pile_length"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a lateral test needs rigidity, pile_size and pile_length.",
            hint="The factor m follows from the bending stiffness and the width of the pile.",
        )
    size, stiff = v["pile_size"], v["rigidity"] * 1000.0
    wide = size + 1.0 if size > 1.0 else 1.5 * size + 0.5
    if v["shape"] == "round":
        wide *= 0.9
    target = v["allowed_movement"]
    old, at_limit = (0.0, 0.0), None
    for load, move in rows:
        if move >= target:
            at_limit = old[0] + (load - old[0]) * (target - old[1]) / (move - old[1])
            break
        old = (load, move)
    if at_limit is None:
        at_limit, target = rows[-1]
        ctx.warn("small_movement", f"The head moved only {target:.4g} mm. The largest load is used.")
    if target <= 0.0:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the head did not move.", hint="The factor m needs a movement above zero."
        )

    def growth(shift: float) -> float:
        return (shift * at_limit) ** (5.0 / 3.0) / (wide * (target / 1000.0) ** (5.0 / 3.0) * stiff ** (2.0 / 3.0))

    shift = _SHIFT[-1]
    for _ in range(200):
        m = growth(shift)
        reduced = (m * wide / stiff) ** 0.2 * v["pile_length"]
        if reduced < 2.4 * (1.0 - 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: α·h = {reduced:.3g} is below 2.4, where the table ends.",
                hint="So short a pile turns as a stiff body.",
            )
        new = _factor(reduced)
        if abs(new - shift) < 1e-13:
            break
        shift = (shift + new) / 2.0
    result = {
        "growth_factor": m / 1000.0,
        "deformation_factor": (m * wide / stiff) ** 0.2,
        "reduced_length": reduced,
        "shift_factor": shift,
        "working_width": wide,
        "load_at_limit": at_limit,
    }
    by_crack = v["cracks_allowed"] == "no" or (v["steel_ratio"] is not None and v["steel_ratio"] < 0.65 * (1.0 - 1e-9))
    if by_crack:
        if crack is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: this pile is governed by its first crack and needs cracking_load.",
                hint="Critical load of 6.4.4: the load before the first clear bend of the curve.",
            )
        return {"characteristic_value": 0.75 * crack, **result}
    return {"characteristic_value": 0.75 * at_limit, **result}


register(
    Calculation(
        id=CALC_ID,
        name="Pile uplift and lateral tests (JGJ 106)",
        version="1.0.0",
        summary="Ultimate uplift load of a pile from an uplift test, or the horizontal soil factor m and the characteristic lateral load from a lateral test, to JGJ 106-2014, 5.4 and 6.4.",
        keywords=(
            "sideways pile test",
            "pushing a pile sideways in a test",
            "水平推桩试验",
            "推桩试验数据",
            "uplift test",
            "tension pile test",
            "lateral load test",
            "coefficient m",
            "horizontal subgrade reaction",
            "back analysis",
            "抗拔静载试验",
            "水平静载试验",
            "m 值",
            "m 值反算",
            "水平承载力特征值",
            "抗拔承载力特征值",
            "临界荷载",
            "JGJ 106",
        ),
        inputs=(
            Param(
                "test",
                "uplift, or lateral with a free head at ground level.",
                kind="choice",
                choices=("uplift", "lateral"),
            ),
            Param(
                "readings",
                "Load steps with the movement of the pile head at the end of each step.",
                kind="table",
                min_rows=3,
                max_rows=60,
                fields=(
                    positive("load", "Load of the step.", "kN", "H_i"),
                    not_negative(
                        "movement", "Total movement: up for uplift, sideways for a lateral test.", "mm", "Y_i"
                    ),
                ),
            ),
            positive(
                "cracking_load",
                "Uplift: load of the step before the first crack. Lateral: critical load H_cr.",
                "kN",
                "H_cr",
                False,
            ),
            Param(
                "cracks_allowed",
                "May the concrete of the pile crack in use?",
                kind="choice",
                choices=("yes", "no"),
                default="no",
                default_reason="the lower value",
            ),
            positive("bar_strength", "Uplift: load at which the bars reach their design strength.", "kN", "N_y", False),
            positive("rigidity", "Lateral: bending stiffness EI of the pile.", "MN*m**2", "EI", False),
            Param(
                "shape",
                "Lateral: section of the pile.",
                kind="choice",
                choices=("round", "square"),
                default="round",
                default_reason="most piles are round",
            ),
            positive("pile_size", "Lateral: diameter or width.", "m", "D", False),
            positive("pile_length", "Lateral: length in the ground.", "m", "h", False),
            Param(
                "allowed_movement",
                "Lateral: movement at which the load is read: 10 mm, or 6 mm for buildings that suffer from movement.",
                unit="mm",
                symbol="Y_a",
                default=6.0,
                default_reason="the value for sensitive buildings (6.4.7)",
                hard_min=1.0,
                hard_max=40.0,
            ),
            positive(
                "steel_ratio",
                "Lateral: steel ratio of the pile. Below 0.65 % the critical load decides.",
                "percent",
                "ρ",
                False,
            ),
        ),
        outputs=(
            Output("characteristic_value", "Characteristic value of the uplift or lateral load.", "kN", "R_a"),
            Output("ultimate_load", "Ultimate uplift load.", "kN", "U_u"),
            Output(
                "criterion", "Rule that decided: 1 steep rise, 2 more than 100 mm, 3 bars, 0 largest load.", "1", "k"
            ),
            Output("load_at_limit", "Lateral load at the allowed movement.", "kN", "H_a"),
            Output("growth_factor", "Factor m of the horizontal soil resistance at this load.", "MN/m**4", "m"),
            Output("deformation_factor", "Deformation factor of the pile.", "1/m", "α"),
            Output("reduced_length", "Length of the pile times α.", "1", "α_h"),
            Output("shift_factor", "Factor ν_y of the head movement.", "1", "ν_y"),
            Output("working_width", "Width of the soil that works against the pile.", "m", "b_0"),
        ),
        formulas=(
            "uplift: Δδ_i > 5·Δδ_(i−1) or δ_i > 100 mm: U_u = U_(i−1), at most N_y",
            "R_a = U_u/2, without cracks also ≤ H_cr",
            "lateral: m = (ν_y·H_a)^(5/3)/(b_0·Y_a^(5/3)·(EI)^(2/3))",
            "α = (m·b_0/EI)^(1/5), ν_y from α·h by the table of 6.4.2",
            "round: b_0 = 0.9·(1.5·D + 0.5), above 1 m 0.9·(D + 1)",
            "square: b_0 = 1.5·D + 0.5, above 1 m D + 1",
            "R_a = 0.75·H_a, without cracks or for ρ < 0.65 %: 0.75·H_cr",
        ),
        assumptions=(
            "The lateral load acts at ground level on a free head.",
            "Between two steps the curve is straight.",
            "Between the rows of the table ν_y changes in a straight line.",
        ),
        limitations=(
            SCOPE,
            "m falls when the pile moves more. Use it only near the same movement.",
            "For several test piles follow the statistics of mechanical/C-6901.",
            "Lasting lateral loads need a lower value.",
        ),
        sources=(jgj106("5.3.3, 5.4, 6.4.2 and 6.4.7", "Ultimate uplift load, factor m and characteristic values."),),
        related=(
            "mechanical/C-6901",
            "mechanical/C-6503",
            "mechanical/C-6601",
            "mechanical/C-6602",
        ),
        formula=_formula,
    )
)

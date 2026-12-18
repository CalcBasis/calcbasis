"""mechanical/G-8205 — crane runway girder: moving wheel loads, dynamic factor, lateral loads, column reaction."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g3604_moving_load_maximum_moment import maximum_moment, maximum_reaction

CALC_ID = "mechanical/G-8205"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

MECHANICS = Source(
    title="Crane runway girders under moving wheel loads (structural analysis; influence lines for the moment "
    "and reaction of simple spans and for the reaction of a support between two simple spans)",
    license_status="public_domain",
    note="The absolute maximum moment follows from placing the centre of the span midway between a wheel and "
    "the resultant of the wheels on the span. The largest load on a column carrying two adjacent simply "
    "supported girders occurs with a wheel over the column; its influence line falls linearly to zero at the "
    "far ends of both girders. The dynamic factor and the lateral force per wheel are inputs because their "
    "values depend on the standard and the class of crane.",
)


def column_reaction(loads: list[float], positions: list[float], span: float) -> float:
    """Largest reaction on a support between two equal simply supported spans as the train crosses."""
    best = 0.0
    for at_column in positions:
        best = max(
            best,
            sum(p * max(0.0, 1.0 - abs(x - at_column) / span) for p, x in zip(loads, positions, strict=True)),
        )
    return best


def _formula(v, ctx):
    rows = v["wheels"]
    if not 1 <= len(rows) <= 12:
        raise CalcError(
            "out_of_scope",
            f"{len(rows)} wheel(s) given; this calculation takes 1 to 12.",
            hint="For two cranes list the wheels of both, with the gap between the cranes as the spacing of "
            "the first wheel of the second crane.",
        )
    loads = [row["load"] for row in rows]
    if sum(loads) <= 0.0:
        raise CalcError("invalid_value", "All wheel loads are zero.", hint="Give at least one wheel load above zero.")
    positions, x = [], 0.0
    for i, row in enumerate(rows):
        if i > 0:
            if row["spacing"] <= 0.0:
                raise CalcError(
                    "invalid_value",
                    f"Row {i + 1}: the spacing to the previous wheel must be more than zero.",
                    hint="Only the first row may have a spacing of zero.",
                )
            x += row["spacing"]
        positions.append(x)
    span = v["span"]
    dynamic = v["dynamic_factor"]
    lateral = v["lateral_fraction"]
    weight = v["girder_weight"]
    moment, x_wheel, on_span = maximum_moment(loads, positions, span)
    shear = maximum_reaction(loads, positions, span)
    column = column_reaction(loads, positions, span)
    if on_span < len(rows):
        ctx.warn(
            "not_all_wheels_on_span",
            f"The largest moment occurs with {on_span} of the {len(rows)} wheels on the span.",
        )
    return {
        "max_moment": dynamic * moment + weight * span**2 / 8.0,
        "max_shear": dynamic * shear + weight * span / 2.0,
        "column_reaction": dynamic * column + weight * span,
        "lateral_moment": lateral * moment,
        "lateral_column_reaction": lateral * column,
        "wheel_moment": moment,
        "wheel_shear": shear,
        "wheel_column_reaction": column,
        "moment_position": x_wheel,
        "wheels_on_span": float(on_span),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Crane runway girder: moment, shear and column reaction",
        version="1.0.0",
        summary=(
            "Design moment, shear and support reaction of a simply supported crane runway girder under the "
            "wheels of one or two cranes, with a dynamic factor on the vertical wheel loads and the weight of "
            "the girder and rail added. Also returns the largest load on a column that carries two adjacent "
            "girders, and the lateral moment and lateral column reaction for a lateral force given as a "
            "fraction of each wheel load."
        ),
        keywords=(
            "crane runway girder",
            "crane girder",
            "crane wheel loads",
            "two cranes",
            "dynamic factor",
            "crane column reaction",
            "crane lateral load",
            "surge load",
            "吊车梁",
            "吊车轮压",
            "吊车梁最大弯矩",
            "双吊车",
            "动力系数",
            "吊车横向水平荷载",
            "吊车竖向荷载",
            "牛腿反力",
        ),
        inputs=(
            Param("span", "Span of each simply supported girder.", unit="m", symbol="L", **_POS),
            Param(
                "wheels",
                "Wheel loads in order along the runway. For two cranes list both, with the distance between "
                "the last wheel of the first and the first wheel of the second as the spacing.",
                kind="table",
                fields=(
                    Param("load", "Maximum static wheel load.", unit="kN", hard_min=0.0),
                    Param(
                        "spacing",
                        "Distance from the previous wheel (zero in the first row).",
                        unit="m",
                        hard_min=0.0,
                    ),
                ),
            ),
            Param(
                "dynamic_factor",
                "Factor on the vertical wheel loads for impact, from the design standard for the crane class.",
                unit="1",
                symbol="φ",
                hard_min=1.0,
                hard_max=2.0,
                default=1.0,
                default_reason="Static wheel loads without a dynamic increase.",
            ),
            Param(
                "lateral_fraction",
                "Lateral force at each wheel as a fraction of its vertical wheel load.",
                unit="1",
                symbol="η",
                hard_min=0.0,
                hard_max=1.0,
                default=0.0,
                default_reason="No lateral force.",
            ),
            Param(
                "girder_weight",
                "Weight of the girder, rail and fixings per metre.",
                unit="kN/m",
                symbol="g",
                hard_min=0.0,
                default=0.0,
                default_reason="Self-weight not included.",
            ),
        ),
        outputs=(
            Output(
                "max_moment",
                "Largest vertical bending moment, with the dynamic factor and self-weight.",
                "kN*m",
                "M_max",
            ),
            Output("max_shear", "Largest shear and end reaction of one girder.", "kN", "V_max"),
            Output(
                "column_reaction", "Largest vertical load on a column from the two girders it carries.", "kN", "R_max"
            ),
            Output("lateral_moment", "Largest lateral bending moment in the girder.", "kN*m", "M_H"),
            Output("lateral_column_reaction", "Largest lateral force delivered to a column.", "kN", "H_max"),
            Output("wheel_moment", "Moment from the static wheel loads alone.", "kN*m", intermediate=True),
            Output("wheel_shear", "Shear from the static wheel loads alone.", "kN", intermediate=True),
            Output(
                "wheel_column_reaction",
                "Column load from the static wheel loads alone.",
                "kN",
                intermediate=True,
            ),
            Output(
                "moment_position",
                "Distance from the left support of the wheel under which the largest moment occurs.",
                "m",
                intermediate=True,
            ),
            Output("wheels_on_span", "Number of wheels on the span at that instant.", "1", intermediate=True),
        ),
        formulas=(
            "M_max = φ·M_wheels + g·L²/8",
            "V_max = φ·V_wheels + g·L/2",
            "R_max = φ·Σ P_i·(1 − |x_i|/L) + g·L",
            "M_H = η·M_wheels",
            "H_max = η·Σ P_i·(1 − |x_i|/L)",
        ),
        assumptions=(
            "Each girder is simply supported; adjacent girders have the same span.",
            "The self-weight moment g·L²/8 is added to the wheel moment although the two peaks are a short "
            "distance apart, which is slightly conservative.",
            "The lateral forces act at the same wheels, in the same direction and without the dynamic factor.",
            "Load factors and combination factors for two cranes are not applied; enter factored or reduced "
            "wheel loads if the standard requires them.",
        ),
        limitations=(
            "No values of the dynamic factor or the lateral fraction are built in.",
            "Longitudinal braking forces, torsion from rail eccentricity, fatigue and local wheel-load "
            "effects in the web are separate checks.",
            "Continuous runway girders are not covered.",
        ),
        sources=(MECHANICS,),
        related=("mechanical/G-3604", "mechanical/G-3605", "mechanical/G-9104"),
        formula=_formula,
    )
)

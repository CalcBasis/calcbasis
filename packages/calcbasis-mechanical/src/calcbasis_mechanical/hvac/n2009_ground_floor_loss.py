"""mechanical/N-2009 — heat a floor on the ground loses."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import MEASURES_GROUND

CALC_ID = "mechanical/N-2009"


def _formula(v, ctx):
    coefficient = v["coefficient"]
    if coefficient is None:
        if v["walls"] != "one" or v["depth"] is None:
            raise CalcError(
                "missing_input",
                "Give the mean transfer coefficient, or the depth of a room that has one outside wall.",
                hint="Table 2.2.7-1 holds only for a room with one outside wall; for any other room read the coefficient from table 2.2.7-2 and give it.",
            )
        depth = v["depth"]
        if depth < 3.0:
            ctx.warn(
                "shallow_room",
                "The room is shallower than the 3 m where table 2.2.7-1 starts; its first value is used.",
            )
        coefficient = (
            0.40 if depth <= 3.6 else 0.35 if depth <= 4.5 else 0.30 if depth <= 6.0 else 0.25 if depth <= 8.4 else 0.20
        )
    difference = v["indoor_temperature"] - v["outdoor_temperature"]
    if difference <= 0.0:
        raise CalcError(
            "out_of_scope",
            "The room is not warmer than outdoors, so the floor loses no heat.",
            hint="Use the outdoor design temperature of the heating season, which is below the room temperature.",
        )
    basic = v["floor_area"] * coefficient * difference
    height = v["height"]
    addition = min(0.02 * (height - 4.0), 0.15) if height > 4.0 else 0.0
    loss = basic * (1.0 + addition)
    return {
        "heat_loss": loss,
        "basic_loss": basic,
        "coefficient_used": coefficient,
        "height_addition": addition,
        "flux": loss / v["floor_area"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Heat a floor laid on the ground loses, with the mean transfer coefficient of the technical measures",
        version="1.0.0",
        summary=(
            "Heat that a floor laid on the ground loses by the difference of the temperatures, after clause 2.2.7 "
            "of the technical measures: the mean transfer coefficient of an uninsulated floor, which table "
            "2.2.7-1 gives by the depth of a room with one outside wall, over the whole area of the floor, with "
            "the addition for a room higher than 4 m."
        ),
        keywords=(
            "ground floor heat loss",
            "floor on soil",
            "mean transfer coefficient of a floor",
            "uninsulated ground floor",
            "basement floor loss",
            "地面温差传热耗热量",
            "贴土地面",
            "平均传热系数",
            "非保温地面",
            "地下室传热",
        ),
        inputs=(
            Param(
                "floor_area",
                "Area of the floor of the room.",
                unit="m**2",
                symbol="F_d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "walls",
                "one: the room has one outside wall, so the coefficient may be read from the depth. other: give the coefficient yourself.",
                kind="choice",
                choices=("one", "other"),
                default="one",
                default_reason="the case that table 2.2.7-1 covers",
            ),
            Param(
                "depth",
                "Depth of the room from the outside wall. Only used when the room has one outside wall and no coefficient is given.",
                unit="m",
                symbol="l",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=30.0,
                required=False,
            ),
            Param(
                "coefficient",
                "Mean transfer coefficient of the floor. Table 2.2.7-1 gives, for a room with one outside wall, 0.4 at a depth of 3.0 to 3.6 m, 0.35 at 3.9 to 4.5 m, 0.30 at 4.8 to 6.0 m, 0.25 at 6.6 to 8.4 m and 0.2 at 9 m.",
                unit="W/(m**2*K)",
                symbol="K_d",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "indoor_temperature",
                "Design temperature of the room.",
                unit="degC",
                symbol="t_n",
                hard_min=0.0,
                hard_max=40.0,
                default=18.0,
                default_reason="a heated room of a dwelling",
            ),
            Param(
                "outdoor_temperature",
                "Outdoor design temperature for heating.",
                unit="degC",
                symbol="t_w",
                hard_min=-50.0,
                hard_max=20.0,
            ),
            Param(
                "height",
                "Height of the room, for the addition of clause 2.2.9: 2 % for every metre over 4 m, up to 15 %.",
                unit="m",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=30.0,
                default=3.0,
                default_reason="a usual room, with no addition",
            ),
        ),
        outputs=(
            Output("heat_loss", "Heat the floor loses, with the addition for height.", "W", "Q_2"),
            Output("basic_loss", "Heat the floor loses before the addition.", "W", "Q_b"),
            Output(
                "coefficient_used", "Mean transfer coefficient the result was worked out with.", "W/(m**2*K)", "K_pj"
            ),
            Output("height_addition", "Addition for the height of the room.", "1", "β_h"),
            Output("flux", "Heat the floor loses per m².", "W/m**2", "q"),
        ),
        formulas=(
            "Q_2 = F_d·K_pj,d·(t_n − t_w)",
            "β_h = min(0.02·(h − 4 m)/m, 0.15) for h > 4 m",
        ),
        assumptions=(
            "The floor is not insulated, which is what the coefficients of table 2.2.7-1 are for.",
            ("The coefficient already holds for the whole area of the floor, so the floor is not split into bands."),
            "Only the difference of the temperatures counts, not the heat that the ground stores over the year.",
        ),
        limitations=(
            (
                "Table 2.2.7-1 is for a room with one outside wall. A room with two neighbouring outside walls has "
                "larger coefficients, which table 2.2.7-2 gives by depth and width; that whole table is not in this "
                "calculation, so the coefficient has to be given."
            ),
            (
                "A room with three or four outside walls is split first, as the notes of the table ask, and each part "
                "worked out on its own."
            ),
            (
                "For an insulated floor the coefficients do not hold. The loss is then worked out from the layers, "
                "for example with mechanical/H-3101."
            ),
            "The part of a room deeper than 6 m is read at that depth in the table, as note 1 says.",
        ),
        sources=(MEASURES_GROUND,),
        related=(
            "mechanical/N-2001",
            "mechanical/N-2007",
            "mechanical/N-1001",
            "mechanical/H-3101",
        ),
        formula=_formula,
    )
)

"""mechanical/N-1206 — fresh air for persons and building materials."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import JGJ_461, scope_error

CALC_ID = "mechanical/N-1206"


AREA_RATE = {"grade_1": 0.0, "grade_2": 2.16, "grade_3": 3.24}  # m³/(h·m²), table 3.6.3
EFFICIENCY = {  # table D.0.1
    "cooling_ceiling_supply_floor_return": 1.0,
    "heating_ceiling_supply_floor_return": 1.0,
    "heating_ceiling_supply_ceiling_return_above_8K": 0.8,
    "heating_ceiling_supply_ceiling_return_fast": 1.0,
    "heating_ceiling_supply_ceiling_return_slow": 0.8,
    "cooling_floor_supply_ceiling_return_fast": 1.0,
    "cooling_floor_supply_ceiling_return_slow": 1.2,
    "heating_floor_supply_floor_return": 1.0,
    "heating_floor_supply_ceiling_return": 0.7,
    "opposite_supply_and_return": 0.8,
    "supply_next_to_return": 0.5,
}


def _formula(v, ctx):
    people = v["persons"] * v["flow_per_person"]
    rate = AREA_RATE[v["pollution"]]
    building = rate * v["floor_area"]
    basic = people + building
    if basic <= 0.0:
        raise scope_error(CALC_ID, "nothing asks for fresh air.", "Give persons, or a pollution grade above 1.")
    efficiency = EFFICIENCY[v["air_distribution"]] if v["efficiency"] is None else v["efficiency"]
    out = {
        "fresh_flow": basic / efficiency,
        "basic_flow": basic,
        "person_flow": people,
        "building_flow": building,
        "area_rate": rate,
        "ventilation_efficiency": efficiency,
    }
    if efficiency < 0.8:
        ctx.warn("poor_distribution", "Much of the supply air misses the persons. A better layout saves fresh air.")
    if v["persons"] > 0.0:
        out["flow_per_head"] = basic / efficiency / v["persons"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Fresh air for persons and building materials with ventilation efficiency (JGJ/T 461)",
        version="1.0.0",
        summary=(
            "Least fresh air of a public building after JGJ/T 461-2019: the sum of the need of the persons and of "
            "the materials in the room by pollution grade, corrected for how well the supply air reaches the "
            "persons."
        ),
        keywords=(
            "fresh air building pollution",
            "ventilation effectiveness",
            "zone air distribution effectiveness",
            "low emission materials",
            "outdoor air per floor area",
            "minimum fresh air JGJ/T 461",
            "最小新风量",
            "建筑污染分级",
            "换气效率",
            "按地板面积新风量",
            "送风形式",
        ),
        inputs=(
            Param("persons", "Number of persons.", symbol="n_p", hard_min=0.0, hard_max=100000.0),
            Param(
                "flow_per_person",
                "Fresh air per person after GB 50736, 30 m³/h in offices.",
                unit="m**3/h",
                symbol="v_p",
                hard_min=0.0,
            ),
            Param(
                "floor_area",
                "Floor area of the room.",
                unit="m**2",
                symbol="A_f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pollution",
                "Pollution grade of the building by its finishing materials, annex C: grade 1 almost only low emission materials, grade 2 mostly materials of grade 2, grade 3 all others.",
                kind="choice",
                choices=("grade_1", "grade_2", "grade_3"),
                default="grade_2",
                default_reason="middle grade",
            ),
            Param(
                "air_distribution",
                "How the air enters and leaves, table D.0.1. Fast and slow mean a supply velocity above or not above 0.8 m/s, for heating with a supply air at most 8 K warmer than the room.",
                kind="choice",
                choices=(
                    "cooling_ceiling_supply_floor_return",
                    "heating_ceiling_supply_floor_return",
                    "heating_ceiling_supply_ceiling_return_above_8K",
                    "heating_ceiling_supply_ceiling_return_fast",
                    "heating_ceiling_supply_ceiling_return_slow",
                    "cooling_floor_supply_ceiling_return_fast",
                    "cooling_floor_supply_ceiling_return_slow",
                    "heating_floor_supply_floor_return",
                    "heating_floor_supply_ceiling_return",
                    "opposite_supply_and_return",
                    "supply_next_to_return",
                ),
                default="cooling_ceiling_supply_floor_return",
                default_reason="efficiency of 1",
            ),
            Param(
                "efficiency",
                "Ventilation efficiency of your own, instead of the table.",
                symbol="M_g",
                hard_min=0.1,
                hard_max=2.0,
                required=False,
            ),
        ),
        outputs=(
            Output("fresh_flow", "Least fresh air with the ventilation efficiency.", "m**3/h", "Q_f"),
            Output("basic_flow", "Least fresh air without it.", "m**3/h", "Q_b"),
            Output("person_flow", "Part for the persons.", "m**3/h", "Q_p"),
            Output("building_flow", "Part for the building materials.", "m**3/h", "Q_a"),
            Output("area_rate", "Fresh air per floor area for the materials.", "m/h", "q_a"),
            Output("ventilation_efficiency", "Ventilation efficiency.", "1", "M"),
            Output("flow_per_head", "Fresh air per person in the end.", "m**3/h", "v_f"),
        ),
        formulas=(
            "Q_p = n_p·v_p",
            "q_a = 0, 2.16 or 3.24 m³/(h·m²) for grade 1, 2 or 3",
            "Q_a = q_a·A_f",
            "Q_b = Q_p + Q_a",
            "M = M_g, or table D.0.1",
            "Q_f = Q_b/M",
            "v_f = Q_f/n_p",
        ),
        assumptions=(
            (
                "Persons and materials pollute the air independently, so their needs are added. GB 50736 takes the "
                "larger one instead."
            ),
        ),
        limitations=(
            (
                "The make-up for exhaust air and the air that keeps the pressure are not in the result: see "
                "mechanical/N-1201."
            ),
            "The efficiencies of the table are upper limits. A poor layout of the outlets gives less.",
            "For the concentration that results use mechanical/N-1204.",
            "JGJ/T 461 is a recommended standard. The mandatory values per person are in GB 50736.",
        ),
        sources=(JGJ_461,),
        related=(
            "mechanical/N-1201",
            "mechanical/N-1204",
            "mechanical/N-6103",
        ),
        formula=_formula,
    )
)

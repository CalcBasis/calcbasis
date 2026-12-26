"""mechanical/N-1201 — fresh air of a room."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_50736, missing

CALC_ID = "mechanical/N-1201"


def _formula(v, ctx):
    persons, volume = v["persons"], v["volume"]
    out, needs, changes = {}, [], v["air_changes"]
    if v["building"] == "dwelling":
        if persons is None or volume is None or v["floor_area"] is None:
            raise missing(CALC_ID, "a dwelling needs persons, floor area and volume.", "Give all three.")
        area = v["floor_area"] / persons
        out["area_per_person"] = area
        rule = 0.70 if area <= 10.0 else 0.60 if area <= 20.0 else 0.50 if area <= 50.0 else 0.45
        if changes is not None and changes < rule:
            ctx.warn("above_your_value", "The rule for dwellings asks for more air changes than you entered.")
        changes = max(rule, changes or 0.0)
    if v["flow_per_person"] is not None:
        if persons is None:
            raise missing(CALC_ID, "the flow per person needs the number of persons.", "Give persons.")
        needs.append(persons * v["flow_per_person"])
    if changes is not None:
        if volume is None:
            raise missing(CALC_ID, "air changes need the volume.", "Give volume.")
        needs.append(changes * volume)
        out["needed_changes"] = changes
    if not needs:
        raise missing(CALC_ID, "nothing says how much fresh air is needed.", "Give a flow per person or air changes.")
    makeup = v["exhaust_flow"] + v["pressure_flow"]
    flow = max(*needs, makeup, v["drying_flow"])
    if flow > max(needs):
        ctx.warn("not_hygiene", "Exhaust, overpressure or drying needs more fresh air than the persons.")
    out |= {"fresh_air": flow, "hygiene_flow": max(needs), "makeup_flow": makeup}
    if volume is not None:
        out["resulting_changes"] = flow / volume
    if persons is not None:
        out["resulting_per_person"] = flow / persons
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Fresh air of a room: persons, air changes and make-up of exhaust (GB 50736)",
        version="1.0.0",
        summary=(
            "Design flow of fresh air of a room or zone after GB 50736: the largest of the need of the persons or "
            "of the building, the make-up of exhaust air with the air that keeps the pressure, and the air for "
            "drying, with the air changes of dwellings by area per person."
        ),
        keywords=(
            "fresh air requirement",
            "outdoor air flow",
            "minimum ventilation rate",
            "air changes per hour",
            "dwelling ventilation",
            "make-up air",
            "新风量",
            "最小新风量",
            "换气次数",
            "人均新风量",
            "居住建筑新风",
        ),
        inputs=(
            Param(
                "building",
                "dwelling: air changes by the living area per person after table 3.0.6-2. other: your own flow per person or air changes.",
                kind="choice",
                choices=("dwelling", "other"),
                default="other",
                default_reason="all buildings except dwellings",
            ),
            Param("persons", "Number of persons.", symbol="n_p", hard_min=1.0, whole=True, required=False),
            Param(
                "flow_per_person",
                "Fresh air per person, from the code for the use of the room; 30 m³/h for offices and hotel rooms in GB 50736.",
                unit="m**3/h",
                symbol="v_p",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "floor_area",
                "Living area of the dwelling, for the area per person.",
                unit="m**2",
                symbol="A_f",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "volume",
                "Volume of the room or dwelling.",
                unit="m**3",
                symbol="V_r",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "air_changes",
                "Air changes by fresh air per hour, for buildings where the code gives them, such as hospitals.",
                unit="1/h",
                symbol="n_a",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "exhaust_flow",
                "Exhaust air that fresh air has to replace.",
                unit="m**3/h",
                symbol="L_e",
                hard_min=0.0,
                default=0.0,
                default_reason="no exhaust",
            ),
            Param(
                "pressure_flow",
                "Fresh air that leaves through leaks to keep the room above the pressure around it.",
                unit="m**3/h",
                symbol="L_z",
                hard_min=0.0,
                default=0.0,
                default_reason="no overpressure",
            ),
            Param(
                "drying_flow",
                "Fresh air needed to carry off moisture, see mechanical/N-5207.",
                unit="m**3/h",
                symbol="L_d",
                hard_min=0.0,
                default=0.0,
                default_reason="not dried by fresh air",
            ),
        ),
        outputs=(
            Output("fresh_air", "Design flow of fresh air.", "m**3/h", "L_f"),
            Output("hygiene_flow", "Flow for the persons or the building.", "m**3/h", "L_h"),
            Output("makeup_flow", "Exhaust and overpressure together.", "m**3/h", "L_m"),
            Output("needed_changes", "Air changes that count for the building.", "1/h", "n_b"),
            Output("resulting_changes", "Air changes by the design flow.", "1/h", "n_f"),
            Output("resulting_per_person", "Design flow per person.", "m**3/h", "v_f"),
            Output("area_per_person", "Living area per person.", "m**2", "F_p"),
        ),
        formulas=(
            "F_p = A_f/n_p",
            "n_b = 0.70 (F_p ≤ 10 m²), 0.60 (≤ 20 m²), 0.50 (≤ 50 m²), 0.45 (> 50 m²)",
            "L_h = max(n_p·v_p, n_b·V_r)",
            "L_m = L_e + L_z",
            "L_f = max(L_h, L_m, L_d)",
            "n_f = L_f/V_r, v_f = L_f/n_p",
        ),
        assumptions=("The fresh air reaches the persons: no short circuit between supply and exhaust.",),
        limitations=(
            (
                "The tables of the code for rooms with many persons and for hospitals are not included; enter their "
                "value."
            ),
            "The code of the place and use decides. Some uses, such as operating rooms, have rules of their own.",
            (
                "With displacement ventilation or poor mixing the flow has to be corrected by the ventilation "
                "effectiveness."
            ),
        ),
        sources=(GB_50736,),
        related=(
            "mechanical/N-1203",
            "mechanical/N-2110",
            "mechanical/N-5207",
        ),
        formula=_formula,
    )
)

"""mechanical/G-8306 — GB 50017 16.4: detailing against brittle fracture at low working temperature."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-8306"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_16_4 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准), 16.4",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="16.1.4 and commentary; 16.4.1 to 16.4.5; figure 16.4.3",
    note="Members worked or erected at low temperature need design against brittle fracture (16.1.4; the "
    "commentary takes low as not above −20 °C, and also asks for it above −20 °C for thick plates and "
    "high-strength steel). General rules (16.4.1): limit stress concentration and weld restraint, prefer thin "
    "plates, avoid site welding at low temperature, fewer and smaller welds that do not meet. At or below −30 °C "
    "welded members should be solid-web rather than hand-welded lattice members (16.4.2). At or below −20 °C "
    "(16.4.3): clear distance between weld toes of web members and chords on a gusset at least 2.5t (t the gusset "
    "thickness); gusset-to-member transitions rounded to r ≥ 60 mm and ground; free length of splice plates at "
    "least 5t (t the splice thickness). At or below −20 °C (16.4.4): bolted joints for main members and no welded "
    "temporary erection joints; tension member edges rolled or machine flame cut, and hand-cut or sheared edges "
    "over 10 mm thick planed over the full length; holes drilled or punched and reamed; no fillet welds in tension "
    "zones; butt welds at least quality grade 2. Fracture mechanics checks for special members (16.4.5) are "
    "outside this tool. Method cited; text not reproduced. Checked against a public online copy of the text of "
    "GB 50017-2017 on 2026-12-20.",
)

EDGES = ("rolled_or_machine_cut", "hand_cut_or_sheared_planed", "hand_cut_or_sheared_unplaned")
HOLES = ("drilled", "punched_and_reamed", "punched")


def _formula(v, ctx):
    t = v["working_temperature"]
    out: dict[str, float] = {"design_required": 1.0 if t <= -20.0 else 0.0}
    failures = 0
    checked = 0

    def fail(code, message):
        nonlocal failures
        failures += 1
        ctx.warn(code, message)

    cold = t <= -20.0
    if v["gusset_thickness"] is not None or v["weld_toe_clearance"] is not None:
        if v["gusset_thickness"] is None or v["weld_toe_clearance"] is None:
            raise CalcError(
                "missing_input",
                "The weld toe check needs both the gusset thickness and the clear distance.",
                hint="Enter gusset_thickness and weld_toe_clearance.",
            )
        need = 2.5 * v["gusset_thickness"]
        out["required_weld_toe_clearance"] = need
        if cold:
            checked += 1
            if v["weld_toe_clearance"] < need * (1.0 - 1e-12):
                fail("weld_toes_too_close", f"Clear distance between weld toes is below 2.5t = {need:g} mm (16.4.3).")
    if v["transition_radius"] is not None and cold:
        checked += 1
        if v["transition_radius"] < 60.0 * (1.0 - 1e-12):
            fail("transition_radius_small", "The gusset transition radius is below 60 mm (16.4.3).")
    if v["splice_thickness"] is not None or v["splice_free_length"] is not None:
        if v["splice_thickness"] is None or v["splice_free_length"] is None:
            raise CalcError(
                "missing_input",
                "The splice check needs both the splice plate thickness and its free length.",
                hint="Enter splice_thickness and splice_free_length.",
            )
        need = 5.0 * v["splice_thickness"]
        out["required_splice_free_length"] = need
        if cold:
            checked += 1
            if v["splice_free_length"] < need * (1.0 - 1e-12):
                fail("splice_free_length_short", f"The splice plate free length is below 5t = {need:g} mm (16.4.3).")
    if cold:
        if v["tension_edge"] is not None:
            checked += 1
            if v["tension_edge"] == "hand_cut_or_sheared_unplaned" and (v["plate_thickness"] or 0.0) > 10.0:
                fail("edge_not_planed", "Hand-cut or sheared tension edges over 10 mm thick must be planed (16.4.4).")
            elif v["tension_edge"] == "hand_cut_or_sheared_unplaned" and v["plate_thickness"] is None:
                raise CalcError(
                    "missing_input",
                    "The edge rule depends on the plate thickness.",
                    hint="Enter plate_thickness for a hand-cut or sheared tension edge.",
                )
        if v["holes"] is not None:
            checked += 1
            if v["holes"] == "punched":
                fail("holes_punched", "Holes should be drilled, or punched and reamed (16.4.4).")
        if v["fillet_in_tension_zone"] == "yes":
            checked += 1
            fail("fillet_in_tension", "Fillet welds should not be used in tension zones (16.4.4).")
        if v["butt_weld_grade"] is not None:
            checked += 1
            if v["butt_weld_grade"] == "3":
                fail("butt_weld_grade_low", "Butt welds must be at least quality grade 2 (16.4.4).")
        if v["lattice_hand_welded"] == "yes" and t <= -30.0:
            checked += 1
            fail("lattice_member", "At or below −30 °C use solid-web welded members, not hand-welded lattice members.")
        ctx.warn(
            "cold_region",
            "Working temperature at or below −20 °C: prefer bolted joints for main members, avoid welded temporary "
            "erection joints and site welding in the cold (16.4.1, 16.4.4).",
        )
    elif any(v[n] is not None for n in ("tension_edge", "holes", "butt_weld_grade")) or "yes" in (
        v["fillet_in_tension_zone"],
        v["lattice_hand_welded"],
    ):
        ctx.warn("rules_not_triggered", "Above −20 °C the detailing rules of 16.4.3 and 16.4.4 are not required.")
    out["items_checked"] = float(checked)
    out["items_failed"] = float(failures)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Detailing against brittle fracture at low temperature (GB 50017)",
        version="1.0.0",
        summary=(
            "Checks the GB 50017 16.4 rules for steel structures working at or below −20 °C: weld toe distance "
            "on gussets, gusset transition radius, splice plate free length, cut edges, holes, fillet welds in "
            "tension zones, butt weld grade and, at −30 °C, hand-welded lattice members."
        ),
        keywords=(
            "GB 50017 brittle fracture low temperature detailing",
            "cold region steel structure −20 °C weld toe 2.5t",
            "splice plate free length 5t gusset radius 60 mm",
            "防脆断设计 构造要求",
            "低温地区 钢结构 焊接构造",
            "节点板 焊趾净距 2.5t",
            "拼接件自由段 5t",
        ),
        inputs=(
            Param("working_temperature", "Working temperature of the structure.", unit="degC", symbol="T"),
            Param("gusset_thickness", "Gusset plate thickness t.", unit="mm", required=False, **_POS),
            Param(
                "weld_toe_clearance",
                "Clear distance between the weld toes of adjacent web member and chord welds on the gusset.",
                unit="mm",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "transition_radius",
                "Radius of the gusset-to-member transition.",
                unit="mm",
                required=False,
                hard_min=0.0,
            ),
            Param("splice_thickness", "Splice plate thickness t.", unit="mm", required=False, **_POS),
            Param("splice_free_length", "Free length of the splice plate.", unit="mm", required=False, hard_min=0.0),
            Param("tension_edge", "Edge of tension member steel.", kind="choice", choices=EDGES, required=False),
            Param("plate_thickness", "Thickness of the plate with that edge.", unit="mm", required=False, **_POS),
            Param("holes", "Hole making.", kind="choice", choices=HOLES, required=False),
            Param(
                "fillet_in_tension_zone",
                "Fillet welds in tension members or the tension zone of flexural members.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="Flag it only when such welds are present.",
            ),
            Param(
                "butt_weld_grade", "Butt weld quality grade.", kind="choice", choices=("1", "2", "3"), required=False
            ),
            Param(
                "lattice_hand_welded",
                "Hand-welded lattice (built-up) welded members.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="Flag it only for hand-welded lattice members.",
            ),
        ),
        outputs=(
            Output("design_required", "1 if the working temperature is at or below −20 °C, else 0.", "1"),
            Output("required_weld_toe_clearance", "2.5 times the gusset thickness.", "mm"),
            Output("required_splice_free_length", "5 times the splice plate thickness.", "mm"),
            Output("items_checked", "Number of rules checked.", "1"),
            Output("items_failed", "Number of rules not met.", "1"),
        ),
        formulas=(
            "T ≤ −20 °C: weld toes ≥ 2.5t; r ≥ 60 mm; splice free length ≥ 5t",
            "T ≤ −20 °C: planed edges over 10 mm; drilled holes; butt welds grade ≥ 2",
            "T ≤ −30 °C: solid-web rather than hand-welded lattice members",
        ),
        assumptions=("The working temperature is the lowest service temperature the designer adopts.",),
        limitations=(
            "Steel quality grades for low temperature are chosen by 4.3.3 (mechanical/G-1109).",
            "Fracture mechanics checks (16.4.5) are not made.",
            "The commentary asks for brittle fracture design above −20 °C for thick plates and high-strength steel; "
            "that judgement is left to the user.",
        ),
        sources=(GB_16_4,),
        related=("mechanical/G-1109", "mechanical/G-8302"),
        formula=_formula,
    )
)

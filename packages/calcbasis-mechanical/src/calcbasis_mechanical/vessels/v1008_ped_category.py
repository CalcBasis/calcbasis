"""mechanical/V-1008 — conformity assessment category of pressure equipment (Directive 2014/68/EU)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-1008"
SCOPE_PRESSURE = 0.5  # bar, Article 1
EQUIPMENT = ("vessel", "steam_generator", "piping")
STATES = ("gas", "liquid")
GROUPS = ("group_1", "group_2")
SPECIAL = ("none", "unstable_gas", "portable_extinguisher_or_breathing_bottle", "above_350_degC")

PED = Source(
    title="Directive 2014/68/EU of the European Parliament and of the Council of 15 May 2014 on the making "
    "available on the market of pressure equipment (Official Journal L 189, 27.6.2014): Article 1, Article 4, "
    "Article 13 and Annex II, tables 1 to 9",
    publisher="European Union",
    license_status="method_cited",
    note="Read from the Official Journal text as adopted: the limits of Article 4(1) above which the essential "
    "safety requirements apply, and the nine conformity assessment charts of Annex II, whose demarcation "
    "lines are labelled with their values (PS, V, PS·V, DN and PS·DN) and mark the upper limit of each "
    "category, so a point on a line takes the lower category. The exceptions printed under tables 1, 2, 6 "
    "and 7 are applied through special_case. The fluid group (Article 13) and whether the fluid counts as a "
    "gas or a liquid (Article 4) are inputs. Later amendments, the guidelines of the Commission working "
    "group and national transpositions were not read. No published worked example was found; the "
    "verification cases are read off the charts point by point.",
)


def _vessel_gas_1(ps, v):
    if v <= 1.0:
        return 0 if ps <= 200.0 else 3 if ps <= 1000.0 else 4
    x = ps * v
    return 0 if x <= 25.0 else 1 if x <= 50.0 else 2 if x <= 200.0 else 3 if x <= 1000.0 else 4


def _vessel_gas_2(ps, v):
    if v <= 1.0:
        return 0 if ps <= 1000.0 else 3 if ps <= 3000.0 else 4
    x = ps * v
    if x <= 1000.0:
        return 0 if x <= 50.0 else 1 if x <= 200.0 else 2
    return 3 if x <= 3000.0 or ps <= 4.0 else 4


def _vessel_liquid_1(ps, v):
    if v <= 1.0:
        return 0 if ps <= 500.0 else 2
    if ps * v <= 200.0:
        return 0
    return 1 if ps <= 10.0 else 2 if ps <= 500.0 else 3


def _vessel_liquid_2(ps, v):
    if v <= 10.0:
        return 0 if ps <= 1000.0 else 1
    if ps <= 10.0 or ps * v <= 10000.0:
        return 0
    return 1 if ps <= 500.0 else 2


def _steam_generator(ps, v):
    if v <= 2.0:
        return 0
    if ps > 32.0 or v > 1000.0:
        return 4
    x = ps * v
    return 1 if x <= 50.0 else 2 if x <= 200.0 else 3 if x <= 3000.0 else 4


def _piping_gas_1(ps, dn):
    if dn <= 25.0:
        return 0
    x = ps * dn
    if dn <= 100.0:
        return 1 if x <= 1000.0 else 2
    return 2 if dn <= 350.0 and x <= 3500.0 else 3


def _piping_gas_2(ps, dn):
    x = ps * dn
    if dn <= 32.0 or x <= 1000.0:
        return 0
    if dn <= 100.0 or x <= 3500.0:
        return 1
    return 2 if dn <= 250.0 or x <= 5000.0 else 3


def _piping_liquid_1(ps, dn):
    if dn <= 25.0 or ps * dn <= 2000.0:
        return 0
    return 1 if ps <= 10.0 else 2 if ps <= 500.0 else 3


def _piping_liquid_2(ps, dn):
    if ps <= 10.0 or dn <= 200.0 or ps * dn <= 5000.0:
        return 0
    return 1 if ps <= 500.0 else 2


TABLES = {
    ("vessel", "gas", "group_1"): (1, _vessel_gas_1),
    ("vessel", "gas", "group_2"): (2, _vessel_gas_2),
    ("vessel", "liquid", "group_1"): (3, _vessel_liquid_1),
    ("vessel", "liquid", "group_2"): (4, _vessel_liquid_2),
    ("piping", "gas", "group_1"): (6, _piping_gas_1),
    ("piping", "gas", "group_2"): (7, _piping_gas_2),
    ("piping", "liquid", "group_1"): (8, _piping_liquid_1),
    ("piping", "liquid", "group_2"): (9, _piping_liquid_2),
}
SPECIAL_TABLES = {
    "unstable_gas": (1, 6),
    "portable_extinguisher_or_breathing_bottle": (2,),
    "above_350_degC": (7,),
}


def _need(v, name: str, what: str) -> float:
    if v[name] is None:
        raise CalcError("missing_input", f"{CALC_ID}: {name} is needed for {what}.", hint=f"Give {name}.")
    return v[name]


def _formula(v, ctx):
    ps = v["max_allowable_pressure"]
    if ps <= SCOPE_PRESSURE:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the maximum allowable pressure ({ps:g} bar) is not above "
            "0.5 bar, so the equipment is outside the Directive (Article 1).",
            hint="The Directive covers equipment with a maximum allowable pressure above 0.5 bar.",
        )
    kind = v["equipment"]
    if kind == "steam_generator":
        table, rule = 5, _steam_generator
        size = _need(v, "volume", "a steam generator")
    else:
        if v["fluid_state"] is None or v["fluid_group"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: fluid_state and fluid_group are needed for a {kind}.",
                hint="Give fluid_state (gas or liquid) and fluid_group (group_1 or group_2).",
            )
        table, rule = TABLES[(kind, v["fluid_state"], v["fluid_group"])]
        size = _need(v, "nominal_size", "piping") if kind == "piping" else _need(v, "volume", "a vessel")
    special = v["special_case"]
    if special != "none" and table not in SPECIAL_TABLES[special]:
        allowed = " and ".join(str(t) for t in SPECIAL_TABLES[special])
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the exception {special} belongs to table {allowed} of "
            f"Annex II, but these inputs fall under table {table}.",
            hint="Use special_case none, or correct the equipment, fluid state or fluid group.",
        )
    chart = rule(ps, size)
    category = chart
    if special == "unstable_gas" and chart in (1, 2):
        category = 3
    elif special == "portable_extinguisher_or_breathing_bottle" and chart < 3:
        category = 3
    elif special == "above_350_degC" and chart == 2:
        category = 3
    if category != chart:
        ctx.warn(
            "raised_by_exception",
            f"The chart gives {'no category' if chart == 0 else 'category ' + 'I' * chart}; the exception "
            f"printed under table {table} raises it to category III.",
        )
    if category == 0:
        ctx.warn(
            "sound_engineering_practice",
            "At or below the limits of Article 4(1): Article 4(3) applies, sound engineering practice, and the "
            "equipment must not bear the CE marking.",
        )
    return {
        "category": float(category),
        "chart_category": float(chart),
        "annex_table": float(table),
        "pressure_size_product": ps * size,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Category of pressure equipment under the EU Pressure Equipment Directive (2014/68/EU)",
        version="1.0.0",
        summary=(
            "Finds the conformity assessment category (I to IV, or Article 4(3) sound engineering practice) of a "
            "vessel, steam generator or piping from the maximum allowable pressure, the volume or nominal size, "
            "the fluid state and the fluid group, using the nine charts of Annex II of Directive 2014/68/EU."
        ),
        keywords=(
            "PED category",
            "Pressure Equipment Directive",
            "2014/68/EU",
            "conformity assessment",
            "sound engineering practice",
            "SEP",
            "fluid group",
            "PS·V",
            "CE marking pressure vessel",
            "欧盟承压设备指令",
            "承压设备分类",
            "PED 类别",
            "流体组别",
        ),
        inputs=(
            Param(
                "equipment",
                "vessel; steam_generator for fired or otherwise heated equipment with a risk of overheating that "
                "makes steam or superheated water above 110 °C; or piping.",
                kind="choice",
                choices=EQUIPMENT,
            ),
            Param(
                "max_allowable_pressure",
                "Maximum allowable pressure PS, gauge.",
                unit="bar",
                symbol="PS",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "volume",
                "Internal volume of the vessel or steam generator (of each chamber).",
                unit="L",
                symbol="V",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "nominal_size",
                "Nominal size DN of the piping.",
                unit="1",
                symbol="DN",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "fluid_state",
                "gas covers gases, liquefied gases, gases dissolved under pressure, vapours and liquids whose "
                "vapour pressure at the maximum allowable temperature is more than 0.5 bar above atmospheric; "
                "liquid covers other liquids. Not used for a steam generator.",
                kind="choice",
                choices=STATES,
                required=False,
            ),
            Param(
                "fluid_group",
                "Fluid group of Article 13: group_1 for the hazardous classes listed there (explosive, flammable, "
                "pyrophoric, oxidising, acutely toxic and others), group_2 for all other fluids. Not used for a "
                "steam generator.",
                kind="choice",
                choices=GROUPS,
                required=False,
            ),
            Param(
                "special_case",
                "Exception printed under a chart: unstable_gas (tables 1 and 6), "
                "portable_extinguisher_or_breathing_bottle (table 2), above_350_degC for piping carrying fluid "
                "hotter than 350 °C (table 7).",
                kind="choice",
                choices=SPECIAL,
                default="none",
                default_reason="the exceptions apply only to the cases named",
            ),
        ),
        outputs=(
            Output(
                "category", "Category: 1 to 4 for I to IV; 0 for Article 4(3), sound engineering practice.", "1", "cat"
            ),
            Output(
                "chart_category", "Category read from the chart before any exception.", "1", "cat_0", intermediate=True
            ),
            Output("annex_table", "Number of the Annex II table used.", "1", "table"),
            Output(
                "pressure_size_product",
                "PS·V in bar·L for a vessel or steam generator, PS·DN in bar for piping.",
                "1",
                "PS·V",
            ),
        ),
        formulas=(
            "table 1 (vessel, gas, group 1), V > 1 L: PS·V ≤ 25 → Art. 4(3); ≤ 50 → I; ≤ 200 → II; ≤ 1000 → III; "
            "above → IV.   V ≤ 1 L: PS ≤ 200 → Art. 4(3); ≤ 1000 → III; above → IV",
            "table 2 (vessel, gas, group 2), V > 1 L: PS·V ≤ 50 → Art. 4(3); ≤ 200 → I; ≤ 1000 → II; ≤ 3000 or "
            "PS ≤ 4 → III; otherwise IV.   V ≤ 1 L: PS ≤ 1000 → Art. 4(3); ≤ 3000 → III; above → IV",
            "table 3 (vessel, liquid, group 1), V > 1 L: PS·V ≤ 200 → Art. 4(3); else PS ≤ 10 → I; ≤ 500 → II; "
            "above → III.   V ≤ 1 L: PS ≤ 500 → Art. 4(3); above → II",
            "table 4 (vessel, liquid, group 2), V > 10 L: PS ≤ 10 or PS·V ≤ 10000 → Art. 4(3); else PS ≤ 500 → I; "
            "above → II.   V ≤ 10 L: PS ≤ 1000 → Art. 4(3); above → I",
            "table 5 (steam generator): V ≤ 2 L → Art. 4(3); PS > 32 or V > 1000 L → IV; else PS·V ≤ 50 → I; "
            "≤ 200 → II; ≤ 3000 → III; above → IV",
            "table 6 (piping, gas, group 1): DN ≤ 25 → Art. 4(3); DN ≤ 100: PS·DN ≤ 1000 → I, above → II; "
            "DN ≤ 350 and PS·DN ≤ 3500 → II; otherwise III",
            "table 7 (piping, gas, group 2): DN ≤ 32 or PS·DN ≤ 1000 → Art. 4(3); DN ≤ 100 or PS·DN ≤ 3500 → I; "
            "DN ≤ 250 or PS·DN ≤ 5000 → II; otherwise III",
            "table 8 (piping, liquid, group 1): DN ≤ 25 or PS·DN ≤ 2000 → Art. 4(3); else PS ≤ 10 → I; ≤ 500 → II; "
            "above → III",
            "table 9 (piping, liquid, group 2): PS ≤ 10 or DN ≤ 200 or PS·DN ≤ 5000 → Art. 4(3); else PS ≤ 500 → I; "
            "above → II",
        ),
        assumptions=(
            "The equipment is within the Directive and not one of the exclusions of Article 1(2).",
            "A point on a demarcation line takes the lower category.",
        ),
        limitations=(
            "Safety accessories (category IV unless made for specific equipment), pressure accessories (use the "
            "vessel or piping table, the higher of the two where both apply), assemblies and pressure cookers "
            "are not worked out here.",
            "A vessel with several chambers takes the highest category of its chambers; run each chamber.",
            "The fluid group must be found from Article 13 and the classification of the fluid; this "
            "calculation does not classify fluids.",
        ),
        sources=(PED,),
        related=("mechanical/V-1009", "mechanical/V-1004"),
        formula=_formula,
    )
)

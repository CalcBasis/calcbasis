"""mechanical/G-9207 — live loads on industrial working platforms, stairs and walkways to GB 50009-2012 5.2."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-9207"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

# GB 50009-2012 5.2.2 (kN/m²) and 5.2.3 minimum factors.
MINIMUM = {"working_platform": 2.0, "production_stair": 3.5, "visitor_corridor": 3.5}
PSI_C_MIN = 0.7
PSI_F_MIN = 0.7
PSI_Q_MIN = 0.6

GB = Source(
    title="GB 50009-2012 Load code for the design of building structures, clauses 5.2.1 to 5.2.3",
    license_status="method_cited",
    note="5.2.2: operating load on industrial floors (working platforms included) outside equipment areas, "
    "covering workers, tools and small amounts of material, may be taken as a uniform 2.0 kN/m²; inside the area "
    "occupied by equipment the operating and stacking loads need not be considered; stairs of production "
    "workshops not less than 3.5 kN/m²; visitor corridors 3.5 kN/m². Commentary 5.2.2: 2.5 kN/m² for workshops "
    "with much stacked material such as machining shops, up to 4 kN/m². 5.2.3: combination and frequent value "
    "factors not less than 0.7, quasi-permanent factor not less than 0.6. 5.2.1: equipment, piping and stacking "
    "loads by the actual case, with a dynamic factor of 1.05 to 1.1 in the commentary. Read on the text copy of "
    "the code on yuanlin8.com; these clauses are not marked as superseded by GB 55001-2021.",
)


def _formula(v, ctx):
    use = v["area_use"]
    q_min = MINIMUM[use]
    q = v["live_load"] if v["live_load"] is not None else q_min
    if q < q_min - 1e-12:
        ctx.warn("below_code_value", f"{q:.2f} kN/m² is below the {q_min:.1f} kN/m² of GB 50009 5.2.2.")
    area = v["area"]
    a_eq = v["equipment_area"]
    if a_eq > area:
        raise CalcError("invalid_value", "The equipment area cannot exceed the platform area.",
                        hint="Check equipment_area.")  # fmt: skip
    if a_eq > 0 and use != "working_platform":
        ctx.warn("equipment_area_ignored", "Equipment areas are deducted only on working platforms.")
        a_eq = 0.0
    loaded = area - a_eq
    total = q * loaded
    psi_c, psi_f, psi_q = v["psi_c"], v["psi_f"], v["psi_q"]
    for name, val, lo in (("ψc", psi_c, PSI_C_MIN), ("ψf", psi_f, PSI_F_MIN), ("ψq", psi_q, PSI_Q_MIN)):
        if val < lo - 1e-12:
            ctx.warn("factor_below_minimum", f"{name} = {val} is below the 5.2.3 minimum {lo}.")
    equipment = v["equipment_load"] * v["dynamic_factor"]
    width = v["tributary_width"]
    return {
        "live_load_used": q,
        "loaded_area": loaded,
        "operating_load": total,
        "equipment_load_dynamic": equipment,
        "total_live_load": total + equipment,
        "line_load": q * width if width is not None else None,
        "combination_value": psi_c * (total + equipment),
        "frequent_value": psi_f * (total + equipment),
        "quasi_permanent_value": psi_q * (total + equipment),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Live load on industrial platforms, stairs and corridors to GB 50009",
        version="1.0.0",
        summary=(
            "Operating live load on a steel working platform to GB 50009-2012 5.2.2 (2.0 kN/m² outside the "
            "equipment footprint, 3.5 kN/m² for workshop stairs and visitor corridors), equipment loads with a "
            "dynamic factor, the line load on a beam, and the combination, frequent and quasi-permanent values with "
            "the 5.2.3 minimum factors."
        ),
        keywords=(
            "platform live load",
            "operating load 2.0 kN/m2",
            "industrial platform load",
            "检修平台活荷载",
            "工作平台 操作荷载",
            "钢平台 活荷载",
        ),
        inputs=(
            Param(
                "area_use",
                "Use of the area.",
                kind="choice",
                choices=("working_platform", "production_stair", "visitor_corridor"),
                symbol="use",
            ),
            Param(
                "area",
                "Plan area considered (whole platform or a member's tributary area).",
                unit="m**2",
                symbol="A",
                **_POS,
            ),
            Param(
                "equipment_area",
                "Area occupied by equipment, where no operating load is placed.",
                unit="m**2",
                symbol="A_e",
                required=False,
                default=0.0,
                default_reason="No equipment.",
                hard_min=0.0,
            ),
            Param(
                "live_load",
                "Uniform live load; leave empty for the 5.2.2 value.",
                unit="kN/m**2",
                symbol="q",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "equipment_load",
                "Weight of equipment and piping on the area.",
                unit="kN",
                symbol="G_e",
                required=False,
                default=0.0,
                default_reason="No equipment.",
                hard_min=0.0,
            ),
            Param(
                "dynamic_factor",
                "Dynamic factor on the equipment load (commentary 5.2.1: 1.05 to 1.1, special machines 1.2 to 1.3).",
                symbol="μ",
                required=False,
                default=1.0,
                default_reason="Static equipment.",
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param(
                "tributary_width",
                "Tributary width of a beam, for its line load.",
                unit="m",
                symbol="b",
                required=False,
                **_POS,
            ),
            Param(
                "psi_c",
                "Combination value factor.",
                symbol="ψ_c",
                required=False,
                default=0.7,
                default_reason="5.2.3 minimum.",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "psi_f",
                "Frequent value factor.",
                symbol="ψ_f",
                required=False,
                default=0.7,
                default_reason="5.2.3 minimum.",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "psi_q",
                "Quasi-permanent value factor.",
                symbol="ψ_q",
                required=False,
                default=0.6,
                default_reason="5.2.3 minimum.",
                hard_min=0.0,
                hard_max=1.0,
            ),
        ),  # fmt: skip
        outputs=(
            Output("live_load_used", "Uniform live load used.", "kN/m**2", "q"),
            Output("total_live_load", "Operating load plus equipment load.", "kN", "Q"),
            Output("line_load", "q·b on a beam.", "kN/m", "w"),
            Output("combination_value", "ψc·Q.", "kN", "ψ_cQ"),
            Output("frequent_value", "ψf·Q.", "kN", "ψ_fQ"),
            Output("quasi_permanent_value", "ψq·Q.", "kN", "ψ_qQ"),
            Output("loaded_area", "A − A_e.", "m**2", "A − A_e", intermediate=True),
            Output("operating_load", "q·(A − A_e).", "kN", "Q_op", intermediate=True),
            Output("equipment_load_dynamic", "μ·G_e.", "kN", "μG_e", intermediate=True),
        ),  # fmt: skip
        formulas=(
            "q = 2.0 kN/m² (platform),  3.5 kN/m² (workshop stair, visitor corridor)",
            "Q = q·(A − A_e) + μ·G_e,   w = q·b",
            "ψ_c ≥ 0.7,  ψ_f ≥ 0.7,  ψ_q ≥ 0.6",
        ),
        assumptions=("Equipment and stacked material are entered by their actual weights.",),
        limitations=(
            "Equivalent uniform loads for heavy local loads (appendix C) and the workshop values of appendix D are "
            "not covered; ASCE 7 and PIP platform loads are not covered.",
        ),
        sources=(GB,),
        related=("mechanical/G-9201", "mechanical/G-9202", "mechanical/G-9204"),
        formula=_formula,
    )
)

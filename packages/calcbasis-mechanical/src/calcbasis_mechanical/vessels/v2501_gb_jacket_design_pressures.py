"""mechanical/V-2501 — calculation pressures of the parts of a jacketed vessel (GB/T 150.3 annex G)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-2501"

GB1503_G = Source(
    title="GB/T 150.3-2024, Pressure vessels, Part 3: Design, annex G (jacketed vessels), clause G.4.1.2",
    publisher="SAC (Standardization Administration of China)",
    license_status="method_cited",
    note="Read from the standard: clause G.4.1.2.2 and the four rows of table G.1 for full jackets and "
    "stay-tube (honeycomb) jackets. The verification cases are separate arithmetic on these rules; no "
    "published worked example was found to compare with. ASME VIII-1 appendix 9 and HG/T 20582 were not "
    "read and are not covered. The standard's text is not reproduced here.",
)


def _formula(v, ctx):
    p1, p2, pt2 = v["inner_design_pressure"], v["jacket_design_pressure"], v["jacket_test_pressure"]
    if p1 == 0.0 and p2 == 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: both design pressures are zero.",
            hint="Give the design pressure of the inner vessel and of the jacket, negative for vacuum.",
        )
    if p1 >= 0.0 and p2 >= 0.0:
        row, internal, external = 1, p1, p2
    elif p1 < 0.0 and p2 >= 0.0:
        row, internal, external = 2, 0.0, p2 - p1
    elif p1 >= 0.0:
        row, internal, external = 3, p1 - p2, 0.0
    else:
        row, internal, external = 4, -p2, -p1
    if pt2 < abs(p2):
        ctx.warn(
            "test_pressure_below_design",
            f"The jacket test pressure {pt2:g} MPa is below the jacket design pressure {abs(p2):g} MPa.",
        )
    return {
        "common_internal_pressure": internal,
        "common_external_pressure": external,
        "common_external_test_pressure": pt2,
        "jacket_pressure": p2,
        "inner_pressure": p1,
        "pressure_case": float(row),
    }


def _p(name, text, symbol, **kw):
    return Param(name, text, unit="MPa", symbol=symbol, **kw)


register(
    Calculation(
        id=CALC_ID,
        name="Calculation pressures of jacketed vessel parts (GB/T 150.3 annex G)",
        version="1.0.0",
        summary=(
            "Pressures to design each part of a vessel with a full jacket or a stay-tube jacket for, to "
            "GB/T 150.3-2024 annex G: the jacket, the parts of the inner vessel outside the jacket, and the "
            "wall shared by both chambers, which sees internal pressure, external pressure and the external "
            "pressure of the jacket pressure test."
        ),
        keywords=(
            "jacketed vessel",
            "jacket design pressure",
            "common element",
            "inner shell external pressure",
            "GB/T 150.3 annex G",
            "夹套容器",
            "夹套计算压力",
            "公用元件",
            "内筒外压",
            "夹套设计压力",
        ),
        inputs=(
            _p(
                "inner_design_pressure",
                "Design pressure of the inner vessel, gauge; negative for vacuum.",
                "P_1",
                hard_min=-0.1,
            ),
            _p(
                "jacket_design_pressure",
                "Design pressure of the jacket, gauge; negative for vacuum.",
                "P_2",
                hard_min=-0.1,
            ),
            _p(
                "jacket_test_pressure",
                "Pressure of the jacket pressure test.",
                "P_T2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output(
                "common_external_pressure",
                "External pressure for the design of the wall shared by both chambers; 0 when this case has none.",
                "MPa",
                "P_c1,ext",
            ),
            Output(
                "common_internal_pressure",
                "Internal pressure for the design of the shared wall; 0 when this case has none.",
                "MPa",
                "P_c1,int",
            ),
            Output(
                "common_external_test_pressure",
                "External pressure on the shared wall in the jacket test, for the stability check.",
                "MPa",
                "P_c1,T",
            ),
            Output("jacket_pressure", "Calculation pressure of the jacket.", "MPa", "P_c2"),
            Output(
                "inner_pressure",
                "Calculation pressure of the inner vessel's parts outside the jacket.",
                "MPa",
                "P_c1",
            ),
            Output("pressure_case", "Row of the standard's table that applies (1 to 4).", "1", "case", True),
        ),
        formulas=(
            "P_1 ≥ 0, P_2 ≥ 0:   P_c1,int = P_1,   P_c1,ext = P_2",
            "P_1 < 0, P_2 ≥ 0:   P_c1,ext = P_2 − P_1",
            "P_1 ≥ 0, P_2 < 0:   P_c1,int = P_1 − P_2",
            "P_1 < 0, P_2 < 0:   P_c1,int = −P_2,   P_c1,ext = −P_1",
            "P_c1,T = P_T2;   P_c2 = P_2;   P_c1 = P_1 (parts outside the jacket)",
        ),
        assumptions=(
            "The pressures on the two sides of the shared wall can rise and fall separately, so the wall has "
            "to carry the highest pressure from either side alone.",
            "Liquid head and the pressure drop of internals are left out, as in the clause; add them where "
            "they matter.",
        ),
        limitations=(
            "For full jackets and stay-tube (honeycomb) jackets. For half-pipe jackets the inner vessel is "
            "designed as if it had no jacket.",
            "When both pressures are certain to rise and fall together, the standard allows the shared wall to "
            "be designed for the pressure difference instead; that case is not covered.",
            "Gives pressures only. The thicknesses follow from the internal-pressure and external-pressure "
            "rules, and the design temperature of the shared wall has to cover both media.",
        ),
        sources=(GB1503_G,),
        related=("mechanical/V-2502", "mechanical/V-2505", "mechanical/V-3010", "mechanical/V-2508"),
        formula=_formula,
    )
)

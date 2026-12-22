"""mechanical/V-1009 — whether a vessel falls within the scope of ASME VIII-1 (U-1 limits)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-1009"

U1 = Source(
    title="ASME Boiler and Pressure Vessel Code, Section VIII, Division 1, U-1: scope",
    license_status="method_cited",
    note="Outside the scope (U-1(c)(2)), among others: vessels with an internal or external pressure not "
    "exceeding 100 kPa (15 psi); vessels with an inside diameter, width, height or cross-section diagonal not "
    "exceeding 152 mm (6 in), whatever the length; vessels containing water under pressure, air cushion "
    "included, with design pressure not above 2 MPa (300 psi) and design temperature not above 99 °C (210 °F). "
    "Above 20 MPa (3000 psi) additions to the rules may be needed (U-1(d)). Small vessels may be exempt from "
    "inspection by an Authorized Inspector (U-1(j)): at most 0.14 m³ (5 ft³) and 1.7 MPa (250 psi), 0.08 m³ "
    "(3 ft³) and 2.4 MPa (350 psi), or 0.04 m³ (1.5 ft³) and 4.1 MPa (600 psi). First restated from memory; "
    "checked on 2026-12-22 against U-1(c)(2)(f), (h), (i), U-1(d) and U-1(j) in the text of ASME VIII-1, 2010 edition, as incorporated by reference and reproduced in Appendix C of the Wisconsin Administrative Code, chapter SPS 341 (docs.legis.wisconsin.gov), which give "
    "the same limits. The other exclusions (fired heaters, piping components, rotating "
    "machinery casings, hot water storage tanks, vessels for human occupancy) are judged by service, not "
    "numbers. Jurisdictions may regulate vessels the Code leaves out.",
)

SERVICES = ("general", "water_with_or_without_air_cushion")
TOL = 1.0e-9
UM_STEPS = ((0.04, 4.1), (0.08, 2.4), (0.14, 1.7))


def _formula(v, ctx):
    pressure, size = v["design_pressure"], v["inside_dimension"]
    reasons = []
    if pressure <= 0.1 * (1.0 + TOL):
        reasons.append("pressure not above 100 kPa")
    if size <= 152.0 * (1.0 + TOL):
        reasons.append("inside dimension not above 152 mm")
    temperature = v["design_temperature"]
    if (
        v["service"] == SERVICES[1]
        and temperature is not None
        and pressure <= 2.0 * (1.0 + TOL)
        and temperature <= 99.0 + TOL
    ):
        reasons.append("water service not above 2 MPa and 99 °C")
    in_scope = not reasons
    out = {
        "in_scope": 1.0 if in_scope else 0.0,
        "pressure_ratio": pressure / 0.1,
        "dimension_ratio": size / 152.0,
    }
    if reasons:
        ctx.warn("outside_scope", "Outside the scope of Division 1: " + "; ".join(reasons) + ".")
    if in_scope and pressure > 20.0:
        ctx.warn(
            "above_3000_psi", "Above 20 MPa additions to the Division 1 rules may be needed; consider Division 2 or 3."
        )
    volume = v["volume"]
    if volume is not None:
        limit = next((p for vol, p in UM_STEPS if volume <= vol * (1.0 + TOL)), None)
        small = limit is not None and pressure <= limit * (1.0 + TOL)
        out["inspection_exempt"] = 1.0 if (in_scope and small) else 0.0
        if limit is not None:
            out["exemption_pressure_limit"] = limit
        if in_scope and small:
            ctx.warn("small_vessel_exemption", "Small enough for the U-1(j) exemption from inspection (UM designator).")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Scope of ASME VIII-1: pressure, size and volume limits (U-1)",
        version="1.0.0",
        summary=(
            "Checks the numeric scope limits of ASME VIII-1 U-1: the 100 kPa pressure and 152 mm size "
            "exclusions, the water-service exclusion, the 20 MPa caution and the small-vessel exemption from "
            "inspection."
        ),
        keywords=(
            "ASME VIII-1 scope",
            "U-1",
            "15 psi",
            "6 inch diameter",
            "UM stamp",
            "管辖范围",
            "是否属于压力容器",
            "规范适用范围",
        ),
        inputs=(
            Param(
                "design_pressure",
                "Internal or external design pressure (gauge).",
                unit="MPa",
                symbol="P",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "inside_dimension",
                "Inside diameter, or the largest of width, height and cross-section diagonal.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "service",
                "General service, or a vessel containing water under pressure.",
                kind="choice",
                choices=SERVICES,
                default="general",
                default_reason="the water exclusion applies only to water service",
            ),
            Param("design_temperature", "Design temperature (water service).", unit="degC", symbol="T", required=False),
            Param(
                "volume",
                "Vessel volume (optional, for the small-vessel exemption).",
                unit="m**3",
                symbol="V",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output(
                "in_scope", "1 when the numeric limits put the vessel within Division 1, 0 otherwise.", "1", "scope"
            ),
            Output("inspection_exempt", "1 when the small-vessel exemption from inspection applies.", "1", "UM"),
            Output("pressure_ratio", "Design pressure over 100 kPa.", "1", "P/P_0"),
            Output("dimension_ratio", "Inside dimension over 152 mm.", "1", "D/D_0"),
            Output(
                "exemption_pressure_limit",
                "Pressure limit of the small-vessel exemption for this volume.",
                "MPa",
                "P_UM",
            ),
        ),
        formulas=(
            "in scope when P > 100 kPa and D > 152 mm (and, for water, P > 2 MPa or T > 99 °C)",
            "inspection exemption: V ≤ 0.14 m³ and P ≤ 1.7 MPa, V ≤ 0.08 m³ and P ≤ 2.4 MPa, or V ≤ 0.04 m³ and P ≤ 4.1 MPa",
        ),
        assumptions=("The vessel is not one of the service-based exclusions of U-1(c)(2).",),
        limitations=(
            "Only the numeric limits are checked; local law may require registration or Code construction "
            "for vessels outside the Code scope.",
            "A vessel outside the scope may still be built and stamped to the Code if it meets all its rules.",
        ),
        sources=(U1,),
        related=("mechanical/V-1004", "mechanical/V-1313", "mechanical/V-1011"),
        formula=_formula,
    )
)

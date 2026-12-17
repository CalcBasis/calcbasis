"""mechanical/V-2103 — hemispherical head under internal pressure, ASME VIII-1 UG-32."""

from __future__ import annotations

from calcbasis import Calculation, Source, register

from .v2003_sphere_thickness import FORMULAS, INPUTS, OUTPUTS, evaluate

CALC_ID = "mechanical/V-2103"

UG32E = Source(
    title="ASME Boiler and Pressure Vessel Code, Section VIII Division 1, UG-32 (formed heads, pressure on "
    "concave side), hemispherical heads, and Mandatory Appendix 1-1",
    license_status="method_cited",
    note="t = P·L/(2·S·E − 0.2·P) with L the inside spherical radius, valid for t ≤ 0.356·L or "
    "P ≤ 0.665·S·E; the same formula as for a spherical shell. On 2026-12-16 the formula was checked against "
    "a university summary of the code rules (University of Washington ME 356, Table 9.3) and the limits "
    "against the sample chapter of Moss, Pressure Vessel Design Manual (Elsevier). The code text itself was "
    "not read against the current edition.",
    url="https://faculty.washington.edu/vkumar/me356/pv_rules.pdf",
)

register(
    Calculation(
        id=CALC_ID,
        name="Hemispherical head thickness under internal pressure (ASME VIII-1)",
        version="1.0.0",
        summary=(
            "Minimum thickness of a hemispherical head with pressure on the concave side by ASME VIII-1 UG-32, "
            "on the inside or the outside diameter of the head; with a nominal thickness it also returns the "
            "pressure that thickness allows."
        ),
        keywords=(
            "hemispherical head thickness",
            "hemi head",
            "UG-32",
            "ASME VIII-1",
            "formed head",
            "半球形封头",
            "半球封头厚度",
            "球形封头",
        ),
        inputs=INPUTS,
        outputs=OUTPUTS,
        formulas=FORMULAS,
        assumptions=(
            "Pressure on the concave side only.",
            "The spherical radius is half the head diameter; with the inside diameter it is taken in the "
            "corroded condition, D/2 + c.",
            "E is the efficiency of the joints in the head, including the joint between head and shell.",
        ),
        limitations=(
            "Thin heads only: P up to 0.665·S·E. Above that use mechanical/V-2004 with the spherical shape.",
            "Thinning during forming and the minimum thicknesses of UG-16 are not applied.",
            "A hemispherical head is about half as thick as the shell it closes; the taper between the two "
            "is a detail of the code that is not checked here.",
        ),
        sources=(UG32E,),
        related=("mechanical/V-2003", "mechanical/V-2101", "mechanical/V-2102", "mechanical/V-2002"),
        formula=lambda v, ctx: evaluate(v, ctx, CALC_ID),
    )
)

"""mechanical/F-1202 — secant, tangent, isothermal and isentropic bulk modulus of oil."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import pressure
from ._oil import positive

CALC_ID = "mechanical/F-1202"

ISO_6073 = Source(
    title="ISO 6073:1997 Petroleum products: prediction of the bulk moduli of petroleum fluids used in hydraulic fluid "
    "power systems (official preview)",
    publisher="ISO",
    license_status="method_cited",
    year=1997,
    section="Clause 4, definitions, and 7.4.3",
    url="https://cdn.standards.iteh.ai/samples/26623/388a66ddacc34d83b551f6904fb92fae/ISO-6073-1997.pdf",
    note="The free preview was read for the definitions of the four moduli and for V/V_0 = 1 - p/B. The prediction "
    "charts and the examples of annex A are not part of the preview.",
)
GHOLIZADEH_REVIEW = Source(
    title="Fluid bulk modulus: a literature survey",
    publisher="International Journal of Fluid Power (H. Gholizadeh, R. Burton, G. Schoenau)",
    license_status="method_cited",
    section="Table 1 and equations 8 to 11",
    url="https://journals.riverpublishers.com/index.php/IJFP/article/download/430/211/1087",
    note="Read for the straight line of the secant modulus over the pressure (up to about 80 MPa for mineral oil), "
    "the slope 5.30, the ratio of the moduli c_p/c_v and the four values of a typical oil at 50 MPa and 20 °C: "
    "1.88, 2.15, 2.15 and 2.41 GPa.",
)
SECANT_LINE = Source(
    title="CalcBasis derivation of the tangent modulus",
    license_status="own_derivation",
    note="K = -V·dp/dV with V = V_0·(1 - p/B) and B = B_0 + m·p gives K = B·(B - p)/B_0.",
)


def _formula(v, ctx):
    slope = v["pressure_slope"]
    zero = v["known_secant_modulus"] - slope * v["known_pressure"] / 10.0
    if zero <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the modulus at atmospheric pressure would not be positive. No result is returned.",
            hint="Check the units of the modulus and of the pressure at which it is known.",
        )
    p = v["pressure"] / 10.0
    secant = zero + slope * p
    if secant <= p:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the pressure is as large as the modulus. No result is returned.",
            hint="Check the units of the pressure and of the modulus.",
        )
    tangent = secant * (secant - p) / zero
    return {
        "secant_modulus": secant,
        "tangent_modulus": tangent,
        "isentropic_tangent_modulus": v["heat_capacity_ratio"] * tangent,
        "volume_reduction": p / secant,
        "zero_pressure_modulus": zero,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Bulk modulus of hydraulic oil: secant, tangent, isothermal and isentropic",
        version="1.0.0",
        summary=(
            "Turns one known bulk modulus of an oil into the others at the working pressure: the secant modulus for "
            "the whole compression from zero, the tangent modulus for small changes around the working pressure, and "
            "the isentropic tangent modulus for fast changes."
        ),
        keywords=(
            "secant bulk modulus",
            "tangent bulk modulus",
            "isothermal bulk modulus",
            "isentropic bulk modulus",
            "adiabatic bulk modulus",
            "ISO 6073",
            "oil compressibility",
            "体积弹性模量",
            "割线模量",
            "切线模量",
            "绝热体积模量",
            "等温体积模量",
        ),
        inputs=(
            positive("known_secant_modulus", "Known isothermal secant bulk modulus of the oil.", "MPa", "B_k"),
            pressure(
                "known_pressure",
                "Pressure at which that modulus is known.",
                "p_k",
                required=False,
                default=0.0,
                default_reason="value at atmospheric pressure",
            ),
            Param(
                "pressure",
                "Working pressure.",
                unit="bar",
                symbol="p",
                hard_min=0.0,
                soft_max=800.0,
                range_reason="the straight line over the pressure holds up to about 800 bar for mineral oil",
            ),
            Param(
                "pressure_slope",
                "Growth of the secant modulus with the pressure.",
                symbol="m",
                required=False,
                default=5.3,
                default_reason="mineral oil, Klaus and O'Brien as cited in the literature survey",
                hard_min=0.0,
                soft_max=10.0,
                range_reason="mineral oil lies near 5; check the value",
            ),
            Param(
                "heat_capacity_ratio",
                "Ratio c_p/c_v of the oil, the isentropic over the isothermal modulus.",
                symbol="κ",
                required=False,
                default=1.12,
                default_reason="2.41/2.15 GPa of the typical oil in table 1 of the literature survey",
                hard_min=1.0,
                soft_max=1.3,
                range_reason="hydraulic oils lie near 1.1 to 1.2",
            ),
        ),
        outputs=(
            Output("secant_modulus", "Isothermal secant modulus at the working pressure.", "MPa", "B"),
            Output("tangent_modulus", "Isothermal tangent modulus at the working pressure.", "MPa", "K_T"),
            Output(
                "isentropic_tangent_modulus",
                "Isentropic tangent modulus, for pressure waves and natural frequencies.",
                "MPa",
                "K_S",
            ),
            Output("volume_reduction", "Share of the volume lost by slow compression to this pressure.", "1", "ε"),
            Output("zero_pressure_modulus", "Modulus at atmospheric pressure.", "MPa", "B_0", intermediate=True),
        ),
        formulas=(
            "B_0 = B_k − m·p_k",
            "B = B_0 + m·p",
            "K_T = B·(B − p)/B_0",
            "K_S = κ·K_T",
            "ε = p/B",
        ),
        assumptions=("The oil holds no free air.", "The secant modulus grows with the pressure along a straight line."),
        limitations=(
            "The modulus falls when the oil gets warmer; take the known value at the working temperature.",
            "Free air and soft hoses lower the modulus of a real system much more, see mechanical/F-1204 and "
            "mechanical/F-1205.",
        ),
        sources=(ISO_6073, GHOLIZADEH_REVIEW, SECANT_LINE),
        related=("mechanical/F-1201", "mechanical/F-1203", "mechanical/F-1204", "mechanical/F-1205"),
        formula=_formula,
    )
)

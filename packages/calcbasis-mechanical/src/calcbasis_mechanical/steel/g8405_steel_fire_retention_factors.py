"""mechanical/G-8405 — reduction factors for carbon steel at elevated temperature (AISC 360 table A-4.2.1, EN 1993-1-2 table 3.1)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-8405"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC = Source(
    title="ANSI/AISC 360-22, Specification for Structural Steel Buildings",
    publisher="AISC",
    license_status="method_cited",
    section="Appendix 4.2.3b(a) and table A-4.2.1",
    note="k_E = E(T)/E = G(T)/G, k_p = F_p(T)/F_y, k_y = F_y(T)/F_y tabulated from 68°F (20°C) to 2200°F "
    "(1200°C); ambient properties are used for k_y up to 750°F (400°C); interpolation between the "
    "tabulated values is permitted. For steels with F_y up to 450 MPa. Checked against the text of "
    "ANSI/AISC 360-22 (August 1, 2022, as revised in January 2025) on 2026-12-25.",
)
EN = Source(
    title="EN 1993-1-2:2005, Eurocode 3: Design of steel structures, Part 1-2: Structural fire design",
    publisher="CEN",
    license_status="method_cited",
    section="3.2.1 and table 3.1",
    note="k_y,θ = f_y,θ/f_y, k_p,θ = f_p,θ/f_y and k_E,θ = E_a,θ/E_a for carbon steel from 20°C to 1200°C; linear "
    "interpolation may be used for intermediate temperatures. Values used as printed in the public copy, read on "
    "2026-12-19.",
)

# AISC table A-4.2.1, keyed by the °F column (the °C column is a rounded conversion): (°F, kE, kp, ky)
AISC_TABLE = (
    (68.0, 1.00, 1.00, 1.00),
    (200.0, 1.00, 1.00, 1.00),
    (400.0, 0.90, 0.80, 1.00),
    (600.0, 0.78, 0.58, 1.00),
    (750.0, 0.70, 0.42, 1.00),
    (800.0, 0.67, 0.40, 0.94),
    (1000.0, 0.49, 0.29, 0.66),
    (1200.0, 0.22, 0.13, 0.35),
    (1400.0, 0.11, 0.06, 0.16),
    (1600.0, 0.07, 0.04, 0.07),
    (1800.0, 0.05, 0.03, 0.04),
    (2000.0, 0.02, 0.01, 0.02),
    (2200.0, 0.00, 0.00, 0.00),
)
# EN 1993-1-2 table 3.1: (°C, kE, kp, ky)
EN_TABLE = (
    (20.0, 1.000, 1.000, 1.000),
    (100.0, 1.000, 1.000, 1.000),
    (200.0, 0.900, 0.807, 1.000),
    (300.0, 0.800, 0.613, 1.000),
    (400.0, 0.700, 0.420, 1.000),
    (500.0, 0.600, 0.360, 0.780),
    (600.0, 0.310, 0.180, 0.470),
    (700.0, 0.130, 0.075, 0.230),
    (800.0, 0.090, 0.050, 0.110),
    (900.0, 0.0675, 0.0375, 0.060),
    (1000.0, 0.0450, 0.0250, 0.040),
    (1100.0, 0.0225, 0.0125, 0.020),
    (1200.0, 0.0, 0.0, 0.0),
)


def _interp(table, x):
    if x <= table[0][0]:
        return table[0][1:]
    for lo, hi in zip(table[:-1], table[1:], strict=True):
        if x <= hi[0]:
            f = (x - lo[0]) / (hi[0] - lo[0])
            return tuple(a + f * (b - a) for a, b in zip(lo[1:], hi[1:], strict=True))
    return table[-1][1:]


def factors(standard, temperature_c):
    """(k_E, k_p, k_y) at a steel temperature in °C, by linear interpolation in the table of the standard."""
    if standard == "aisc_360_22":
        return _interp(AISC_TABLE, temperature_c * 9.0 / 5.0 + 32.0)
    return _interp(EN_TABLE, temperature_c)


def _formula(v, ctx):
    t = v["temperature"]
    if t > 1200.0 + 1e-9:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: {t:g} °C is above 1200 °C, the end of the table. No result is returned.",
            hint="Both tables end at 1200 °C (2200 °F), where all factors are zero.",
        )
    if v["standard"] == "aisc_360_22" and v["yield_strength"] is not None and v["yield_strength"] > 450.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: Appendix 4.2.3b covers steel with F_y up to 450 MPa. No result is returned.",
            hint="For stronger steel use properties from tests.",
        )
    ke, kp, ky = factors(v["standard"], t)
    out = {"modulus_factor": ke, "proportional_factor": kp, "yield_factor": ky}
    if v["yield_strength"] is not None:
        out["yield_at_temperature"] = ky * v["yield_strength"]
        out["proportional_limit"] = kp * v["yield_strength"]
    if v["elastic_modulus"] is not None:
        out["modulus_at_temperature"] = ke * v["elastic_modulus"]
    if ky == 0.0:
        ctx.warn("no_strength", "At 1200 °C every factor is zero: the steel has no strength or stiffness left.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Steel properties at elevated temperature: k_y, k_p, k_E (AISC 360 table A-4.2.1, EN 1993-1-2 table 3.1)",
        version="2.0.0",
        summary=(
            "Reduction factors for the yield strength k_y, proportional limit k_p and elastic modulus k_E of "
            "carbon steel at a given temperature, interpolated linearly in AISC 360-22 table A-4.2.1 or EN "
            "1993-1-2 table 3.1, with the reduced F_y(T), F_p(T) and E(T) when the ambient values are given."
        ),
        keywords=(
            "steel at elevated temperature",
            "fire reduction factors ky kp kE",
            "AISC 360 appendix 4 table A-4.2.1",
            "EN 1993-1-2 table 3.1",
            "yield strength in fire",
            "美标",
            "欧标",
            "高温下钢材强度折减",
            "火灾",
            "弹性模量折减",
        ),
        inputs=(
            Param(
                "standard",
                "aisc_360_22 (table A-4.2.1) or en_1993_1_2 (table 3.1).",
                kind="choice",
                choices=("aisc_360_22", "en_1993_1_2"),
            ),
            Param(
                "temperature",
                "Steel temperature.",
                unit="degC",
                symbol="T",
                hard_min=20.0,
            ),
            Param("yield_strength", "Ambient yield strength F_y.", unit="MPa", symbol="F_y", required=False, **_POS),
            Param("elastic_modulus", "Ambient elastic modulus E.", unit="MPa", symbol="E", required=False, **_POS),
        ),
        outputs=(
            Output("yield_factor", "k_y = F_y(T)/F_y.", "1", "k_y"),
            Output("proportional_factor", "k_p = F_p(T)/F_y.", "1", "k_p"),
            Output("modulus_factor", "k_E = E(T)/E.", "1", "k_E"),
            Output("yield_at_temperature", "F_y(T) = k_y·F_y.", "MPa", "F_y(T)"),
            Output("proportional_limit", "F_p(T) = k_p·F_y.", "MPa", "F_p(T)"),
            Output("modulus_at_temperature", "E(T) = k_E·E.", "MPa", "E(T)"),
        ),
        formulas=(
            "F_y(T) = k_y·F_y,   F_p(T) = k_p·F_y,   E(T) = k_E·E",
            "k = k_1 + (T − T_1)(k_2 − k_1)/(T_2 − T_1)   (linear between table rows)",
        ),
        assumptions=(
            "AISC: interpolation is done on the °F column of table A-4.2.1, which defines the rows; the °C column is a "
            "rounded conversion. k_y = 1 up to 750 °F (400 °C), where the table says to use ambient properties.",
            "EN: the factors are for carbon steel; k_y is the effective yield strength at 2% strain.",
        ),
        limitations=(
            "Carbon steel only: stainless steel (EN 1993-1-2 annex C), cold-formed class 4 sections (annex E), bolts "
            "and welds have their own factors.",
            "AISC appendix 4.2.4d lets member strengths ignore temperature at or below 400 °F (200 °C); the factors "
            "returned here do not apply that rule.",
            "Steel temperature is an input; heat transfer is not calculated.",
        ),
        sources=(AISC, EN),
        formula=_formula,
    )
)

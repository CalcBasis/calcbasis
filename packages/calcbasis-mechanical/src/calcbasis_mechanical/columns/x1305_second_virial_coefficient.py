"""mechanical/X-1305 — second virial coefficient."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._common import R_GAS, ZERO, positive, scope_error, temperature

CALC_ID = "mechanical/X-1305"


TSONOPOULOS = Source(
    title="An empirical correlation of second virial coefficients",
    publisher="C. Tsonopoulos, AIChE Journal 20, 263-272",
    year=1974,
    license_status="method_cited",
    url="https://doi.org/10.1002/aic.690200209",
    note=("Constants checked against the documentation and the source code of the open-source library chemicals."),
)
PITZER = Source(
    title="The volumetric and thermodynamic properties of fluids. III. Empirical equation for the second virial coefficient",
    publisher="K. S. Pitzer, R. F. Curl, Journal of the American Chemical Society 79, 2369-2370",
    year=1957,
    license_status="method_cited",
    url="https://doi.org/10.1021/ja01567a007",
    note=("Constants checked against the documentation and the source code of the open-source library chemicals."),
)
ABBOTT = Source(
    title="Introduction to Chemical Engineering Thermodynamics, 4th edition",
    publisher="J. M. Smith, H. C. Van Ness, McGraw-Hill",
    year=1987,
    license_status="method_cited",
    note=("Constants checked against the documentation and the source code of the open-source library chemicals."),
)


def _formula(v, ctx):
    t, p, w = v["temperature"] + ZERO, v["pressure"], v["acentric_factor"]
    x = t / v["critical_temperature"]
    if not 0.4 <= x <= 20.0:
        raise scope_error(
            CALC_ID,
            f"the reduced temperature is {x:.3g}; the equations hold from about 0.4 to 20.",
            "Check both temperatures.",
        )
    size = R_GAS * v["critical_temperature"] / v["critical_pressure"] * 1000.0
    common = 0.1445 - 0.33 / x - 0.1385 / x**2 - 0.0121 / x**3
    values = {
        "tsonopoulos": common - 0.000607 / x**8 + w * (0.0637 + 0.331 / x**2 - 0.423 / x**3 - 0.008 / x**8),
        "pitzer_curl": common + w * (0.073 + 0.46 / x - 0.5 / x**2 - 0.097 / x**3 - 0.0073 / x**8),
        "abbott": 0.083 - 0.422 / x**1.6 + w * (0.139 - 0.172 / x**4.2),
    }
    ideal = R_GAS * t / p * 1000.0
    part = size * values[v["model"]] / ideal
    if not -0.4 <= part <= 0.4:
        raise scope_error(
            CALC_ID,
            f"the pressure is too high for the second coefficient alone (Z would be {1.0 + part:.3g}).",
            "Take mechanical/X-1301.",
        )
    if abs(part) > 0.15:
        ctx.warn(
            "medium_pressure", "The gas departs from the ideal gas by more than 15 %: compare with mechanical/X-1301."
        )
    if x < 0.6:
        ctx.warn("low_temperature", "Below 0.6 of the critical temperature the equations differ a lot.")
    return {
        "virial_tsonopoulos": size * values["tsonopoulos"],
        "virial_pitzer": size * values["pitzer_curl"],
        "virial_abbott": size * values["abbott"],
        "compressibility": 1.0 + part,
        "molar_volume": ideal * (1.0 + part),
        "fugacity_coefficient": math.exp(part),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Second virial coefficient, compressibility and fugacity coefficient of a gas",
        version="1.0.0",
        summary=(
            "Second virial coefficient of a pure gas or vapour from its critical point and acentric factor by "
            "three equations, with compressibility factor, molar volume and fugacity coefficient at low and "
            "medium pressure."
        ),
        keywords=(
            "second virial coefficient",
            "Tsonopoulos equation",
            "Pitzer-Curl equation",
            "Abbott equation virial",
            "virial equation of state",
            "fugacity coefficient low pressure",
            "第二维里系数",
            "维里方程",
            "Tsonopoulos 方程",
            "逸度系数 低压",
            "压缩因子 维里",
        ),
        inputs=(
            temperature("temperature", "Temperature.", "t"),
            positive("pressure", "Pressure.", "kPa", "P"),
            Param(
                "critical_temperature", "Critical temperature.", unit="K", symbol="T_c", hard_min=1.0, hard_max=5000.0
            ),
            positive("critical_pressure", "Critical pressure.", "kPa", "P_c"),
            Param("acentric_factor", "Acentric factor.", symbol="ω", hard_min=-0.5, hard_max=1.5),
            Param(
                "model",
                "Equation used for the state of the gas.",
                kind="choice",
                choices=("tsonopoulos", "pitzer_curl", "abbott"),
                default="tsonopoulos",
                default_reason="best over a wide range of temperature",
            ),
        ),
        outputs=(
            Output("virial_tsonopoulos", "Second virial coefficient after Tsonopoulos.", "cm**3/mol", "B_T"),
            Output("virial_pitzer", "Second virial coefficient after Pitzer and Curl.", "cm**3/mol", "B_P"),
            Output("virial_abbott", "Second virial coefficient after Abbott.", "cm**3/mol", "B_A"),
            Output("compressibility", "Compressibility factor.", "1", "Z"),
            Output("molar_volume", "Molar volume of the gas.", "cm**3/mol", "V_m"),
            Output("fugacity_coefficient", "Fugacity coefficient.", "1", "φ"),
        ),
        formulas=(
            "T_r = T/T_c, B = R·T_c/P_c·(f_0 + ω·f_1)",
            "Tsonopoulos: f_0 = 0.1445 − 0.33/T_r − 0.1385/T_r^2 − 0.0121/T_r^3 − 0.000607/T_r^8",
            "f_1 = 0.0637 + 0.331/T_r^2 − 0.423/T_r^3 − 0.008/T_r^8",
            "Pitzer-Curl: f_0 = 0.1445 − 0.33/T_r − 0.1385/T_r^2 − 0.0121/T_r^3",
            "f_1 = 0.073 + 0.46/T_r − 0.5/T_r^2 − 0.097/T_r^3 − 0.0073/T_r^8",
            "Abbott: f_0 = 0.083 − 0.422/T_r^1.6, f_1 = 0.139 − 0.172/T_r^4.2",
            "Z = 1 + B·P/(R·T), V_m = Z·R·T/P, ln φ = B·P/(R·T)",
        ),
        assumptions=(
            "A pure gas or superheated vapour that is not polar.",
            ("The series is cut after the second coefficient, so the density stays below about half the critical one."),
        ),
        limitations=(
            (
                "For polar gases Tsonopoulos needs a further term that is left out here. Acids that pair up in the "
                "vapour need their own method."
            ),
            "At higher pressure and for mixtures take mechanical/X-1301.",
            (
                "The calculation does not check if the vapour has condensed: compare the pressure with the vapour "
                "pressure."
            ),
        ),
        sources=(
            TSONOPOULOS,
            PITZER,
            ABBOTT,
        ),
        related=(
            "mechanical/X-1007",
            "mechanical/X-1301",
            "mechanical/X-1003",
            "mechanical/X-1401",
        ),
        formula=_formula,
    )
)

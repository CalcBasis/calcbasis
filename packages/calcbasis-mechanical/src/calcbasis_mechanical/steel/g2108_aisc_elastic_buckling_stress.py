"""mechanical/G-2108 — elastic buckling stress F_e and critical stress from a slenderness or a buckling analysis, AISC 360 E3."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-2108"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC_E3 = Source(
    title="ANSI/AISC 360-22, Specification for Structural Steel Buildings, chapter E, section E3 (flexural "
    "buckling of members without slender elements)",
    publisher="AISC",
    license_status="method_cited",
    note="F_e = π²·E/(L_c/r)², or the elastic buckling stress from an elastic buckling analysis. F_y/F_e ≤ "
    "2.25: F_cr = 0.658^(F_y/F_e)·F_y; otherwise F_cr = 0.877·F_e. The user note recommends L_c/r ≤ "
    "200. Method cited; text not reproduced. The 2022 edition writes the nominal stress as F_n; F_cr is "
    "kept here. Checked against the text of ANSI/AISC 360-22 (August 1, 2022, as revised in January "
    "2025) on 2026-12-25.",
)


def _formula(v, ctx):
    fy, e = v["yield_strength"], v["elastic_modulus"]
    slenderness, load, area = v["slenderness"], v["buckling_load"], v["area"]
    if (slenderness is None) == (load is None):
        raise CalcError(
            "missing_input",
            "Give either slenderness (L_c/r) or buckling_load from an elastic buckling analysis, not both.",
            hint="With buckling_load, also give area.",
        )
    if slenderness is not None:
        fe = math.pi**2 * e / slenderness**2
        if slenderness > 200.0:
            ctx.warn(
                "slenderness_above_200",
                f"L_c/r = {slenderness:.0f} is above the 200 that AISC 360 recommends as a maximum for members "
                "designed for compression.",
            )
    else:
        if area is None:
            raise CalcError(
                "missing_input",
                "area is needed to turn buckling_load into a stress.",
                hint="Give the gross area of the member, or give slenderness instead of buckling_load.",
            )
        fe = load * 1000.0 / area
        slenderness = math.pi * math.sqrt(e / fe)
    ratio = fy / fe
    fcr = 0.658**ratio * fy if ratio <= 2.25 else 0.877 * fe
    return {
        "elastic_stress": fe,
        "critical_stress": fcr,
        "stress_ratio": ratio,
        "equivalent_slenderness": slenderness,
        "transition_slenderness": 4.71 * math.sqrt(e / fy),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Elastic buckling stress and critical stress of a column (AISC 360 E3)",
        version="1.1.0",
        summary=(
            "Elastic buckling stress F_e of a compression member from its slenderness L_c/r, or from the buckling "
            "load of an elastic buckling analysis, and the critical stress F_cr that AISC 360 section E3 derives "
            "from it. Use it when the buckling load comes from a frame or finite element analysis, or to see where "
            "a member sits between inelastic and elastic buckling."
        ),
        keywords=(
            "AISC 360",
            "E3",
            "elastic buckling stress",
            "Fe",
            "Euler stress",
            "critical stress",
            "Fcr",
            "buckling analysis",
            "KL/r",
            "美标",
            "弹性屈曲应力",
            "欧拉应力",
            "临界应力",
        ),
        inputs=(
            Param(
                "yield_strength",
                "Specified minimum yield stress. No default: it depends on the steel.",
                unit="MPa",
                symbol="F_y",
                soft_min=200.0,
                soft_max=700.0,
                range_reason="Structural steels covered by AISC 360 lie in this range.",
                **_POS,
            ),
            Param(
                "slenderness",
                "L_c/r = K·L/r for the governing axis. Give this or buckling_load.",
                symbol="L_c/r",
                required=False,
                **_POS,
            ),
            Param(
                "buckling_load",
                "Elastic buckling load of the member from an elastic buckling analysis. Give this or slenderness.",
                unit="kN",
                symbol="P_e",
                required=False,
                **_POS,
            ),
            Param(
                "area",
                "Gross area of the member. Needed with buckling_load.",
                unit="mm**2",
                symbol="A_g",
                required=False,
                **_POS,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity of steel.",
                unit="MPa",
                symbol="E",
                default=199947.96,
                default_reason="29,000 ksi, the value AISC 360 states for steel",
                **_POS,
            ),
        ),
        outputs=(
            Output("critical_stress", "Critical stress for flexural buckling.", "MPa", "F_cr"),
            Output("elastic_stress", "Elastic buckling stress.", "MPa", "F_e"),
            Output("stress_ratio", "F_y/F_e. Up to 2.25 the inelastic formula applies.", "1", intermediate=True),
            Output(
                "equivalent_slenderness",
                "L_c/r, as given or the value that corresponds to the buckling load.",
                "1",
                intermediate=True,
            ),
            Output(
                "transition_slenderness",
                "4.71·√(E/F_y), the slenderness at which F_y/F_e = 2.25.",
                "1",
                intermediate=True,
            ),
        ),
        formulas=(
            "F_e = π²·E/(L_c/r)²   or   F_e = P_e/A_g",
            "F_y/F_e ≤ 2.25: F_cr = 0.658^(F_y/F_e)·F_y",
            "F_y/F_e > 2.25: F_cr = 0.877·F_e",
        ),
        assumptions=(
            "The member has no slender elements; with slender elements the area is reduced by section E7.",
            "A buckling load from analysis is the elastic one, for the mode that governs the member.",
        ),
        limitations=(
            "Torsional and flexural-torsional buckling have their own F_e (G-2102).",
            "The available strength φ_c·F_cr·A_g is given by G-2101.",
        ),
        sources=(AISC_E3,),
        related=("mechanical/G-2101", "mechanical/G-2102"),
        formula=_formula,
    )
)

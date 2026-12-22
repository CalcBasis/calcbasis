"""mechanical/T-6104 — Housner's two-mass model of a rigid tank in an earthquake."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import GRAVITY, GRAVITY_INPUT, WATER, plan_area, positive

CALC_ID = "mechanical/T-6104"
HOUSNER = Source(
    title="Housner, G. W., Dynamic pressures on accelerated fluid containers",
    publisher="Bulletin of the Seismological Society of America, vol. 47, no. 1, pp. 15-35",
    license_status="method_cited",
    year=1957,
    section="Cylindrical container, equations 31 to 43",
    url="https://authors.library.caltech.edu/records/a7hff-9b288",
    note="Masses, heights and period. Read in the copy of the Caltech library.",
)


def _formula(v, ctx):
    r, h = v["diameter"] / 2.0, v["liquid_level"]
    ratio = h / r
    if ratio > 1.5 * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the equations hold up to a liquid height of 1.5 times the radius.",
            hint="For slender tanks use mechanical/T-6003, which has rules for them.",
        )
    mass = WATER * v["specific_gravity"] * plan_area(v["diameter"]) * h
    a = math.sqrt(3.0) / ratio
    b = math.sqrt(27.0 / 8.0) * ratio
    rigid = mass * math.tanh(a) / a
    wave = mass * 0.25 * (11.0 / 12.0) ** 2 * math.sqrt(27.0 / 8.0) / ratio * math.tanh(b)
    omega = math.sqrt(GRAVITY / r * math.sqrt(27.0 / 8.0) * math.tanh(b))
    arms = (
        0.375 * h,
        h * (1.0 - (math.cosh(b) - 1.0) / (b * math.sinh(b))),
        0.375 * h * (1.0 + 4.0 / 3.0 * (a / math.tanh(a) - 1.0)),
        h * (1.0 - (math.cosh(b) - 347.0 / 176.0) / (b * math.sinh(b))),
    )
    forces = (
        rigid * GRAVITY * v["impulsive_acceleration"] / 1000.0,
        wave * GRAVITY * v["convective_acceleration"] / 1000.0,
    )
    join = (lambda x, y: x + y) if v["combination"] == "sum" else math.hypot
    return {
        "base_shear": join(*forces),
        "wall_moment": join(forces[0] * arms[0], forces[1] * arms[1]),
        "total_moment": join(forces[0] * arms[2], forces[1] * arms[3]),
        "impulsive_mass": rigid / 1000.0,
        "convective_mass": wave / 1000.0,
        "impulsive_height": arms[0],
        "convective_height": arms[1],
        "impulsive_total_height": arms[2],
        "convective_total_height": arms[3],
        "sloshing_period": 2.0 * math.pi / omega,
        "liquid_mass": mass / 1000.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Housner model of a liquid tank in an earthquake",
        version="1.0.0",
        summary="Splits the liquid in a rigid round tank into a mass that moves with the tank and a mass that sloshes, after Housner (1957), and gives the shear and the moments on the base.",
        keywords=(
            "Housner tank model",
            "impulsive and convective mass",
            "sloshing mass spring model tank",
            "Housner two mass model",
            "rigid tank earthquake",
            "Housner 模型",
            "储液罐两质点模型",
            "脉冲质量 对流质量",
        ),
        inputs=(
            positive("diameter", "Inside diameter of the tank.", "m", "D"),
            positive("liquid_level", "Depth of the liquid.", "m", "h"),
            GRAVITY_INPUT,
            Param(
                "impulsive_acceleration",
                "Horizontal acceleration of the tank, as a share of gravity.",
                unit="1",
                symbol="a_0",
                hard_min=0.0,
                hard_max=5.0,
            ),
            Param(
                "convective_acceleration",
                "Spectral acceleration at the sloshing period, 0.5 % damping, as a share of gravity.",
                unit="1",
                symbol="a_1",
                default=0.0,
                default_reason="only the liquid that moves with the tank is counted",
                hard_min=0.0,
                hard_max=5.0,
            ),
            Param(
                "combination",
                "How the two parts are added: plain sum, or root of the sum of squares.",
                kind="choice",
                choices=("sum", "srss"),
                default="sum",
                default_reason="on the safe side",
            ),
        ),
        outputs=(
            Output("base_shear", "Horizontal force on the tank from the liquid.", "kN", "V"),
            Output("wall_moment", "Moment at the foot of the wall.", "kN*m", "M_w"),
            Output("total_moment", "Moment on the foundation, with the pressure on the bottom.", "kN*m", "M_t"),
            Output("impulsive_mass", "Liquid that moves with the tank.", "t", "M_0"),
            Output("convective_mass", "Liquid that sloshes.", "t", "M_1"),
            Output("impulsive_height", "Height of M_0 for the wall.", "m", "h_0"),
            Output("convective_height", "Height of M_1 for the wall.", "m", "h_1"),
            Output("impulsive_total_height", "Height of M_0 with the bottom pressure.", "m", "h_0,t"),
            Output("convective_total_height", "Height of M_1 with the bottom pressure.", "m", "h_1,t"),
            Output("sloshing_period", "Period of the first wave.", "s", "T_1"),
            Output("liquid_mass", "Mass of the liquid.", "t", "m"),
        ),
        formulas=(
            "a = √3·R/h, b = √(27/8)·h/R, R = D/2, m = 1000·G·π·R²·h",
            "M_0 = m·tanh(a)/a, M_1 = m·(1/4)·(11/12)²·√(27/8)·(R/h)·tanh(b)",
            "T_1 = 2·π/ω, ω² = g/R·√(27/8)·tanh(b)",
            "h_0 = 3/8·h, h_1 = h·[1 − (cosh(b) − 1)/(b·sinh(b))]",
            "h_0,t = 3/8·h·[1 + 4/3·(a/tanh(a) − 1)], h_1,t = h·[1 − (cosh(b) − 347/176)/(b·sinh(b))]",
            "V = M_0·g·a_0 + M_1·g·a_1; the moments with the heights in the same way, or as root of the sum of squares",
        ),
        assumptions=(
            "The wall is rigid and full of liquid without a lid that stops the wave. Small waves only.",
            "Housner states errors below 4 % for M_0, 6 % for h_0,t and 1 % for ω² against the exact solution.",
        ),
        limitations=(
            "The sloshing mass M_1 of the 1957 paper is about 16 % smaller than the value in API 650, Appendix E (0.23·D/H·tanh(3.67·H/D) of the liquid). Where the wave counts, compare with mechanical/T-6003.",
            "Steel tanks are flexible. Their shell can amplify the acceleration of M_0, so enter the spectral value for the period of the shell.",
            "Shell, roof and bottom have mass too. Add them for the design of the tank.",
            "For the design of oil tanks use the rules of the code, such as mechanical/T-6004 for API 650.",
            "The paper prints h_1 = h·[1 − 1/(b·tanh(b))], which is not the centre of its own pressure (equation 39). It also prints 135/88 in equation 43, where its bottom pressure (equation 42) integrates to 347/176. The values here follow from the pressures and agree with API 650, Appendix E.",
            "The example at the end of the paper prints a period of 3.9 s, but its own equation gives 5.7 s, which is used here.",
        ),
        sources=(HOUSNER,),
        related=("mechanical/T-6003", "mechanical/T-6004", "mechanical/T-6002", "mechanical/T-6009"),
        formula=_formula,
    )
)

"""mechanical/L-3001 — basic wind velocity v_b, EN 1991-1-4 clause 4.2."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .l1006_return_period_conversion import probability_factor

CALC_ID = "mechanical/L-3001"

EN_1991_1_4 = Source(
    title="EN 1991-1-4:2005, Eurocode 1: Actions on structures — Part 1-4: Wind actions",
    publisher="CEN",
    license_status="method_cited",
    section="4.2(2)P, expressions (4.1) and (4.2) with Notes 2 to 5; 4.5(1), expression (4.10)",
    note="v_b = c_dir c_season v_b,0, with recommended c_dir = c_season = 1.0; the probability factor c_prob "
    "for an annual probability of exceedance other than 0.02 with recommended K = 0.2 and n = 0.5; "
    "q_b = ½ρ v_b² with recommended ρ = 1.25 kg/m³. Read from a public copy of the 2005 edition with "
    "amendment A1:2010; the expressions are restated, not copied. The National Annex gives v_b,0 and may "
    "set the factors.",
)


def _formula(v, ctx):
    period, p = v["return_period"], v["annual_probability"]
    if period is not None and p is not None:
        raise CalcError(
            "conflicting_inputs",
            f"{CALC_ID}: give return_period or annual_probability, not both.",
            hint="annual_probability = 1/return_period.",
        )
    if period is not None:
        p = 1.0 / period
    c_prob = 1.0 if p is None else probability_factor(p, v["shape_parameter"], v["exponent"])
    vb = v["directional_factor"] * v["season_factor"] * v["fundamental_wind_velocity"] * c_prob
    if v["season_factor"] < 1.0:
        ctx.warn(
            "season_factor_below_one",
            "A season factor below 1.0 is meant for temporary structures and the execution phase "
            "(EN 1991-1-4 4.2(3)); transportable structures that can be used at any time of year take 1.0.",
        )
    return {
        "basic_wind_velocity": vb,
        "probability_factor": c_prob,
        "basic_velocity_pressure": 0.5 * v["air_density"] * vb**2,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Basic wind velocity v_b (EN 1991-1-4)",
        version="1.0.0",
        summary=(
            "Basic wind velocity of Eurocode 1, v_b = c_dir·c_season·v_b,0, from the fundamental value of "
            "the National Annex map, with the directional and season factors, and optionally the probability "
            "factor c_prob for a return period other than 50 years. Also returns the basic velocity pressure "
            "q_b = ½ρ v_b². The result feeds the mean wind and peak velocity pressure of mechanical/L-3004 "
            "and mechanical/L-3005."
        ),
        keywords=(
            "EN 1991-1-4",
            "Eurocode 1",
            "basic wind velocity",
            "fundamental basic wind velocity",
            "vb,0",
            "directional factor",
            "season factor",
            "probability factor",
            "cprob",
            "basic velocity pressure",
            "欧标风荷载",
            "基本风速",
            "方向系数",
            "季节系数",
            "概率系数",
        ),
        inputs=(
            Param(
                "fundamental_wind_velocity",
                "Fundamental value of the basic wind velocity v_b,0 from the National Annex (10-minute mean at "
                "10 m in terrain category II, annual probability of exceedance 0.02).",
                unit="m/s",
                symbol="v_b,0",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=15.0,
                soft_max=40.0,
                range_reason="fundamental basic wind velocities of the European national maps are about 20 to 36 m/s",
            ),
            Param(
                "directional_factor",
                "Directional factor c_dir for the wind direction considered.",
                symbol="c_dir",
                default=1.0,
                default_reason="recommended value of EN 1991-1-4 4.2(2)P Note 2; the National Annex may give others",
                hard_min=0.5,
                hard_max=1.2,
            ),
            Param(
                "season_factor",
                "Season factor c_season.",
                symbol="c_season",
                default=1.0,
                default_reason="recommended value of EN 1991-1-4 4.2(2)P Note 3",
                hard_min=0.5,
                hard_max=1.2,
            ),
            Param(
                "return_period",
                "Mean return period, when it is not 50 years. Optional.",
                unit="year",
                symbol="R",
                required=False,
                hard_min=1.0,
                hard_min_exclusive=True,
                soft_max=10000.0,
            ),
            Param(
                "annual_probability",
                "Annual probability of exceedance p, instead of the return period. Optional.",
                symbol="p",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.5,
            ),
            Param(
                "shape_parameter",
                "Shape parameter K of the probability factor.",
                symbol="K",
                default=0.2,
                default_reason="recommended value of EN 1991-1-4 4.2(2)P Note 5",
                hard_min=0.0,
                hard_max=0.5,
            ),
            Param(
                "exponent",
                "Exponent n of the probability factor.",
                symbol="n",
                default=0.5,
                default_reason="recommended value of EN 1991-1-4 4.2(2)P Note 5",
                hard_min=0.1,
                hard_max=1.0,
            ),
            Param(
                "air_density",
                "Air density ρ for the basic velocity pressure.",
                unit="kg/m**3",
                symbol="ρ",
                default=1.25,
                default_reason="recommended value of EN 1991-1-4 4.5(1) Note 2",
                hard_min=0.9,
                hard_max=1.5,
            ),
        ),
        outputs=(
            Output(
                "basic_wind_velocity",
                "Basic wind velocity, including c_prob when a return period is given.",
                "m/s",
                "v_b",
            ),
            Output("probability_factor", "Probability factor (1 for the 50-year value).", "1", "c_prob"),
            Output("basic_velocity_pressure", "Basic velocity pressure.", "Pa", "q_b"),
        ),
        formulas=(
            "v_b = c_dir·c_season·v_b,0·c_prob",
            "c_prob = [(1 − K·ln(−ln(1 − p)))/(1 − K·ln(−ln 0.98))]^n",
            "q_b = ρ·v_b²/2",
        ),
        assumptions=("The fundamental value already includes any altitude adjustment the National Annex asks for.",),
        limitations=(
            "The national maps of v_b,0 and the national directional and season factors are not included.",
            "The probability factor applies to the 10-minute mean velocity; the pressure scales with its square.",
        ),
        sources=(EN_1991_1_4,),
        related=("mechanical/L-1006", "mechanical/L-3004", "mechanical/L-3005"),
        formula=_formula,
    )
)

"""mechanical/N-1208 — release rate of a building material and its corrections."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import JGJ_461_EMISSION

CALC_ID = "mechanical/N-1208"


def _formula(v, ctx):
    design_t = v["design_temperature"] + 273.15
    test_t = v["test_temperature"] + 273.15
    k_t = math.exp(-v["temperature_constant"] * (1.0 / design_t - 1.0 / test_t))
    k_rh = 1.0 + v["humidity_constant"] * (v["design_humidity"] - v["test_humidity"]) * 100.0
    if k_rh <= 0.0:
        raise CalcError(
            "out_of_scope",
            "The straight line of the correction for humidity reaches zero at this humidity.",
            hint="Keep the design humidity within the 30 % to 70 % that table B.0.2 covers.",
        )
    factor = k_t * k_rh
    decay = 1.0
    if v["decay_constant"] is not None and v["age"] is not None:
        decay = math.exp(-v["decay_constant"] * v["age"])
    elif v["decay_constant"] is not None or v["age"] is not None:
        ctx.warn(
            "decay_ignored", "The decay needs both the constant and the age, so the rate is reported as it stands."
        )
    rows = v["sources"]
    load = sum(r["load"] for r in rows)
    base = sum(r["release_rate"] * r["load"] for r in rows)
    strength = base * factor * decay
    if not 0.3 <= v["design_humidity"] <= 0.7:
        ctx.warn("humidity_outside_table", "The design humidity is outside the 30 % to 70 % of table B.0.2.")
    return {
        "strength": strength,
        "uncorrected_strength": base,
        "combined_factor": factor,
        "temperature_factor": k_t,
        "humidity_factor": k_rh,
        "decay_factor": decay,
        "load": load,
        "mean_rate": strength / load,
        "largest": max(r["release_rate"] * r["load"] for r in rows) * factor * decay,
    }


register(
    Calculation(
        id=CALC_ID,
        name=(
            "Release rate of chemical pollutants from building materials, with the corrections for temperature "
            "and humidity (JGJ/T 461)"
        ),
        version="1.0.0",
        summary=(
            "Release of formaldehyde or another chemical pollutant from the materials of a room after clause "
            "3.4.2 and annex B of JGJ/T 461: the release rate of each material corrected from the test condition "
            "to the design temperature and humidity, times the area of that material, with the steady rate from a "
            "measured concentration and the first order decay of the rate over time."
        ),
        keywords=(
            "release rate of a building material",
            "emission rate correction",
            "formaldehyde release",
            "temperature and humidity correction of emission",
            "first order decay of emission",
            "建筑材料释放率",
            "污染物释放强度",
            "甲醛释放",
            "温湿度修正系数",
            "一阶衰减模型",
        ),
        inputs=(
            Param(
                "sources",
                "Materials, furniture and fittings that give the pollutant off, each with the rate it was measured at and the area of it in the room.",
                kind="table",
                min_rows=1,
                max_rows=60,
                fields=(
                    Param(
                        "release_rate",
                        "Release rate of this material at the test condition.",
                        unit="mg/(m**2*h)",
                        symbol="E_m",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "load",
                        "Area of this material in the room.",
                        unit="m**2",
                        symbol="L",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
            ),
            Param(
                "design_temperature",
                "Temperature of the room the design is made for.",
                unit="degC",
                symbol="t_r",
                hard_min=5.0,
                hard_max=45.0,
                default=26.0,
                default_reason="a room in summer",
            ),
            Param(
                "design_humidity",
                "Relative humidity of the room the design is made for. Between 0 and 1, or in percent with the unit %.",
                symbol="RH_r",
                hard_min=0.0,
                hard_max=1.0,
                default=0.6,
                default_reason="a room in summer",
            ),
            Param(
                "test_temperature",
                "Temperature the rate was measured at. The standard condition of the test is 23 °C.",
                unit="degC",
                symbol="t_m",
                hard_min=5.0,
                hard_max=45.0,
                default=23.0,
                default_reason="the standard test condition",
            ),
            Param(
                "test_humidity",
                "Relative humidity the rate was measured at. The standard condition of the test is 50 %.",
                symbol="RH_m",
                hard_min=0.0,
                hard_max=1.0,
                default=0.5,
                default_reason="the standard test condition",
            ),
            Param(
                "temperature_constant",
                "Constant of the correction for temperature. 9799 K for formaldehyde from boards.",
                unit="K",
                symbol="R",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=50000.0,
                default=9799.0,
                default_reason="formaldehyde from boards",
            ),
            Param(
                "humidity_constant",
                "Constant of the correction for humidity, per percent. 0.0175 for formaldehyde from boards.",
                unit="1",
                symbol="B",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.1,
                default=0.0175,
                default_reason="formaldehyde from boards",
            ),
            Param(
                "decay_constant",
                "Constant of the first order decay of the rate. Leave it out to report the rate as it stands.",
                unit="1/h",
                symbol="κ",
                hard_min=0.0,
                hard_max=1.0,
                required=False,
            ),
            Param(
                "age",
                "Time from the day the material came on site to the day the design is for.",
                unit="h",
                symbol="τ",
                hard_min=0.0,
                hard_max=100000.0,
                required=False,
            ),
        ),
        outputs=(
            Output("strength", "Release of the pollutant in the room in all, at the design condition.", "mg/h", "G_cp"),
            Output("uncorrected_strength", "Release at the test condition.", "mg/h", "G_m"),
            Output("combined_factor", "Factor for temperature and humidity together.", "1", "k_s"),
            Output("temperature_factor", "Factor for temperature alone.", "1", "k_t"),
            Output("humidity_factor", "Factor for humidity alone.", "1", "k_rh"),
            Output("decay_factor", "Factor of the first order decay at that age.", "1", "k_d"),
            Output("load", "Area of all the materials.", "m**2", "L_t"),
            Output("mean_rate", "Release rate per m² of material at the design condition.", "mg/(m**2*h)", "E_r"),
            Output("largest", "Release of the material that gives off the most.", "mg/h", "G_x"),
        ),
        formulas=(
            "G_cp,j = Σ E_cpi,j·L_cpi,j",
            "k_t = exp[−R·(1/T_r − 1/T_m)], with the temperatures in K",
            "k_rh = 1 + B·(RH_r − RH_m), with the humidities in percent",
            "k_s = k_t·k_rh",
            "E_τ = E_τ0·e^(−κτ)",
        ),
        assumptions=(
            (
                "The release rate of a material does not depend on what the other materials give off, so the releases "
                "add up."
            ),
            (
                "The correction for temperature and the one for humidity act on top of each other, which is how the "
                "explanation builds the factor of table B.0.2."
            ),
            "The decay is the first order model of clause B.0.1, with the same constant over the whole time.",
        ),
        limitations=(
            (
                "The two constants are the ones the explanation gives for formaldehyde from boards. Another pollutant "
                "or another material has its own, which has to be measured or taken from the literature named in the "
                "explanation."
            ),
            (
                "Table B.0.2 of the standard holds the same factor for a grid of temperatures and humidities. It is "
                "not reproduced here; the two formulas give it."
            ),
            (
                "The factor for humidity is a straight line, so it must not be carried far outside the 30 % to 70 % "
                "of the table."
            ),
            (
                "The release is the strength of the source. The concentration in the room follows from the fresh air; "
                "use mechanical/N-1204 or mechanical/N-1206 for it."
            ),
        ),
        sources=(JGJ_461_EMISSION,),
        related=(
            "mechanical/N-1207",
            "mechanical/N-1204",
            "mechanical/N-1206",
            "mechanical/N-1210",
        ),
        formula=_formula,
    )
)

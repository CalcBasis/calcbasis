"""mechanical/N-1101 — predicted mean vote and percentage dissatisfied."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import (
    COMFORT_CODE,
    ISO_7730,
    ISO_7730_NEW,
    ISO_7730_OLD,
    NPTEL_COMFORT,
    bisect,
    degrees,
    scope_error,
    share,
    vapor_pressure,
)

CALC_ID = "mechanical/N-1101"


MET = 58.15  # W/m²


def _formula(v, ctx):
    ta, tr, met = v["air_temperature"], v["radiant_temperature"], v["activity"]
    velocity = v["air_velocity"]
    if v["velocity_kind"] == "measured":
        velocity += 0.3 * max(met - 1.0, 0.0)
    m = MET * met
    heat = m - v["external_work"]
    if heat <= 0.0:
        raise scope_error(CALC_ID, "the external work takes all the heat of the body.", "Check the external work.")
    pa = 1000.0 * v["relative_humidity"] * vapor_pressure(ta)
    icl = 0.155 * v["clothing"]
    fcl = 1.0 + 1.29 * icl if icl <= 0.078 else 1.05 + 0.645 * icl

    def losses(t):
        hc = max(2.38 * abs(t - ta) ** 0.25, 12.1 * math.sqrt(velocity))
        radiation = 3.96e-8 * fcl * ((t + 273.0) ** 4 - (tr + 273.0) ** 4)
        return hc, radiation, fcl * hc * (t - ta)

    skin = 35.7 - 0.028 * heat
    tcl = bisect(lambda t: t - skin + icl * sum(losses(t)[1:]), -50.0, 150.0)
    hc, radiation, convection = losses(tcl)
    evaporation = 3.05e-3 * (5733.0 - 6.99 * heat - pa) + max(0.42 * (heat - MET), 0.0)
    breath = 1.7e-5 * m * (5867.0 - pa) + 0.0014 * m * (34.0 - ta)
    surplus = heat - evaporation - breath - radiation - convection
    pmv = (0.303 * math.exp(-0.036 * m) + 0.028) * surplus
    if abs(pmv) > 2.0:
        ctx.warn("pmv_range", "The vote is beyond ±2, where ISO 7730 does not use the index.")
    if pa > 2700.0:
        ctx.warn("vapor_pressure_range", "The vapour pressure is above 2700 Pa, the limit of ISO 7730.")
    return {
        "pmv": pmv,
        "ppd": 1.0 - 0.95 * math.exp(-0.03353 * pmv**4 - 0.2179 * pmv**2),
        "clothing_temperature": tcl,
        "convection_coefficient": hc,
        "relative_velocity": velocity,
        "heat_surplus": surplus,
        "skin_evaporation": evaporation,
        "respiration": breath,
        "radiation": radiation,
        "convection": convection,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Thermal comfort: PMV and PPD",
        version="1.0.0",
        summary=(
            "How warm or cold a large group of people feels indoors, on the scale from −3 (cold) to +3 (hot), and "
            "how many are dissatisfied: from the air and radiant temperature, air velocity, humidity, activity "
            "and clothing, after Fanger and ISO 7730."
        ),
        keywords=(
            "predicted mean vote",
            "predicted percentage dissatisfied",
            "Fanger comfort equation",
            "PMV PPD calculator",
            "ISO 7730",
            "indoor thermal comfort",
            "clothing insulation clo",
            "metabolic rate met",
            "预计平均热感觉指数",
            "不满意率",
            "热舒适计算",
            "服装热阻",
            "新陈代谢率",
        ),
        inputs=(
            degrees(
                "air_temperature",
                "Temperature of the air.",
                "t_a",
                0.0,
                50.0,
                soft_min=10.0,
                soft_max=30.0,
                range_reason="ISO 7730 covers 10 to 30 °C",
            ),
            degrees(
                "radiant_temperature",
                "Mean radiant temperature of the surroundings, see mechanical/N-1102.",
                "t_r",
                0.0,
                60.0,
                soft_min=10.0,
                soft_max=40.0,
                range_reason="ISO 7730 covers 10 to 40 °C",
            ),
            Param(
                "air_velocity",
                "Mean velocity of the air at the person.",
                unit="m/s",
                symbol="v_a",
                hard_min=0.0,
                hard_max=3.0,
                soft_max=1.0,
                range_reason="ISO 7730 covers 0 to 1 m/s",
            ),
            Param(
                "velocity_kind",
                "relative: the velocity against the moving body. measured: read in the room; 0.3 m/s per met above 1 met is added.",
                kind="choice",
                choices=("relative", "measured"),
                default="relative",
                default_reason="the standard defines the velocity so",
            ),
            share("relative_humidity", "Relative humidity of the air.", "RH"),
            Param(
                "activity",
                "Metabolic rate in met: 1.0 seated and relaxed, 1.2 office work.",
                unit="1",
                symbol="M_t",
                hard_min=0.5,
                hard_max=8.0,
                soft_min=0.8,
                soft_max=4.0,
                range_reason="ISO 7730 covers 0.8 to 4 met",
            ),
            Param(
                "clothing",
                "Insulation of the clothing in clo: 0.5 light summer clothing, 1.0 indoor winter clothing.",
                unit="1",
                symbol="I_c",
                hard_min=0.0,
                hard_max=4.0,
                soft_max=2.0,
                range_reason="ISO 7730 covers 0 to 2 clo",
            ),
            Param(
                "external_work",
                "Mechanical power given off per area of skin.",
                unit="W/m**2",
                symbol="W",
                hard_min=0.0,
                default=0.0,
                default_reason="zero for most activities",
            ),
        ),
        outputs=(
            Output(
                "pmv",
                (
                    "Predicted mean vote: −3 cold, −2 cool, −1 slightly cool, 0 neutral, +1 slightly warm, +2 warm, +3 "
                    "hot."
                ),
                "1",
                "PMV",
            ),
            Output("ppd", "Predicted percentage of dissatisfied people, as a share.", "1", "PPD"),
            Output("clothing_temperature", "Temperature of the surface of the clothing.", "degC", "t_cl"),
            Output("convection_coefficient", "Coefficient of convection at the clothing.", "W/(m**2*K)", "h_c"),
            Output("relative_velocity", "Air velocity against the body that was used.", "m/s", "v_ar"),
            Output(
                "heat_surplus", "Heat produced minus the heat a comfortable body would give off here.", "W/m**2", "S"
            ),
            Output("skin_evaporation", "Heat by diffusion of vapour through the skin and by sweat.", "W/m**2", "E_s"),
            Output("respiration", "Heat with the breath.", "W/m**2", "E_b"),
            Output("radiation", "Heat by radiation.", "W/m**2", "R_c"),
            Output("convection", "Heat by convection.", "W/m**2", "C_c"),
        ),
        formulas=(
            "M = 58.15·M_t, I_cl = 0.155·I_c, H = M − W",
            "f_cl = 1 + 1.29·I_cl (I_cl ≤ 0.078), f_cl = 1.05 + 0.645·I_cl (I_cl > 0.078)",
            "h_c = max(2.38·|t_cl − t_a|^0.25, 12.1·√v_ar)",
            "R_c = 3.96·10⁻⁸·f_cl·[(t_cl + 273)⁴ − (t_r + 273)⁴], C_c = f_cl·h_c·(t_cl − t_a)",
            "t_cl = 35.7 − 0.028·H − I_cl·(R_c + C_c)",
            "E_s = 3.05·10⁻³·(5733 − 6.99·H − p_a) + max[0.42·(H − 58.15), 0]",
            "E_b = 1.7·10⁻⁵·M·(5867 − p_a) + 0.0014·M·(34 − t_a)",
            "S = H − E_s − E_b − R_c − C_c",
            "PMV = (0.303·e^(−0.036·M) + 0.028)·S",
            "PPD = 100 − 95·exp(−0.03353·PMV⁴ − 0.2179·PMV²)",
        ),
        assumptions=(
            "Steady conditions, or their mean over the last hour.",
            (
                "The vapour pressure p_a comes from the humidity and the saturation pressure of water at the air "
                "temperature."
            ),
            "One met is 58.15 W/m² and one clo 0.155 m²·K/W.",
            "Sweat counts only when the body produces more than 58.15 W/m².",
        ),
        limitations=(
            "The vote is a mean of a large group: even at 0 five percent are dissatisfied.",
            (
                "ISO 7730 uses the index only between −2 and +2 and up to 2700 Pa of vapour pressure; a warning is "
                "given outside."
            ),
            (
                "For draughts, cold floors and warm ceilings see mechanical/N-1108 and N-1109. For buildings with "
                "open windows and no cooling see mechanical/N-1106."
            ),
            (
                "The equations are those of the edition of 2005. The list of changes in the final draft of 2025 names "
                "none in them; the edition of 2025 itself was not read."
            ),
        ),
        sources=(
            ISO_7730,
            ISO_7730_NEW,
            ISO_7730_OLD,
            COMFORT_CODE,
            NPTEL_COMFORT,
        ),
        related=(
            "mechanical/N-1102",
            "mechanical/N-1104",
            "mechanical/N-1106",
            "mechanical/N-1108",
            "mechanical/N-1109",
        ),
        formula=_formula,
    )
)

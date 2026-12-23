"""mechanical/M-4405 — probability of scuffing of a gear pair from its contact temperature."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import need, optional

CALC_ID = "mechanical/M-4405"
WINK = Source(
    title="Wink, C. H.: Predicted Scuffing Risk to Spur and Helical Gears in Commercial Vehicle Transmissions",
    publisher="Gear Technology, November/December 2012",
    license_status="cite_only",
    section="equations 1 to 4, table 1",
    url="https://www.powertransmission.com/predicted-scuffing-risk-to-spur-and-helical-gears-in-commercial-vehicle-transmissions",
    note="Blok's equation, the estimate of the tooth temperature, the normal distribution with a coefficient of variation of 0.15 and "
    "the classes of risk. Four gear sets that scuffed on the test stand all came out above 30 %.",
)
AMENDOLA = Source(
    title="Amendola, J.; Amendola III, J.; Errichello, R.: Calculated Scuffing Risk: Correlating AGMA 925-A03, AGMA 6011-J14 and "
    "Original MAAG Gear Predictions",
    publisher="Gear Technology, March/April 2020",
    license_status="cite_only",
    section="equations 3, 11 and 12, tables 3, 9 and 10",
    url="https://www.geartechnology.com/topics/164-scuffing",
    note="Nine turbo gears with tooth, flash and contact temperature and risk; the values above the smallest printed risk of 5 % "
    "were recalculated.",
)
VARIATION = 0.15
LOW = -1.2815515655446004  # 10 % point of the normal distribution


def _formula(v, ctx):
    flash = v["flash_temperature"]
    blok = ("friction_coefficient", "line_load", "half_width", "pinion_rolling_speed", "gear_rolling_speed")
    if flash is None:
        need(CALC_ID, v, "the flash temperature (or give flash_temperature)", *blok)
        first, second = math.sqrt(v["pinion_rolling_speed"]), math.sqrt(v["gear_rolling_speed"])
        flash = (
            math.sqrt(1e3)
            * 0.80
            * v["friction_coefficient"]
            * v["load_sharing"]
            * v["line_load"]
            / math.sqrt(v["half_width"])
            * abs(first**2 - second**2)
            / (v["thermal_coefficient"] * (first + second))
        )
    elif any(v[name] is not None for name in blok):
        raise CalcError(
            "conflicting_inputs",
            f"{CALC_ID}: flash_temperature is given together with the data to calculate it.",
            hint="Give flash_temperature alone, or leave it out.",
        )
    oil, limit = v["oil_temperature"], v["scuffing_temperature"]
    tooth = v["tooth_temperature"]
    share = 0.0
    if tooth is None:
        share = 0.56
        tooth = (1.2 if v["lubrication"] == "spray" else 1.0) * oil + share * flash
    contact = tooth + flash
    risk = 50.0 * math.erfc((limit - contact) / (VARIATION * limit * math.sqrt(2.0)))
    allowed = limit * (1.0 + VARIATION * LOW)
    out = {
        "scuffing_probability": risk,
        "contact_temperature": contact,
        "tooth_temperature_result": tooth,
        "flash_temperature_result": flash,
        "scuffing_ratio": contact / limit,
        "low_risk_temperature": allowed,
        "allowable_flash_temperature": max(0.0, (allowed - (tooth - share * flash)) / (1.0 + share)),
    }
    if risk > 30.0:
        ctx.warn("high_risk", "The risk of scuffing is high (above 30 %). Use an EP oil, cooler oil or smoother teeth.")
    elif risk >= 10.0:
        ctx.warn("moderate_risk", "The risk of scuffing is moderate (10 to 30 %).")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Scuffing risk of gears from the contact temperature",
        version="1.0.0",
        summary="Probability that the teeth of a gear pair scuff, from flash temperature, tooth temperature and the scuffing temperature "
        "of the oil, by the published form of the AGMA 925 method; the flash temperature is given or follows from Blok's equation.",
        keywords=(
            "scuffing risk",
            "scuffing probability",
            "AGMA 925",
            "flash temperature",
            "Blok equation",
            "contact temperature gear",
            "gear scoring",
            "hot scoring",
            "胶合概率",
            "胶合风险",
            "闪温",
            "齿轮胶合",
            "接触温度",
        ),
        inputs=(
            positive("scuffing_temperature", "Mean scuffing temperature of the oil and steel.", "degC", "θ_S"),
            Param(
                "oil_temperature",
                "Temperature of the oil in the sump or at the inlet.",
                unit="degC",
                symbol="θ_oil",
                hard_min=-40.0,
                hard_max=200.0,
            ),
            Param(
                "lubrication",
                "How the oil gets to the teeth.",
                kind="choice",
                choices=("splash", "spray"),
                default="splash",
                default_reason="gears that dip into the oil",
            ),
            Param(
                "tooth_temperature",
                "Temperature of the teeth, if measured or known. Left out, it is estimated.",
                unit="degC",
                symbol="θ_M0",
                required=False,
                hard_min=-40.0,
                hard_max=500.0,
            ),
            optional(
                "flash_temperature", "Largest rise of temperature in the contact, if known.", "delta_degC", "θ_f0"
            ),
            optional("friction_coefficient", "Mean friction coefficient of the contact.", None, "μ"),
            optional("line_load", "Normal load per length of contact.", "N/mm", "w_n"),
            optional("half_width", "Half width of the contact strip, from mechanical/M-4203.", "mm", "b_H"),
            optional("pinion_rolling_speed", "Rolling speed of the pinion flank at this point.", "m/s", "v_r1"),
            optional("gear_rolling_speed", "Rolling speed of the gear flank at this point.", "m/s", "v_r2"),
            Param(
                "load_sharing",
                "Part of the load on this pair of teeth at this point.",
                symbol="X_Γ",
                default=1.0,
                default_reason="one pair carries the whole load",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            positive(
                "thermal_coefficient",
                "Thermal contact coefficient of both steels in N/(mm·√s·K).",
                None,
                "B_M",
                required=False,
                default=13.796,
                default_reason="gear steel, table 3 of the paper of 2020",
            ),
        ),
        outputs=(
            Output("scuffing_probability", "Probability of scuffing.", "percent", "Q"),
            Output("contact_temperature", "Largest contact temperature.", "degC", "θ_B"),
            Output("tooth_temperature_result", "Temperature of the teeth.", "degC", "θ_M"),
            Output("flash_temperature_result", "Largest flash temperature.", "delta_degC", "θ_fl"),
            Output("scuffing_ratio", "Contact temperature over scuffing temperature.", "1", "R_S"),
            Output("low_risk_temperature", "Contact temperature for a risk of 10 %.", "degC", "θ_10"),
            Output("allowable_flash_temperature", "Flash temperature for a risk of 10 %.", "delta_degC", "θ_f10"),
        ),
        formulas=(
            "θ_fl = 31.62·0.8·μ·X_Γ·w_n/√b_H·|v_r1 − v_r2|/[B_M·(√v_r1 + √v_r2)]",
            "θ_M = k·θ_oil + 0.56·θ_fl, k = 1 (splash), 1.2 (spray)",
            "θ_B = θ_M + θ_fl, R_S = θ_B/θ_S",
            "Q = Φ[(θ_B − θ_S)/(0.15·θ_S)]",
            "θ_10 = θ_S·(1 − 0.15·1.2816), θ_f10 = (θ_10 − k·θ_oil)/1.56",
        ),
        assumptions=(
            "The scuffing temperature scatters like a normal distribution with a standard deviation of 15 % of its mean, in °C.",
            "Low risk below 10 %, moderate from 10 to 30 %, high above 30 %.",
            "Both gears are of steel with the same thermal contact coefficient.",
        ),
        limitations=(
            "The scuffing temperature has to come from a gear test of the oil. For a mineral oil VG 32 the paper of 2020 has 177.4 °C.",
            "Blok's equation holds for one point of the line of action. Check the tip, the root and the ends of single contact.",
            "The method was read in two papers; AGMA 925-A03 itself was not read.",
            "Wear and micropitting are other kinds of damage and are not covered.",
        ),
        sources=(WINK, AMENDOLA),
        related=("mechanical/M-4404", "mechanical/M-4203", "mechanical/M-4407", "mechanical/M-4301"),
        formula=_formula,
    )
)

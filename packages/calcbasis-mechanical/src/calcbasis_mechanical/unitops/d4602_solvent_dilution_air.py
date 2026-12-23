"""mechanical/D-4602 — air that keeps solvent vapour below the lower explosive limit."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import BALANCE, positive, share

CALC_ID = "mechanical/D-4602"

GAS_CONSTANT = 8.314463


def _formula(v, ctx):
    limit = v["explosive_limit"] * v["hot_limit_factor"]
    target = limit * v["allowed_share"]
    vapor = v["solvent_rate"] * v["peak_factor"] / v["molar_mass"]  # kmol/h
    total = vapor / target
    per_mole = GAS_CONSTANT * (v["air_temperature"] + 273.15) / v["absolute_pressure"]
    if v["allowed_share"] > 0.25:
        ctx.warn(
            "high_share",
            "More than a quarter of the explosive limit usually needs continuous monitoring. Check the rules that apply.",
        )
    out = {
        "exhaust_volume": total * per_mole,
        "standard_air": (total - vapor) * GAS_CONSTANT * 273.15 / 101.325,
        "vapor_volume": vapor * per_mole,
        "solvent_concentration": target,
        "mass_concentration": 1000.0 * target * v["molar_mass"] / per_mole,
        "limit_at_temperature": limit,
        "air_per_solvent": (total - vapor) * per_mole / (v["solvent_rate"] * v["peak_factor"]),
    }
    if v["present_exhaust"] is not None:
        out["present_share"] = vapor * per_mole / v["present_exhaust"] / limit
        if out["present_share"] >= 1.0:
            ctx.warn("explosive", "The present exhaust lets the vapour reach the explosive limit.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Dilution air for solvent vapour in a dryer",
        version="1.0.0",
        summary=(
            "Exhaust air that keeps the solvent vapour of a dryer or an oven at a chosen share of the lower "
            "explosive limit, with the concentration, and the share that an existing exhaust reaches."
        ),
        keywords=(
            "lower explosive limit",
            "solvent dryer ventilation",
            "dilution air",
            "LEL",
            "solvent exhaust",
            "solvent evaporation safety",
            "爆炸下限",
            "溶剂稀释风量",
            "烘箱排风量",
            "有机溶剂干燥",
            "可燃气体浓度",
        ),
        inputs=(
            positive("solvent_rate", "Solvent that evaporates, averaged over time.", "kg/h", "m_s"),
            positive("molar_mass", "Molar mass of the solvent.", "g/mol", "M"),
            positive(
                "explosive_limit",
                "Lower explosive limit of the vapour in air at room temperature, by volume, from the safety data sheet; 1.2 % is 0.012 or 1.2 percent.",
                "1",
                "y_L",
                hard_max=1.0,
            ),
            share(
                "allowed_share",
                "Share of the explosive limit that is allowed, from the rules that apply; many rules name a quarter.",
                "f_a",
                hard_min_exclusive=True,
            ),
            positive(
                "peak_factor",
                "Greatest evaporation over its mean. A batch dryer gives off much more at the start.",
                "1",
                "k_p",
                required=False,
                default=1.0,
                default_reason="a continuous dryer with an even load",
            ),
            positive(
                "hot_limit_factor",
                "Factor on the explosive limit for a hot dryer. The limit falls as the temperature rises: take the value from the rules that apply.",
                "1",
                "k_t",
                required=False,
                default=1.0,
                default_reason="limit at room temperature; not on the safe side for a hot dryer",
                hard_max=1.0,
            ),
            Param(
                "air_temperature",
                "Temperature of the exhaust, where its volume is measured.",
                unit="degC",
                symbol="t",
                hard_min=-50.0,
                hard_max=600.0,
            ),
            positive(
                "absolute_pressure",
                "Absolute pressure of the exhaust.",
                "kPa",
                "p",
                required=False,
                default=101.325,
                default_reason="standard atmosphere at sea level",
            ),
            positive(
                "present_exhaust", "Existing exhaust at its temperature, to check it.", "m**3/h", "Q_p", required=False
            ),
        ),
        outputs=(
            Output("exhaust_volume", "Exhaust needed, at its temperature and with the vapour.", "m**3/h", "Q"),
            Output("standard_air", "Fresh air needed, at 0 °C and 101.325 kPa.", "m**3/h", "Q_N"),
            Output("solvent_concentration", "Vapour in the exhaust, by volume.", "1", "y"),
            Output("mass_concentration", "Vapour in the exhaust, by mass.", "g/m**3", "ρ_v"),
            Output("vapor_volume", "Volume of the vapour itself.", "m**3/h", "Q_v"),
            Output("limit_at_temperature", "Explosive limit used.", "1", "y_h"),
            Output("air_per_solvent", "Air per kg of solvent, at the temperature of the exhaust.", "m**3/kg", "a_s"),
            Output("present_share", "Share of the explosive limit with the existing exhaust.", "1", "f_p"),
        ),
        formulas=(
            "y_h = k_t·y_L, y = f_a·y_h",
            "n = k_p·m_s/M, V_m = 8.314463·(t + 273.15)/p",
            "Q = n·V_m/y, Q_v = n·V_m",
            "Q_N = n·(1/y − 1)·8.314463·273.15/101.325",
            "ρ_v = 1000·y·M/V_m",
            "a_s = n·(1/y − 1)·V_m/(k_p·m_s)",
            "f_p = n·V_m/(Q_p·y_h)",
        ),
        assumptions=(("The vapour mixes evenly with all of the air. Vapour and air are ideal gases."),),
        limitations=(
            (
                "This is a balance, not a safety concept: dead zones, start-up, power failure and loss of the fan "
                "need their own measures."
            ),
            ("For several solvents take the lowest limit, or combine the limits by the rule that applies."),
            ("The limits for health at the workplace are far lower than the explosive limit."),
        ),
        sources=(BALANCE,),
        related=(
            "mechanical/D-4101",
            "mechanical/D-4301",
        ),
        formula=_formula,
    )
)

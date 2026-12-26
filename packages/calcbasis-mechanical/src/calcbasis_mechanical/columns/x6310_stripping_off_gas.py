"""mechanical/X-6310 — concentration and emission in the off-gas of a stripper."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import R_GAS, ZERO, own, positive, scope_error, temperature

CALC_ID = "mechanical/X-6310"


OFFGAS = own("Mass balance of water and air", "What the water loses is found in the off-gas.")


def _formula(v, ctx):
    stripped = v["water_flow"] * v["inlet_concentration"] * v["removal"] / 1000.0  # kg/h
    before = stripped / v["air_flow"] * 1e6
    share = before / 1e3 * R_GAS * (v["temperature"] + ZERO) / (v["molar_mass"] * v["pressure"] * 1000.0)
    if share >= 1.0:
        raise scope_error(CALC_ID, "the off-gas cannot hold that much.", "Check air flow and concentration.")
    left = 1.0 - v["treatment"]
    out = {
        "air_ratio": v["air_flow"] / v["water_flow"],
        "stripped": stripped,
        "concentration": before,
        "volume_fraction": share,
        "stack_concentration": before * left,
        "emission": stripped * left,
    }
    if v["operating_hours"] is not None:
        out["emission_per_year"] = stripped * left * v["operating_hours"] / 1000.0
    limits = [(v["concentration_limit"], before), (v["emission_limit"], stripped)]
    needed = [1.0 - limit / value for limit, value in limits if limit is not None]
    if needed:
        out["needed_treatment"] = max(0.0, *needed)
        if v["treatment"] < out["needed_treatment"] - 1e-12:
            ctx.warn("above_limit", "The off-gas is above a limit with this treatment.")
    if share > 0.002:
        ctx.warn("explosion", "More than 0.2 % by volume: compare it with the lower explosion limit.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Off-gas of an air stripper: concentration, emission and treatment",
        version="1.0.0",
        summary=(
            "What the air of a stripping tower carries away from the water: concentration in the off-gas, mass "
            "per hour and year, the rest behind a treatment, and the removal that treatment must reach to keep a "
            "limit."
        ),
        keywords=(
            "air stripper off-gas",
            "VOC emission air stripping",
            "off-gas concentration ppmv",
            "air stripper emission rate",
            "off-gas treatment removal",
            "吹脱尾气浓度",
            "吹脱塔 排放量",
            "VOC 排放",
            "尾气处理效率",
            "气水比 尾气",
        ),
        inputs=(
            positive("water_flow", "Water flow.", "m**3/h", "Q_W"),
            positive("inlet_concentration", "Concentration in the water that enters.", "mg/L", "C_1"),
            Param(
                "removal",
                "Share that is stripped from the water.",
                symbol="η",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            positive("air_flow", "Air flow at temperature and pressure of the off-gas.", "m**3/h", "Q_G"),
            positive("molar_mass", "Molar mass of the substance.", "g/mol", "M"),
            temperature("temperature", "Temperature of the off-gas.", "t"),
            positive(
                "pressure",
                "Absolute pressure of the off-gas.",
                "kPa",
                "P",
                default=101.325,
                default_reason="normal pressure",
            ),
            Param(
                "treatment",
                "Share that a treatment of the off-gas removes.",
                symbol="η_T",
                default=0.0,
                default_reason="no treatment",
                hard_min=0.0,
                hard_max=1.0,
            ),
            positive(
                "concentration_limit",
                "Highest concentration allowed at the stack, at the same conditions.",
                "mg/m**3",
                "c_G",
                required=False,
            ),
            positive("emission_limit", "Highest mass flow allowed at the stack.", "kg/h", "m_G", required=False),
            positive("operating_hours", "Operating hours per year.", "h", "τ_a", required=False),
        ),
        outputs=(
            Output("air_ratio", "Air over water.", "1", "r_V"),
            Output("stripped", "Mass stripped from the water.", "kg/h", "m_A"),
            Output("concentration", "Concentration in the off-gas.", "mg/m**3", "c_1"),
            Output("volume_fraction", "The same as volume fraction.", "1", "y_1"),
            Output("stack_concentration", "Concentration behind the treatment.", "mg/m**3", "c_2"),
            Output("emission", "Mass flow at the stack.", "kg/h", "m_2"),
            Output("emission_per_year", "Mass per year at the stack.", "t", "m_a"),
            Output("needed_treatment", "Share that the treatment must remove.", "1", "η_n"),
        ),
        formulas=(
            "m_A = Q_W·C_1·η, r_V = Q_G/Q_W",
            "c_1 = m_A/Q_G",
            "y_1 = c_1·R·T/(M·P)",
            "c_2 = c_1·(1 − η_T), m_2 = m_A·(1 − η_T), m_a = m_2·τ_a",
            "η_n = max(0, 1 − c_G/c_1, 1 − m_G/m_A)",
        ),
        assumptions=(
            "All that leaves the water is in the off-gas. The entering air is clean.",
            "Ideal gas.",
        ),
        limitations=(
            (
                "Limits for emissions differ from place to place and are inputs. Many of them are for dry gas at 0 "
                "°C: convert them first."
            ),
            "Compare the volume fraction with the lower explosion limit of the substance.",
        ),
        sources=(OFFGAS,),
        related=(
            "mechanical/X-6303",
            "mechanical/X-1501",
            "mechanical/S-4107",
        ),
        formula=_formula,
    )
)

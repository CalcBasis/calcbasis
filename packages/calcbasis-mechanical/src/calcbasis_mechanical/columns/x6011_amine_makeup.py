"""mechanical/X-6011 — amine losses and heat-stable salts."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import fraction, inner_fraction, own, positive, value_error

CALC_ID = "mechanical/X-6011"


BALANCE = own(
    "Yearly balance of the amine", "Single losses added up; the salts leave with the purge as fast as they form."
)


def _formula(v, ctx):
    strength, hours = v["amine_concentration"], v["operating_hours"]
    if strength >= v["density"]:
        raise value_error(CALC_ID, "the solution cannot hold more amine than its density.", "Check both values.")
    gas = v["gas_flow"] * hours * (v["vapor_content"] + v["droplet_content"] * strength / v["density"]) / 1e6
    days = hours / 24.0
    purge = v["salt_formation"] / (v["salt_limit"] * strength)
    kept = v["recovery"] * v["salt_limit"] + (1.0 - v["salt_limit"]) if v["recovery"] > 0.0 else 0.0
    lost = purge * strength * (1.0 - kept) * days
    total = gas + v["leakage"] * strength + v["breakdown"] * days + lost
    stock = v["inventory"] * strength
    out = {
        "makeup": total,
        "gas_loss": gas,
        "purge_flow": purge,
        "purge_loss": lost,
        "turnover": 100.0 * total / stock,
    }
    if v["salt_formation"] > 0.0:
        out["salt_time"] = v["salt_limit"] * stock / v["salt_formation"]
    if v["amine_price"] is not None:
        out["yearly_cost"] = total * v["amine_price"]
    if out["turnover"] > 100.0:
        ctx.warn("high_loss", "The unit loses more than its whole inventory in a year: look for the largest loss.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Amine make-up: losses by evaporation, droplets, breakdown and heat-stable salts",
        version="1.0.0",
        summary=(
            "Fresh amine that a gas treating unit needs in a year from its single losses, and the purge or "
            "cleaning flow that holds the heat-stable salts at a limit."
        ),
        keywords=(
            "amine makeup",
            "amine losses",
            "heat stable salts",
            "amine degradation",
            "amine reclaiming",
            "胺液损耗",
            "胺液 补充量",
            "热稳定盐",
            "胺液 降解",
            "胺液 净化",
        ),
        inputs=(
            positive("inventory", "Solution in the whole unit.", "m**3", "V"),
            positive(
                "amine_concentration", "Mass of amine for each volume of solution.", "kg/m**3", "c_A", hard_max=1200.0
            ),
            positive("gas_flow", "Treated gas at 0 °C and 101.325 kPa.", "m**3/h", "Q_g"),
            Param(
                "vapor_content",
                "Amine vapour in the treated gas.",
                unit="mg/m**3",
                symbol="c_V",
                hard_min=0.0,
                default=0.0,
                default_reason="left out",
            ),
            Param(
                "droplet_content",
                "Solution carried along as droplets in the treated gas.",
                unit="mg/m**3",
                symbol="c_D",
                hard_min=0.0,
                default=0.0,
                default_reason="left out",
            ),
            positive(
                "density",
                "Density of the solution.",
                "kg/m**3",
                "ρ_l",
                default=1020.0,
                default_reason="usual for amine solutions",
            ),
            Param(
                "leakage",
                "Solution lost at seals, filters and drains.",
                unit="m**3/year",
                symbol="V_L",
                hard_min=0.0,
                default=0.0,
                default_reason="left out",
            ),
            Param(
                "breakdown",
                "Amine broken down by heat and carbon dioxide.",
                unit="kg/day",
                symbol="m_B",
                hard_min=0.0,
                default=0.0,
                default_reason="left out",
            ),
            Param(
                "salt_formation",
                "Amine bound as heat-stable salts.",
                unit="kg/day",
                symbol="m_S",
                hard_min=0.0,
                default=0.0,
                default_reason="left out",
            ),
            inner_fraction(
                "salt_limit",
                "Share of the amine that may be bound in salts.",
                "x_S",
                default=0.1,
                default_reason="usual upper limit for bound amine",
            ),
            fraction(
                "recovery",
                "Share of the bound amine that the cleaning gives back; 0 for a plain purge.",
                "η_S",
                default=0.0,
                default_reason="plain purge",
            ),
            positive(
                "operating_hours",
                "Operating hours in a year.",
                "h",
                "t_a",
                default=8000.0,
                default_reason="continuous plant",
                hard_max=8784.0,
            ),
            Param(
                "amine_price",
                "Price of the amine for each kilogram, in any currency.",
                unit="1/kg",
                symbol="c_e",
                hard_min=0.0,
                required=False,
            ),
        ),
        outputs=(
            Output("makeup", "Fresh amine in a year.", "kg/year", "m_A"),
            Output("gas_loss", "Amine lost with the gas in a year.", "kg/year", "m_G"),
            Output("purge_flow", "Solution to purge or clean in a day to hold the limit.", "m**3/day", "Q_P"),
            Output("purge_loss", "Amine lost in a year with this purge, salts included.", "kg/year", "m_P"),
            Output(
                "salt_time",
                "Time in which the salts reach the limit from a clean solution without purge.",
                "day",
                "t_S",
            ),
            Output("turnover", "Share of the inventory replaced in a year.", "%", "r_A"),
            Output("yearly_cost", "Cost of the fresh amine in a year.", "1", "C_a"),
        ),
        formulas=(
            "m_G = Q_g·t_a·(c_V + c_D·c_A/ρ_l)/10⁶",
            "Q_P = m_S/(x_S·c_A)",
            "m_P = Q_P·c_A·(1 − η_S·x_S − η_F·(1 − x_S))·t_a/24, η_F = 1 with cleaning, 0 with a plain purge",
            "m_A = m_G + V_L·c_A + m_B·t_a/24 + m_P",
            "t_S = x_S·c_A·V/m_S",
            "r_A = 100·m_A/(V·c_A), C_a = m_A·c_e",
        ),
        assumptions=(
            "The solution is well mixed, so the purge carries salts at the limit.",
            (
                "A cleaning by ion exchange or electrodialysis gives the free amine back and the share η_S of the "
                "bound amine. A plain purge loses both."
            ),
        ),
        limitations=(
            "The rates of breakdown and of salts come from analyses of the solution in the plant.",
            "Salts of strong acids also raise the corrosion. The limit depends on the amine and the steel.",
        ),
        sources=(BALANCE,),
        related=(
            "mechanical/X-6001",
            "mechanical/X-6002",
            "mechanical/X-5010",
        ),
        formula=_formula,
    )
)

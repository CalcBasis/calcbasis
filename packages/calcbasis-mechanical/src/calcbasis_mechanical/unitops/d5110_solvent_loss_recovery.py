"""mechanical/D-5110 — solvent lost with the raffinate and heat to recover solvent."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import BALANCE, positive

CALC_ID = "mechanical/D-5110"


def _formula(v, ctx):
    raffinate = v["raffinate_flow"]
    dissolved = raffinate * v["solvent_solubility"]
    drops = raffinate * v["entrainment"]
    lost = dissolved * (1.0 - v["stripped_share"]) + drops * (1.0 - v["separated_share"])
    out = {
        "solvent_loss": lost,
        "dissolved_loss": dissolved * (1.0 - v["stripped_share"]),
        "entrained_loss": drops * (1.0 - v["separated_share"]),
        "loss_without_recovery": dissolved + drops,
        "yearly_loss": lost * v["hours_per_year"] / 1000.0,
        "loss_per_raffinate": lost / raffinate * 1000.0,
    }
    if v["solvent_price"] is not None:
        out["yearly_cost"] = lost * v["hours_per_year"] * v["solvent_price"]
    if v["extract_solvent_flow"] is not None:
        flow = v["extract_solvent_flow"]
        out["loss_share"] = lost / flow
        if v["solvent_latent_heat"] is not None:
            boil = flow * (1.0 + v["reflux_ratio"]) * v["solvent_latent_heat"]
            warm = flow * v["solvent_specific_heat"] / 1000.0 * v["temperature_rise"]
            out["recovery_duty"] = (boil + warm) / 3600.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Solvent loss and heat for solvent recovery",
        version="1.0.0",
        summary=(
            "Solvent that leaves an extraction plant with the raffinate, dissolved and as drops, after stripping "
            "and coalescing, per year and in money, with the heat to distil the solvent from the extract."
        ),
        keywords=(
            "solvent loss",
            "solvent recovery",
            "raffinate stripping",
            "entrained solvent",
            "extraction operating cost",
            "溶剂损失",
            "溶剂回收",
            "萃余液汽提",
            "溶剂夹带",
            "萃取运行费用",
        ),
        inputs=(
            positive("raffinate_flow", "Raffinate.", "m**3/h", "Q_R"),
            Param(
                "solvent_solubility", "Solvent dissolved in the raffinate.", unit="kg/m**3", symbol="c_s", hard_min=0.0
            ),
            Param(
                "entrainment",
                "Solvent carried along as drops.",
                unit="kg/m**3",
                symbol="c_e",
                required=False,
                default=0.0,
                default_reason="clear raffinate",
                hard_min=0.0,
            ),
            Param(
                "stripped_share",
                "Share of the dissolved solvent recovered, for example by stripping. Between 0 and 1, or in percent with the unit %.",
                unit="1",
                symbol="η_s",
                required=False,
                default=0.0,
                default_reason="raffinate is not stripped",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "separated_share",
                "Share of the drops recovered, for example in a coalescer. Between 0 and 1, or in percent with the unit %.",
                unit="1",
                symbol="η_e",
                required=False,
                default=0.0,
                default_reason="no coalescer",
                hard_min=0.0,
                hard_max=1.0,
            ),
            positive(
                "hours_per_year",
                "Operating hours per year.",
                "hour",
                "H_y",
                required=False,
                default=8000.0,
                default_reason="a plant that runs all year",
            ),
            Param(
                "solvent_price",
                "Price of the solvent, in any currency.",
                unit="1/kg",
                symbol="k_s",
                required=False,
                hard_min=0.0,
            ),
            positive(
                "extract_solvent_flow", "Solvent in the extract, which is distilled off.", "kg/h", "S", required=False
            ),
            positive("solvent_latent_heat", "Heat of evaporation of the solvent.", "kJ/kg", "r_s", required=False),
            positive(
                "solvent_specific_heat",
                "Specific heat of the solvent.",
                "J/(kg*K)",
                "c_p",
                required=False,
                default=2000.0,
                default_reason="typical organic liquid",
            ),
            Param(
                "temperature_rise",
                "Temperature rise of the solvent from the extract to its boiling point, after heat recovery.",
                unit="delta_degC",
                symbol="Δt",
                required=False,
                default=0.0,
                default_reason="extract enters boiling",
                hard_min=0.0,
            ),
            Param(
                "reflux_ratio",
                "Reflux ratio of the distillation.",
                unit="1",
                symbol="R_f",
                required=False,
                default=0.0,
                default_reason="simple evaporation",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("solvent_loss", "Solvent lost.", "kg/h", "m_l"),
            Output("dissolved_loss", "Part of it that is dissolved.", "kg/h", "m_d"),
            Output("entrained_loss", "Part of it that is carried as drops.", "kg/h", "m_e"),
            Output("loss_without_recovery", "Loss without stripping and coalescing.", "kg/h", "m_u"),
            Output("yearly_loss", "Loss per year.", "tonne", "M_y"),
            Output("loss_per_raffinate", "Solvent left in the raffinate.", "g/m**3", "c_l"),
            Output("yearly_cost", "Cost of the lost solvent per year, in the currency of the price.", "1", "K_y"),
            Output("loss_share", "Loss over the solvent that circulates.", "1", "y_l"),
            Output("recovery_duty", "Heat to distil the solvent.", "kW", "q_r"),
        ),
        formulas=(
            "m_d = Q_R·c_s·(1 − η_s), m_e = Q_R·c_e·(1 − η_e)",
            "m_l = m_d + m_e, m_u = Q_R·(c_s + c_e)",
            "M_y = m_l·H_y/1000, K_y = m_l·H_y·k_s",
            "c_l = 1000·m_l/Q_R, y_l = m_l/S",
            "q_r = S·[(1 + R_f)·r_s + c_p·Δt/1000]/3600",
        ),
        assumptions=(
            ("The raffinate is saturated with solvent at its temperature."),
            ("No heat is lost to the surroundings."),
        ),
        limitations=(
            ("Losses by evaporation, leaks and decomposition come on top."),
            ("The limits for solvent in waste water are often much lower than the solubility."),
        ),
        sources=(BALANCE,),
        related=(
            "mechanical/D-5103",
            "mechanical/D-5310",
            "mechanical/D-5102",
        ),
        formula=_formula,
    )
)

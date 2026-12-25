"""mechanical/H-6010 — yearly heat loss of a heating network."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import own, positive, scope_error, temperature

CALC_ID = "mechanical/H-6010"


WATER_HEAT = 4190.0
NETWORK = own(
    "Balance of heat of a pipe network over a year",
    "Derived from the balance of heat; the coefficients of loss are inputs. Only the specific heat of hot water is set.",
)


def _formula(v, ctx):
    supply, back, ground = (v[f"{n}_temperature"] for n in ("supply", "return", "ground"))
    if not ground < supply or not back < supply:
        raise scope_error(CALC_ID, "the supply has to be warmer than return and ground.", "Check the temperatures.")
    rows, more = v["sections"], 1.0 + v["fittings_share"]
    going = more * (supply - ground) * sum(r["supply_loss"] * r["length"] for r in rows)
    coming = more * (back - ground) * sum(r["return_loss"] * r["length"] for r in rows)
    power, hours = going + coming, v["operating_time"]
    loss = power * hours / 1e6
    fed = v["delivered_heat"] + loss
    if fed <= 0.0:
        raise scope_error(CALC_ID, "the return takes up more heat than is delivered.", "Check the temperatures.")
    flow = (v["delivered_heat"] * 1e6 / hours + going) / (WATER_HEAT * (supply - back))
    if loss / fed > 0.3:
        ctx.warn("large_loss", "Over 30 % of the heat is lost: check insulation, temperatures and the heat density.")
    return {
        "yearly_loss": loss,
        "loss_share": loss / fed,
        "efficiency": v["delivered_heat"] / fed,
        "loss_power": power / 1000.0,
        "fed_heat": fed,
        "heat_density": v["delivered_heat"] / sum(r["length"] for r in rows),
        "mean_flow": flow,
        "supply_drop": going / (flow * WATER_HEAT),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Heating network: yearly heat loss, efficiency and temperature drop",
        version="1.0.0",
        summary=(
            "Heat that the supply and return pipes of a district heating or hot water network lose over a year, "
            "its share of the heat fed in, the heat density, and the mean temperature drop of the supply."
        ),
        keywords=(
            "district heating network loss",
            "annual heat loss of pipes",
            "network efficiency",
            "linear heat density",
            "distribution losses hot water",
            "heat network efficiency",
            "热网年散热损失",
            "管网输送效率",
            "供热管网热损失",
            "集中供热管网效率",
            "线热密度",
            "热水循环管损失",
        ),
        inputs=(
            Param(
                "sections",
                "Pipe sections with their coefficients of loss, from mechanical/P-812 or the maker.",
                kind="table",
                fields=(
                    positive("length", "Length of the route.", "m", "L_i"),
                    Param(
                        "supply_loss",
                        "Loss of the supply pipe per length and degree.",
                        unit="W/(m*K)",
                        symbol="U_s,i",
                        hard_min=0.0,
                    ),
                    Param(
                        "return_loss",
                        "Loss of the return pipe per length and degree.",
                        unit="W/(m*K)",
                        symbol="U_r,i",
                        hard_min=0.0,
                        default=0.0,
                        default_reason="no return pipe",
                    ),
                ),
                min_rows=1,
                max_rows=40,
            ),
            temperature("supply_temperature", "Mean temperature of the supply over the operating time.", "t_s"),
            temperature("return_temperature", "Mean temperature of the return over the operating time.", "t_r"),
            temperature("ground_temperature", "Mean temperature of the ground or air around the pipes.", "t_g"),
            Param(
                "operating_time",
                "Time per year that the network is warm.",
                unit="h",
                symbol="τ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=8784.0,
            ),
            positive("delivered_heat", "Heat that the customers take per year.", "MWh", "Q_d"),
            Param(
                "fittings_share",
                "Addition for valves, supports and compensators, as a share of the pipe loss.",
                unit="1",
                symbol="f",
                hard_min=0.0,
                hard_max=1.0,
                default=0.0,
                default_reason="contained in the coefficients",
            ),
        ),
        outputs=(
            Output("yearly_loss", "Heat lost per year.", "MWh", "Q_l"),
            Output("loss_share", "Loss over the heat fed in.", "1", "φ"),
            Output("efficiency", "Heat delivered over the heat fed in.", "1", "η"),
            Output("loss_power", "Mean power of the loss.", "kW", "P_l"),
            Output("fed_heat", "Heat fed in per year.", "MWh", "Q_f"),
            Output("heat_density", "Heat delivered per length of route and year.", "MWh/m", "q_d"),
            Output("mean_flow", "Mean flow of water.", "kg/s", "m_w"),
            Output("supply_drop", "Mean drop of the supply temperature by the loss.", "K", "Δt_s"),
        ),
        formulas=(
            "P_s = (1 + f)·(t_s − t_g)·Σ U_s,i·L_i, P_r = (1 + f)·(t_r − t_g)·Σ U_r,i·L_i",
            "P_l = P_s + P_r, Q_l = P_l·τ",
            "Q_f = Q_d + Q_l, φ = Q_l/Q_f, η = Q_d/Q_f",
            "q_d = Q_d/Σ L_i",
            "m_w = [Q_d + P_s·τ]/[c·(t_s − t_r)·τ], c = 4190 J/(kg·K)",
            "Δt_s = P_s/(m_w·c)",
        ),
        assumptions=(
            "Supply and return exchange no heat with each other, or their coefficients contain it.",
            (
                "The temperatures are means over the operating time; heat that is stored in ground and pipes evens "
                "out over the year."
            ),
            "Heat of the pumps is left out.",
        ),
        limitations=(
            (
                "If the temperature of the supply follows the weather, use the mean weighted by time, not that of the "
                "design day."
            ),
            (
                "The mean flow is worked out from the heat; at low load the ends of the network cool down much more "
                "than the mean drop."
            ),
        ),
        sources=(NETWORK,),
        related=(
            "mechanical/P-812",
            "mechanical/P-808",
            "mechanical/H-2104",
            "mechanical/H-5105",
        ),
        formula=_formula,
    )
)

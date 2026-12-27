"""mechanical/N-8206 — seasonal coefficient of performance by the bin method."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import own, scope_error

CALC_ID = "mechanical/N-8206"


def _formula(v, ctx):
    rows = sorted(v["bins"], key=lambda r: r["temperature"])
    heating = v["mode"] == "heating"
    season = covered = auxiliary = electric = 0.0
    biggest = 0.0
    for row in rows:
        hours, load, capacity = row["hours"], row["load"], row["capacity"]
        season += load * hours
        biggest = max(biggest, capacity)
        part = min(load, capacity)
        covered += part * hours
        if capacity > 0.0 and part > 0.0:
            share = min(1.0, load / capacity)
            factor = 1.0 - v["degradation_coefficient"] * (1.0 - share)
            electric += part * hours / (row["cop"] * factor)
        if heating:
            auxiliary += max(0.0, load - capacity) * hours
    if season <= 0.0:
        raise scope_error(CALC_ID, "the season has no load.", "Give the load and the hours of the bins.")
    if electric <= 0.0:
        raise scope_error(CALC_ID, "the heat pump covers nothing.", "Check the capacities of the bins.")
    aux_energy = auxiliary / v["auxiliary_efficiency"]
    total = electric + aux_energy
    out = {
        "seasonal_cop": (covered + auxiliary) / total,
        "heat_pump_cop": covered / electric,
        "season_load": season,
        "heat_pump_heat": covered,
        "auxiliary_heat": auxiliary,
        "auxiliary_share": auxiliary / season,
        "electricity": electric,
        "auxiliary_energy": aux_energy,
        "total_energy": total,
        "full_load_hours": season / biggest,
    }
    for a, b in zip(rows, rows[1:], strict=False):
        ga, gb = a["load"] - a["capacity"], b["load"] - b["capacity"]
        if ga > 0.0 >= gb:
            out["balance_point"] = a["temperature"] + (b["temperature"] - a["temperature"]) * ga / (ga - gb)
            break
    if v["energy_price"] is not None:
        out["cost"] = total * v["energy_price"]
    if not heating and covered < season * (1.0 - 1e-9):
        ctx.warn("not_covered", "In some bins the machine cannot cover the load. The room gets warm there.")
    if heating and out["auxiliary_share"] > 0.2:
        ctx.warn("much_auxiliary", "The auxiliary heat covers more than a fifth of the season.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Heat pump over a season: coefficient of performance by the bin method",
        version="1.0.1",
        summary=(
            "Energy of a heat pump over a heating or cooling season by the bin method: for every bin of outdoor "
            "temperature the load, the capacity and the coefficient of performance, with the auxiliary heat where "
            "the capacity is short, and the seasonal coefficient of performance that comes out."
        ),
        keywords=(
            "bin method",
            "seasonal COP",
            "SCOP",
            "temperature bins",
            "balance point heat pump",
            "auxiliary heat share",
            "degradation coefficient",
            "温频法",
            "季节性能系数",
            "平衡点",
            "辅助加热",
            "全年能耗",
            "分温段计算",
        ),
        inputs=(
            Param(
                "mode",
                "heating: the heat pump heats and auxiliary heat helps where it is short. cooling: it cools and the shortfall is not covered.",
                kind="choice",
                choices=("heating", "cooling"),
                default="heating",
                default_reason="a heat pump in winter",
            ),
            Param(
                "bins",
                "Bins of outdoor temperature over the season.",
                kind="table",
                min_rows=1,
                max_rows=80,
                fields=(
                    Param(
                        "temperature",
                        "Mean outdoor temperature of the bin.",
                        unit="degC",
                        symbol="t_j",
                        hard_min=-45.0,
                        hard_max=50.0,
                    ),
                    Param("hours", "Hours in the bin.", unit="h", symbol="τ_j", hard_min=0.0),
                    Param(
                        "load",
                        "Load of the building at this temperature.",
                        unit="kW",
                        symbol="Q_j",
                        hard_min=0.0,
                        default=0.0,
                        default_reason="no load in this bin",
                    ),
                    Param(
                        "capacity",
                        "Capacity of the heat pump at this temperature.",
                        unit="kW",
                        symbol="C_j",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "cop",
                        "Coefficient of performance of the heat pump at this temperature.",
                        symbol="COP_j",
                        hard_min=0.1,
                        hard_max=30.0,
                    ),
                ),
            ),
            Param(
                "auxiliary_efficiency",
                "Efficiency of the auxiliary heat, as useful heat over the energy it uses.",
                symbol="η_b",
                hard_min=0.2,
                hard_max=5.0,
                default=1.0,
                default_reason="electric resistance heating",
            ),
            Param(
                "degradation_coefficient",
                "Coefficient of degradation for cycling: the part load factor is 1 − C_d·(1 − X).",
                symbol="C_d",
                hard_min=0.0,
                hard_max=0.5,
                default=0.0,
                default_reason="no loss from cycling",
            ),
            Param(
                "energy_price",
                "Price of the energy, for the cost of the season.",
                unit="1/(kW*h)",
                symbol="c_e",
                hard_min=0.0,
                required=False,
            ),
        ),
        outputs=(
            Output(
                "seasonal_cop",
                "Seasonal coefficient of performance, useful heat over all the energy used.",
                "1",
                "SCOP",
            ),
            Output("heat_pump_cop", "Coefficient of performance of the heat pump alone over the season.", "1", "COP_s"),
            Output("season_load", "Useful heat or cold over the season.", "kW*h", "Q_t"),
            Output("heat_pump_heat", "Part that the heat pump covers.", "kW*h", "Q_hp"),
            Output("auxiliary_heat", "Part that the auxiliary heat covers.", "kW*h", "Q_aux"),
            Output("auxiliary_share", "Share of the auxiliary heat.", "1", "s_aux"),
            Output("electricity", "Energy that the heat pump uses.", "kW*h", "E_hp"),
            Output("auxiliary_energy", "Energy that the auxiliary heat uses.", "kW*h", "E_aux"),
            Output("total_energy", "Energy of both together.", "kW*h", "E_t"),
            Output(
                "balance_point",
                "Outdoor temperature at which the capacity meets the load, going up from the cold bins; for heating.",
                "degC",
                "t_bal",
            ),
            Output("full_load_hours", "Hours at full capacity that the season comes to.", "h", "h_f"),
            Output("cost", "Cost of the season.", "1", "C_s"),
        ),
        formulas=(
            "Per bin: Q_j·τ_j is the heat, the heat pump covers min(Q_j, C_j)·τ_j",
            "X_j = min(1, Q_j/C_j), PLF_j = 1 − C_d·(1 − X_j)",
            "E_hp,j = min(Q_j, C_j)·τ_j/(COP_j·PLF_j)",
            "Q_aux,j = max(0, Q_j − C_j)·τ_j, E_aux,j = Q_aux,j/η_b",
            "SCOP = Σ Q_j·τ_j/(Σ E_hp,j + Σ E_aux,j)",
            "COP_s = Σ min(Q_j, C_j)·τ_j/Σ E_hp,j",
            "t_bal is found between the bins in which Q_j − C_j changes sign",
            "h_f = Q_t/max(C_j)",
        ),
        assumptions=(
            "The bins are independent: what happens in one does not carry over to the next.",
            "Load, capacity and coefficient of performance are the mean values of the bin.",
            (
                "In the cooling mode what the machine cannot cover is lost, so the room gets warm; the heat is not "
                "counted as covered."
            ),
        ),
        limitations=(
            (
                "The bin method knows nothing of the time of day, of the sun or of the wind at the moment. For a "
                "building with much storage it smooths what really happens."
            ),
            (
                "Defrosting has to be in the capacity and in the coefficient of performance of the cold bins, or the "
                "result is too good."
            ),
            (
                "The degradation for cycling is the simple form of the standards with one coefficient. Inverter "
                "machines gain at part load instead of losing; give their own coefficient of performance per bin and "
                "leave C_d at 0."
            ),
            ("Pumps and fans of the system count only if they are in the coefficients of performance that are given."),
            "The price gives a cost in the same money as the price; the calculation holds no currency.",
        ),
        sources=(
            own(
                "Bin method: the season is split into bins of outdoor temperature and each bin is added up",
                "SCOP is the useful heat of all bins over the energy that heat pump and auxiliary heat use in them.",
            ),
        ),
        related=(
            "mechanical/N-8205",
            "mechanical/N-8211",
            "mechanical/N-2206",
        ),
        formula=_formula,
    )
)

"""mechanical/Q-8204 — energy of several air compressors in sequence."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import LOAD_SHARING, scope_error

CALC_ID = "mechanical/Q-8204"


def _formula(v, ctx):
    machines = [(m["capacity"], m["full_power"], m["idle_power"]) for m in v["machines"]]
    if any(idle > full for _, full, idle in machines):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: a machine takes more power idle than loaded.",
            hint="Check the order of the columns.",
        )
    if sum(r["hours"] for r in v["demand"]) > 8784.0:
        raise CalcError("invalid_value", f"{CALC_ID}: the demand covers more than a year.", hint="Check the hours.")
    station = sum(m[0] for m in machines)
    top = max(r["flow"] for r in v["demand"])
    if top > station * (1.0 + 1e-12):
        raise scope_error(CALC_ID, "the machines together cannot meet the largest demand.", "Add a machine.")

    def run(demand):
        power = ideal = load = 0.0
        count, left = 0, demand
        for capacity, full, idle in machines:
            if left <= 1e-12 * station:
                break
            load = min(1.0, left / capacity)
            power += idle + (full - idle) * load
            ideal += full * load
            left -= load * capacity
            count += 1
        return power, ideal, count, load

    energy = best = volume = 0.0
    for row in v["demand"]:
        power, ideal, _, _ = run(row["flow"])
        energy += power * row["hours"]
        best += ideal * row["hours"]
        volume += 60.0 * row["flow"] * row["hours"]
    if volume <= 0.0:
        raise scope_error(CALC_ID, "no air is used.", "Give a demand above zero.")
    power, _, count, load = run(top)
    if energy > 1.15 * best:
        ctx.warn("part_load", "Part load costs more than 15 %: put a smaller or a variable speed machine last.")
    out = {
        "energy": energy / 1000.0,
        "air_volume": volume / 1000.0,
        "specific_energy": energy / volume,
        "best_specific_energy": best / volume,
        "part_load_waste": (energy - best) / 1000.0,
        "largest_power": power,
        "machines_at_largest_demand": float(count),
        "trim_load_at_largest_demand": load,
    }
    if v["price"] is not None:
        out["cost"] = v["price"] * energy
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Energy of several air compressors in sequence",
        version="1.0.0",
        summary="Power and yearly energy of several air compressors that start in a fixed order to follow a demand, with the part load of the last machine, the mean specific energy and what the part load wastes.",
        keywords=(
            "compressor sequencing",
            "multiple air compressors",
            "part load compressor energy",
            "base load trim compressor",
            "空压机台数控制",
            "空压机群控",
            "部分负荷能耗",
            "空压站能耗",
        ),
        inputs=(
            Param(
                "machines",
                "Machines in the order in which they start.",
                kind="table",
                fields=(
                    Param("capacity", "Air flow at full load.", unit="m**3/min", hard_min=0.0, hard_min_exclusive=True),
                    Param(
                        "full_power", "Electric power at full load.", unit="kW", hard_min=0.0, hard_min_exclusive=True
                    ),
                    Param(
                        "idle_power",
                        "Electric power at the start of the power line, unloaded.",
                        unit="kW",
                        hard_min=0.0,
                    ),
                ),
                min_rows=1,
                max_rows=20,
            ),
            Param(
                "demand",
                "Demand over the year, one row for each level.",
                kind="table",
                fields=(
                    Param("flow", "Air demand.", unit="m**3/min", hard_min=0.0),
                    Param("hours", "Hours per year at this demand.", unit="hour", hard_min=0.0),
                ),
                min_rows=1,
                max_rows=50,
            ),
            Param(
                "price",
                "Price of electricity per kWh, in any currency.",
                symbol="c_e",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("energy", "Energy per year.", "MW*hour", "E"),
            Output("air_volume", "Air delivered per year, in thousands of cubic metres.", "1", "V"),
            Output("specific_energy", "Energy per cubic metre of air.", "kW*hour/m**3", "e"),
            Output("best_specific_energy", "The same with every running machine at full load.", "kW*hour/m**3", "e_0"),
            Output("part_load_waste", "Energy that the part load costs.", "MW*hour", "ΔE"),
            Output("largest_power", "Power at the largest demand.", "kW", "P_max"),
            Output("machines_at_largest_demand", "Machines that run at the largest demand.", "1", "z"),
            Output("trim_load_at_largest_demand", "Load of the last machine at the largest demand.", "1", "x"),
            Output("cost", "Cost of the energy per year.", "1", "K"),
        ),
        formulas=(
            "Q_i = min(Q_N,i, Q − Σ_{j<i} Q_j)",
            "P_i = P_0,i + (P_N,i − P_0,i)·Q_i/Q_N,i for Q_i > 0, else 0",
            "E = Σ_k t_k·Σ_i P_i, V = Σ_k t_k·Q_k, e = E/V",
            "ΔE = E − Σ_k t_k·Σ_i P_N,i·Q_i/Q_N,i",
        ),
        assumptions=(
            "Each machine is full before the next one starts; machines that are not needed are switched off.",
            "The power of a machine lies on a straight line between idle and full load.",
            "Flow and power are at the same line pressure and the flow at the same reference state.",
        ),
        limitations=(
            "Load and unload control with a small receiver takes more than the straight line.",
            "Starts, blowdown and the higher pressure of a cascade are not covered.",
        ),
        sources=(LOAD_SHARING,),
        related=(
            "mechanical/Q-1101",
            "mechanical/F-9302",
            "mechanical/F-9307",
        ),
        formula=_formula,
    )
)

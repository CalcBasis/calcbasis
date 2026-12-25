"""mechanical/Q-1104 — yearly energy and cost of a pump over its load profile."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import LOAD_PROFILE, G

CALC_ID = "mechanical/Q-1104"


def _formula(v, ctx):
    rows = v["states"]
    hours = sum(r["hours"] for r in rows)
    if hours > 8784.0 * (1.0 + 1e-12):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the hours add up to {hours:.6g}, more than a year has.",
            hint="Give the hours per year of each state.",
        )
    if hours <= 0.0:
        raise CalcError("invalid_value", f"{CALC_ID}: no state has any hours.", hint="Give the hours per year.")
    chain = v["motor_efficiency"] * v["drive_efficiency"]
    useful = [v["density"] * G * r["flow"] * r["head"] / 3.6e6 for r in rows]  # kW
    shaft = [u / r["efficiency"] for u, r in zip(useful, rows, strict=True)]
    parts = [p * r["hours"] / chain for p, r in zip(shaft, rows, strict=True)]
    energy = sum(parts)
    volume = sum(r["flow"] * r["hours"] for r in rows)
    out = {
        "energy": energy,
        "volume": volume,
        "specific_energy": energy / volume,
        "running_hours": hours,
        "mean_power": energy / hours,
        "largest_power": max(p for p, r in zip(shaft, rows, strict=True) if r["hours"] > 0.0) / chain,
        "mean_pump_efficiency": sum(u * r["hours"] for u, r in zip(useful, rows, strict=True)) / (energy * chain),
        "largest_share": max(parts) / energy,
    }
    if v["energy_price"] is not None:
        out["cost"] = v["energy_price"] * energy
    if v["emission_factor"] is not None:
        out["emissions"] = v["emission_factor"] * energy
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Yearly energy and cost of a pump over its load profile",
        version="1.0.0",
        summary="Electric energy, cost and emissions of a pump in a year from a table of operating states with flow, head, efficiency and hours, with the energy per volume and the state that uses most.",
        keywords=(
            "load profile",
            "load duration curve",
            "annual pump energy",
            "energy per cubic metre",
            "负荷时间分布",
            "年耗电量",
            "年电费",
            "单位水量电耗",
        ),
        inputs=(
            Param(
                "states",
                "Operating states of the year.",
                kind="table",
                fields=(
                    Param("flow", "Flow.", unit="m**3/h", hard_min=0.0, hard_min_exclusive=True),
                    Param("head", "Head.", unit="m", hard_min=0.0, hard_min_exclusive=True),
                    Param(
                        "efficiency", "Efficiency at this flow.", hard_min=0.0, hard_min_exclusive=True, hard_max=1.0
                    ),
                    Param("hours", "Hours per year.", unit="hour", hard_min=0.0),
                ),
                min_rows=1,
                max_rows=40,
            ),
            Param(
                "density", "Density of the liquid.", unit="kg/m**3", symbol="ρ", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "motor_efficiency",
                "Efficiency of the motor, taken as constant.",
                symbol="η_m",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "drive_efficiency",
                "Efficiency of converter and transmission.",
                symbol="η_d",
                required=False,
                default=1.0,
                default_reason="motor on the mains, direct coupling",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "energy_price",
                "Price of the energy, in any currency per kWh.",
                unit="1/(kW*hour)",
                symbol="c",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "emission_factor",
                "Emissions per energy.",
                unit="kg/(kW*hour)",
                symbol="e",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("energy", "Electric energy per year.", "kW*hour", "E"),
            Output("cost", "Cost per year, in the currency of the price.", "1", "C"),
            Output("emissions", "Emissions per year.", "kg", "m_e"),
            Output("volume", "Liquid pumped per year.", "m**3", "V"),
            Output("specific_energy", "Electric energy per volume.", "kW*hour/m**3", "e_V"),
            Output("running_hours", "Hours with flow per year.", "hour", "t"),
            Output("mean_power", "Mean electric power while running.", "kW", "P_m"),
            Output("largest_power", "Largest electric power of the states.", "kW", "P_max"),
            Output("mean_pump_efficiency", "Useful work over shaft work in the year.", "1", "η_y"),
            Output("largest_share", "Share of the energy that the hungriest state uses.", "1", "s_max"),
        ),
        formulas=(
            "P_i = ρ·g·Q_i·H_i/(η_i·η_m·η_d)",
            "E = Σ P_i·t_i, C = c·E, m_e = e·E",
            "e_V = E/Σ(Q_i·t_i)",
        ),
        assumptions=(
            "Each state lasts long enough for its steady values to hold.",
            "Motor and drive keep their efficiency over all states.",
        ),
        limitations=(
            "Below about half load the efficiency of motor and converter falls; give each such state its own calculation.",
            "Standby use of controls and heaters is not counted.",
        ),
        sources=(LOAD_PROFILE,),
        related=(
            "mechanical/Q-1101",
            "mechanical/Q-1105",
            "mechanical/Q-1107",
            "mechanical/F-9307",
        ),
        formula=_formula,
    )
)

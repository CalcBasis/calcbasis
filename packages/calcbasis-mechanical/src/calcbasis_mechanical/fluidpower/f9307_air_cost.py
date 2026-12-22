"""mechanical/F-9307 — yearly energy cost of a compressor."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._oil import positive

CALC_ID = "mechanical/F-9307"

DOE_COST = Source(
    title="Determine the cost of compressed air for your plant (Compressed Air Tip Sheet 1)",
    publisher="U.S. Department of Energy, Industrial Technologies Program",
    license_status="public_domain",
    url="https://www.energy.gov/sites/prod/files/2014/05/f16/compressed_air1.pdf",
    note="Read for the cost formula and the worked example of a 215 bhp compressor with 6800 hours a year.",
)


def _formula(v, ctx):
    states = v["load_states"]
    total = sum(s["time_share"] for s in states)
    if total > 1.0 + 1e-6:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the time shares add up to {total:.4g}, more than 1.",
            hint="Give each load state its share of the operating hours.",
        )
    if total <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: all time shares are 0, so the compressor never runs. No result is returned.",
            hint="Give at least one load state a share above 0.",
        )
    if total < 1.0 - 1e-6:
        ctx.warn("time_not_full", f"The time shares add up to {total:.4g}; for the rest the compressor counts as off.")
    electric = [v["full_load_power"] * s["power_share"] * s["time_share"] / s["motor_efficiency"] for s in states]
    energy = sum(electric) * v["hours_per_year"]
    out = {"annual_energy": energy, "mean_power": sum(electric)}
    idle = sum(e for e, s in zip(electric, states, strict=True) if s["power_share"] < 0.5)
    out["low_load_share"] = idle / sum(electric)
    if v["energy_price"] is not None:
        out["annual_cost"] = energy * v["energy_price"]
        out["low_load_cost"] = idle * v["hours_per_year"] * v["energy_price"]
    if v["mean_air_flow"] is not None:
        out["specific_energy"] = energy / (v["mean_air_flow"] * 60.0 * v["hours_per_year"])
        if v["energy_price"] is not None:
            out["cost_per_thousand"] = 1000.0 * out["specific_energy"] * v["energy_price"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cost of compressed air: yearly energy of a compressor",
        version="1.0.0",
        summary=(
            "Yearly electric energy and cost of an air compressor from its shaft power and the time it spends at full "
            "load, part load and unloaded, and the cost of 1000 m³ of air."
        ),
        keywords=(
            "cost of compressed air",
            "compressor energy cost",
            "annual energy",
            "load unload",
            "unloaded running",
            "electricity cost",
            "cost per 1000 m3",
            "压缩空气成本",
            "空压机用电",
            "年耗电量",
            "空载能耗",
            "加载卸载",
            "用气成本",
        ),
        inputs=(
            positive(
                "full_load_power",
                "Shaft power of the compressor at full load, with fans and pumps; often above the nameplate power.",
                "kW",
                "P_v",
            ),
            positive("hours_per_year", "Hours in a year the compressor is switched on.", "h", "t"),
            Param(
                "load_states",
                "How the compressor runs, one row for each load.",
                kind="table",
                fields=(
                    Param(
                        "time_share",
                        "Share of the hours, 0 to 1.",
                        symbol="x_i",
                        hard_min=0.0,
                        hard_max=1.0,
                    ),
                    Param(
                        "power_share",
                        "Shaft power over the full-load power: 1 at full load, about 0.25 unloaded.",
                        symbol="y_i",
                        hard_min=0.0,
                        hard_max=1.2,
                    ),
                    Param(
                        "motor_efficiency",
                        "Efficiency of the motor at this load.",
                        symbol="η_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                        hard_max=1.0,
                    ),
                ),
                min_rows=1,
                max_rows=10,
            ),
            positive(
                "energy_price",
                "Price of a kilowatt-hour, in any currency, as a plain number.",
                "1",
                "k",
                required=False,
            ),
            positive(
                "mean_air_flow",
                "Mean free air delivered over the hours, for the cost per volume.",
                "m**3/min",
                "Q_m",
                required=False,
            ),
        ),
        outputs=(
            Output("annual_energy", "Electric energy in a year.", "kWh", "E"),
            Output("annual_cost", "Cost in a year, in the currency of the price.", "1", "C_a"),
            Output("low_load_share", "Share of the energy used at less than half of the power.", "1", "x_u"),
            Output("low_load_cost", "Cost of that share.", "1", "C_u"),
            Output("specific_energy", "Electric energy for 1 m³ of free air.", "kWh/m**3", "e"),
            Output("cost_per_thousand", "Cost of 1000 m³ of free air.", "1", "C_V"),
            Output("mean_power", "Mean electric power over the hours.", "kW", "P_m", intermediate=True),
        ),
        formulas=(
            "P_m = Σ(P_v·y_i·x_i/η_i)",
            "E = P_m·t",
            "C_a = k·E",
            "x_u = share of P_m with y_i < 0.5, C_u = x_u·C_a",
            "e = E/(Q_m·t), C_V = 1000·e·k",
        ),
        assumptions=("The load states repeat in the same way through the year.",),
        limitations=(
            "Purchase, maintenance, water and dryers are not included.",
            "Tariffs with a demand charge need the peak power as well.",
        ),
        sources=(DOE_COST,),
        related=("mechanical/F-9304", "mechanical/F-9204", "mechanical/F-9302", "mechanical/F-9308"),
        formula=_formula,
    )
)

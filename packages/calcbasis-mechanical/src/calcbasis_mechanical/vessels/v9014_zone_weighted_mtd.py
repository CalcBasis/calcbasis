"""mechanical/V-9014 — weighted temperature difference and area of an exchanger calculated in zones."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .v9002_lmtd import log_mean

CALC_ID = "mechanical/V-9014"

ZONES = Source(
    title="Zone-by-zone calculation of condensers and vaporisers with desuperheating or subcooling: weighted "
    "temperature difference (Kern, D. Q., Process Heat Transfer, McGraw-Hill, 1950, chapter 12)",
    license_status="method_cited",
    note="Where the heat release curve has a kink (desuperheating, condensing, subcooling), one log mean "
    "temperature difference over the terminal temperatures is wrong. The duty is split at the kinks; each "
    "zone i has its own counterflow log mean difference ΔT_i and coefficient U_i, and the surface is "
    "A = Σ Q_i/(U_i·ΔT_i). The weighted difference Q/Σ(Q_i/ΔT_i) is the single value that gives the same "
    "surface with a common coefficient. This follows from adding the zone surfaces and is restated from "
    "memory of Kern's presentation; the book was not read.",
)


def _temperature(name: str, text: str) -> Param:
    return Param(name, text, unit="degC", hard_min=-273.15, hard_max=2000.0)


def _formula(v, ctx):
    total = sum_q_dt = area = 0.0
    smallest = None
    lines = []
    for i, row in enumerate(v["zones"], start=1):
        dt1 = row["hot_inlet_temperature"] - row["cold_outlet_temperature"]
        dt2 = row["hot_outlet_temperature"] - row["cold_inlet_temperature"]
        if dt1 <= 0.0 or dt2 <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID} does not apply to these inputs: zone {i} has terminal temperature differences of "
                f"{dt1:.4g} K and {dt2:.4g} K; the hot stream must be warmer than the cold stream at both "
                "ends of every zone. No result is returned.",
                hint="Each row is one zone in counterflow: hot inlet against cold outlet, hot outlet against "
                "cold inlet. Find the cold temperature at each zone boundary from the heat balance.",
            )
        if row["hot_inlet_temperature"] < row["hot_outlet_temperature"]:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: in zone {i} the hot stream leaves warmer than it enters.",
                hint="hot_inlet_temperature is the hot stream where it enters the zone.",
            )
        if row["cold_outlet_temperature"] < row["cold_inlet_temperature"]:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: in zone {i} the cold stream leaves colder than it enters.",
                hint="cold_inlet_temperature is the cold stream where it enters the zone.",
            )
        dt = log_mean(dt1, dt2)
        duty = row["duty"] * 1e3
        zone_area = duty / (row["overall_coefficient"] * dt)
        total += duty
        sum_q_dt += duty / dt
        area += zone_area
        smallest = dt if smallest is None else min(smallest, dt)
        lines.append(f"zone {i}: ΔT = {dt:.4g} K, A = {zone_area:.4g} m²")
    weighted = total / sum_q_dt
    if len(lines) > 1:
        shares = "; ".join(lines)
        ctx.warn("zone_values", f"Log mean difference and surface of each zone: {shares}.")
    return {
        "weighted_temperature_difference": weighted,
        "total_area": area,
        "total_duty": total / 1e3,
        "mean_overall_coefficient": total / (area * weighted),
        "smallest_zone_difference": smallest,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Weighted temperature difference and surface of an exchanger calculated in zones",
        version="1.0.0",
        summary=(
            "For a condenser, vaporiser or other exchanger whose heat release curve has kinks: the counterflow "
            "log mean difference and surface of each zone (desuperheating, condensing, subcooling), the total "
            "surface, the duty-weighted temperature difference and the mean overall coefficient."
        ),
        keywords=(
            "weighted temperature difference",
            "weighted MTD",
            "zone analysis",
            "desuperheating condensing subcooling",
            "condenser zones",
            "heat release curve",
            "加权平均温差",
            "分区计算",
            "分段计算",
            "过热冷凝过冷",
            "冷凝器分区",
        ),
        inputs=(
            Param(
                "zones",
                "Zones of the exchanger, each with its duty, the four temperatures at its ends and its overall "
                "coefficient.",
                kind="table",
                fields=(
                    Param("duty", "Heat transferred in the zone.", unit="kW", hard_min=0.0, hard_min_exclusive=True),
                    _temperature("hot_inlet_temperature", "Hot stream entering the zone."),
                    _temperature("hot_outlet_temperature", "Hot stream leaving the zone."),
                    _temperature("cold_inlet_temperature", "Cold stream entering the zone."),
                    _temperature("cold_outlet_temperature", "Cold stream leaving the zone."),
                    Param(
                        "overall_coefficient",
                        "Overall heat transfer coefficient of the zone.",
                        unit="W/(m**2*K)",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
                min_rows=1,
                max_rows=12,
            ),
        ),
        outputs=(
            Output(
                "weighted_temperature_difference",
                "Duty-weighted mean temperature difference of all zones.",
                "K",
                "ΔT_w",
            ),
            Output("total_area", "Sum of the zone surfaces.", "m**2", "A"),
            Output("total_duty", "Sum of the zone duties.", "kW", "Q"),
            Output(
                "mean_overall_coefficient",
                "Coefficient that gives the total surface with the weighted difference.",
                "W/(m**2*K)",
                "U_m",
            ),
            Output("smallest_zone_difference", "Smallest log mean difference of any zone.", "K", "ΔT_min"),
        ),
        formulas=(
            "ΔT_i = (ΔT_1 − ΔT_2)/ln(ΔT_1/ΔT_2) for each zone, counterflow",
            "A = Σ Q_i/(U_i·ΔT_i)",
            "ΔT_w = Q/Σ(Q_i/ΔT_i), Q = Σ Q_i",
            "U_m = Q/(A·ΔT_w)",
        ),
        assumptions=(
            "Each zone is in counterflow with constant heat capacity rates (or an isothermal stream) and a "
            "constant coefficient; the zones lie in series along the exchanger.",
            "The cold temperature at each zone boundary comes from the heat balance and is an input.",
        ),
        limitations=(
            "In a multipass shell the zones are not in true counterflow; a correction factor per zone "
            "(mechanical/V-9003) is not applied here.",
            "Whether the zones really separate (for example a flooded subcooling zone) depends on the "
            "construction; a wet-wall desuperheating zone transfers heat at the condensing coefficient.",
        ),
        sources=(ZONES,),
        related=("mechanical/V-9002", "mechanical/V-9003", "mechanical/V-9008", "mechanical/V-9301"),
        formula=_formula,
    )
)

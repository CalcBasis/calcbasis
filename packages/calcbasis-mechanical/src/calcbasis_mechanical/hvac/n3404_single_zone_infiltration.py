"""mechanical/N-3404 — infiltration of one zone from wind, stack and fans."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import NIST_CONTAM

CALC_ID = "mechanical/N-3404"


def _formula(v, ctx):
    rows = v["openings"]
    pressure = v["pressure"] * 1000.0
    inside = pressure / (287.055 * (v["indoor_temperature"] + 273.15))
    outside = pressure / (287.055 * (v["outdoor_temperature"] + 273.15))
    dynamic = 0.5 * outside * v["wind_speed"] ** 2
    buoyancy = 9.80665 * (inside - outside)
    wind = [dynamic * row["pressure_coefficient"] for row in rows]
    supply, exhaust = v["supply"] / 3600.0 * outside, v["exhaust"] / 3600.0 * inside

    def coefficient(row, drop_in):
        density = outside if drop_in else inside
        return (
            row["leakage_area"]
            / 1e4
            * v["discharge"]
            * math.sqrt(2.0 * density)
            * v["reference_pressure"] ** (0.5 - row["exponent"])
        )

    def residual(zone):
        total = supply - exhaust
        for index, row in enumerate(rows):
            drop = wind[index] - zone + buoyancy * row["height"]
            total += coefficient(row, drop > 0.0) * math.copysign(abs(drop) ** row["exponent"], drop)
        return total

    low, high = -1.0, 1.0
    while residual(low) < 0.0 and low > -1e6:
        low *= 4.0
    while residual(high) > 0.0 and high < 1e6:
        high *= 4.0
    if residual(low) < 0.0 or residual(high) > 0.0:
        raise CalcError(
            "out_of_scope",
            "mechanical/N-3404: no pressure balances the zone. Check the fans and the openings.",
            hint="A zone with fans but no openings cannot balance.",
        )
    for _ in range(200):
        middle = 0.5 * (low + high)
        if residual(middle) > 0.0:
            low = middle
        else:
            high = middle
    zone = 0.5 * (low + high)
    inflow = outflow = 0.0
    largest = 0.0
    count = 0
    for index, row in enumerate(rows):
        drop = wind[index] - zone + buoyancy * row["height"]
        flow = coefficient(row, drop > 0.0) * math.copysign(abs(drop) ** row["exponent"], drop)
        if flow > 0.0:
            inflow += flow
            count += 1
            largest = max(largest, flow / outside * 3600.0)
        else:
            outflow -= flow
    if count == 0:
        ctx.warn("all_out", "Every opening lets air out. The fans blow more in than the openings can take.")
    out = {
        "zone_pressure": zone,
        "infiltration": inflow / outside * 3600.0,
        "exfiltration": outflow / inside * 3600.0,
        "largest_inflow": largest,
        "stack_pressure": buoyancy * max(row["height"] for row in rows),
        "dynamic_pressure": dynamic,
        "inflow_openings": float(count),
    }
    if abs(buoyancy) > 1e-9:
        out["neutral_height"] = zone / buoyancy
    if v["volume"] is not None:
        out["air_changes"] = out["infiltration"] / v["volume"]
        out["total_air_changes"] = (out["infiltration"] + v["supply"]) / v["volume"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Infiltration of a single zone: wind, stack and fans solved together",
        version="1.0.0",
        summary=(
            "Pressure of a zone that balances the air through its openings under wind and temperature with the "
            "fans that run, and the infiltration, the exfiltration and the air changes that follow, with the "
            "power law of each opening written from its leakage area."
        ),
        keywords=(
            "single zone airflow network",
            "infiltration and exfiltration",
            "zone pressure balance",
            "power law opening",
            "neutral pressure level",
            "wind and stack together",
            "单区渗透",
            "风压热压联合",
            "零压面",
            "幂函数漏风",
            "室内压力平衡",
        ),
        inputs=(
            Param(
                "openings",
                "Openings of the envelope: cracks, vents and gaps, each at its height on its wall.",
                kind="table",
                min_rows=1,
                max_rows=40,
                fields=(
                    Param(
                        "leakage_area",
                        "Effective leakage area of the opening at the reference pressure.",
                        unit="cm**2",
                        symbol="ELA",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "exponent",
                        "Flow exponent of the opening. 0.5 for a plain orifice, about 0.65 for cracks.",
                        symbol="n",
                        hard_min=0.5,
                        hard_max=1.0,
                        default=0.65,
                        default_reason="a crack",
                    ),
                    Param(
                        "height",
                        "Height of the opening over the lowest point of the zone.",
                        unit="m",
                        symbol="z",
                        hard_min=0.0,
                        hard_max=200.0,
                    ),
                    Param(
                        "pressure_coefficient",
                        "Wind pressure coefficient of the wall the opening sits in: about +0.6 on the windward side, −0.3 on the leeward side and on the sides, −0.5 on a flat roof. Zero for an opening the wind does not reach.",
                        symbol="C_p",
                        hard_min=-2.0,
                        hard_max=1.0,
                        default=0.0,
                        default_reason="no wind on this opening",
                    ),
                ),
            ),
            Param(
                "indoor_temperature",
                "Temperature in the zone.",
                unit="degC",
                symbol="t_i",
                hard_min=-30.0,
                hard_max=60.0,
                default=20.0,
                default_reason="a heated room",
            ),
            Param(
                "outdoor_temperature", "Temperature outdoors.", unit="degC", symbol="t_o", hard_min=-60.0, hard_max=60.0
            ),
            Param(
                "wind_speed",
                "Wind speed at the height of the building.",
                unit="m/s",
                symbol="V_H",
                hard_min=0.0,
                hard_max=40.0,
                default=0.0,
                default_reason="still air",
            ),
            Param(
                "supply",
                "Air that fans blow into the zone.",
                unit="m**3/h",
                symbol="L_s",
                hard_min=0.0,
                default=0.0,
                default_reason="no supply fan",
            ),
            Param(
                "exhaust",
                "Air that fans draw out of the zone.",
                unit="m**3/h",
                symbol="L_e",
                hard_min=0.0,
                default=0.0,
                default_reason="no exhaust fan",
            ),
            Param(
                "reference_pressure",
                "Pressure difference the leakage area is referred to.",
                unit="Pa",
                symbol="ΔP_r",
                hard_min=1.0,
                hard_max=100.0,
                default=4.0,
                default_reason="the usual reference of 4 Pa",
            ),
            Param(
                "discharge",
                "Discharge coefficient that goes with the reference pressure: 1.0 with 4 Pa, 0.6 with 10 Pa.",
                symbol="C_d",
                hard_min=0.3,
                hard_max=1.0,
                default=1.0,
                default_reason="the pair 1.0 and 4 Pa",
            ),
            Param(
                "pressure",
                "Barometric pressure at the site, for the densities of the air.",
                unit="kPa",
                symbol="p_b",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=120.0,
                default=101.325,
                default_reason="sea level",
            ),
            Param(
                "volume",
                "Volume of air in the zone, for the air changes.",
                unit="m**3",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output(
                "zone_pressure",
                "Pressure in the zone at the lowest point, against outdoors at that height.",
                "Pa",
                "P_i",
            ),
            Output("infiltration", "Air that comes in through the openings, as a volume outdoors.", "m**3/h", "L_in"),
            Output(
                "exfiltration", "Air that goes out through the openings, as a volume in the zone.", "m**3/h", "L_out"
            ),
            Output("air_changes", "Air changes by what comes in through the openings.", "1/h", "N"),
            Output("total_air_changes", "Air changes by the openings and the supply fans together.", "1/h", "N_t"),
            Output(
                "neutral_height",
                (
                    "Height where the openings with no wind on them change direction. Below zero or above the top opening "
                    "means that every opening goes the same way."
                ),
                "m",
                "z_n",
            ),
            Output("largest_inflow", "Largest flow into the zone through one opening.", "m**3/h", "L_1"),
            Output("stack_pressure", "Pressure the stack makes over the height of the highest opening.", "Pa", "ΔP_s"),
            Output("dynamic_pressure", "Dynamic pressure of the wind.", "Pa", "p_d"),
            Output("inflow_openings", "Number of openings that let air in.", "1", "n_in"),
        ),
        formulas=(
            "ΔP_j = ½·ρ_o·V_H²·C_p,j − P_i + g·z_j·(ρ_i − ρ_o)",
            "C_b,j = ELA_j·C_d·√(2·ρ)·ΔP_r^(0.5 − n_j)",
            "F_j = C_b,j·sign(ΔP_j)·|ΔP_j|^n_j",
            "Σ F_j + ρ_o·L_s − ρ_i·L_e = 0 solved for P_i",
            "z_n = P_i/[g·(ρ_i − ρ_o)]",
        ),
        assumptions=(
            (
                "The zone is one well mixed volume at one temperature, and the air outdoors is at one temperature as "
                "well."
            ),
            "The density of the air that goes through an opening is the density where it comes from.",
            (
                "The wind pressure is taken at one speed for the whole envelope; only the coefficient changes from "
                "wall to wall."
            ),
            "The flow of the fans is set, and it does not change with the pressure of the zone.",
        ),
        limitations=(
            (
                "One zone only. Where rooms are linked by doors or a shaft, the flows between them have to be solved "
                "together, which this calculation does not do."
            ),
            "A large opening such as an open door can carry air both ways at once. Use mechanical/N-3405 for it.",
            (
                "The wind pressure coefficients are inputs. They depend on the shape of the building and on the "
                "buildings around it, and they are the largest uncertainty of the result."
            ),
            (
                "The balance is solved for the pressure at the lowest point; raising every height by the same amount "
                "changes that pressure but not the flows."
            ),
        ),
        sources=(NIST_CONTAM,),
        related=(
            "mechanical/N-3402",
            "mechanical/N-3403",
            "mechanical/N-3405",
            "mechanical/N-3408",
            "mechanical/N-3001",
        ),
        formula=_formula,
    )
)

"""mechanical/N-5101 — chilled water cooling coil, dry or wet."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import (
    ALTITUDE,
    PNL_COIL,
    PRESSURE,
    PSYCHROLIB,
    air_inputs,
    air_pressure,
    bisect,
    enthalpy,
    humidity_from,
    own,
    relative_humidity,
    saturated_enthalpy,
    saturated_humidity,
    saturation_from_enthalpy,
    scope_error,
)

CALC_ID = "mechanical/N-5101"


def _counterflow(units: float, ratio: float) -> float:
    if abs(1.0 - ratio) < 1e-9:
        return units / (1.0 + units)
    if ratio > 1.0:  # the other stream is the smaller one
        return _counterflow(units * ratio, 1.0 / ratio) / ratio
    drop = math.exp(-min(units * (1.0 - ratio), 700.0))
    return (1.0 - drop) / (1.0 - ratio * drop)


def _formula(v, ctx):
    pressure = air_pressure(CALC_ID, v, ctx)
    t1, w1 = humidity_from(CALC_ID, v, "inlet_", pressure)
    cold, flow = v["water_inlet"], v["air_flow"]
    if cold >= t1:
        raise scope_error(CALC_ID, "the water is not colder than the air.", "Use mechanical/N-5102 for heating.")
    stream, outer, inner = v["water_flow"] * v["water_heat"], v["air_conductance"], v["water_conductance"]
    cp, h1 = 1.006 + 1.86 * w1, enthalpy(t1, w1)
    air = flow * cp
    dry_share = _counterflow(1.0 / (1.0 / outer + 1.0 / inner) / air, air / stream)
    dry = dry_share * air * (t1 - cold)
    floor = saturated_enthalpy(cold, pressure)
    wet, wet_share = 0.0, 0.0
    if h1 > floor and saturated_humidity(cold, pressure) < w1:

        def rate(warm: float) -> tuple[float, float]:
            slope = (saturated_enthalpy(warm, pressure) - floor) / (warm - cold)
            units = 1.0 / (cp / outer + slope / inner) / flow
            part = _counterflow(units, flow * slope / stream)
            return part * flow * (h1 - floor), part

        warm = bisect(
            lambda t: t - cold - rate(t)[0] / stream, cold + 1e-6, saturation_from_enthalpy(h1, pressure) + 1e-3
        )
        wet, wet_share = rate(warm)
    total = max(dry, wet)
    is_wet = wet > dry
    if is_wet:
        units = outer / air
        surface = saturation_from_enthalpy(h1 - total / flow / -math.expm1(-units), pressure)
        t2 = surface + (t1 - surface) * math.exp(-min(units, 700.0))
        w2 = min((h1 - total / flow - 1.006 * t2) / (2501.0 + 1.86 * t2), w1)
        t2 = (h1 - total / flow - 2501.0 * w2) / (1.006 + 1.86 * w2)
    else:
        t2, w2 = t1 - total / air, w1
        ctx.warn("dry_coil", "The coil stays dry: no water condenses.")
    sensible = min(air * (t1 - t2), total)
    out = {
        "total_load": total,
        "sensible_load": sensible,
        "latent_load": total - sensible,
        "sensible_factor": sensible / total,
        "outlet_temperature": t2,
        "outlet_humidity": w2,
        "outlet_relative_humidity": relative_humidity(t2, w2, pressure),
        "water_outlet": cold + total / stream,
        "condensate": 3600.0 * flow * (w1 - w2),
        "effectiveness": wet_share if is_wet else dry_share,
    }
    if sensible > 0.0:
        out["moisture_factor"] = total / sensible
    if v["wanted_load"] is not None:
        out["utilization"] = v["wanted_load"] / total
        if out["utilization"] > 1.0 + 1e-9:
            ctx.warn("coil_too_small", "The coil gives less than the wanted load.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Chilled water cooling coil: total and sensible capacity, dry or wet",
        version="1.0.0",
        summary=(
            "Capacity of a chilled water coil from its thermal conductances on the air and on the water side: "
            "total, sensible and latent heat, the air and the water behind it and the condensate, with the "
            "enthalpy method for a wet surface."
        ),
        keywords=(
            "wet coil",
            "cooling coil capacity",
            "chilled water coil rating",
            "dehumidifying coil",
            "sensible heat ratio of a coil",
            "enthalpy effectiveness",
            "表冷器",
            "湿工况",
            "析湿系数",
            "表冷器选型",
            "冷却盘管冷量",
            "显热比",
        ),
        inputs=(
            *air_inputs("inlet_", "air before the coil", "_1"),
            Param(
                "air_flow",
                "Mass flow of the air (dry air).",
                unit="kg/s",
                symbol="m_a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "water_inlet",
                "Temperature of the water at the inlet.",
                unit="degC",
                symbol="t_w1",
                hard_min=-10.0,
                hard_max=40.0,
            ),
            Param(
                "water_flow",
                "Mass flow of the water.",
                unit="kg/s",
                symbol="m_w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "air_conductance",
                "Conductance of the air side for sensible heat: coefficient times fin efficiency times surface.",
                unit="kW/K",
                symbol="U_a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "water_conductance",
                "Conductance of the water side with tube wall and fouling.",
                unit="kW/K",
                symbol="U_w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "water_heat",
                "Specific heat of the water or brine.",
                unit="kJ/(kg*K)",
                symbol="c_w",
                hard_min=2.0,
                hard_max=5.0,
                default=4.187,
                default_reason="water",
            ),
            Param(
                "wanted_load",
                "Total cooling capacity that you need.",
                unit="kW",
                symbol="Q_n",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            PRESSURE,
            ALTITUDE,
        ),
        outputs=(
            Output("total_load", "Total capacity.", "kW", "Q_t"),
            Output("sensible_load", "Sensible capacity.", "kW", "Q_s"),
            Output("latent_load", "Latent capacity.", "kW", "Q_l"),
            Output("sensible_factor", "Sensible share.", "1", "SHF"),
            Output("moisture_factor", "Total over sensible heat (coefficient of moisture separation).", "1", "ξ"),
            Output("outlet_temperature", "Temperature of the air behind the coil.", "degC", "t_2"),
            Output("outlet_humidity", "Water in the air behind the coil.", "1", "W_2"),
            Output("outlet_relative_humidity", "Relative humidity behind the coil.", "1", "φ_2"),
            Output("water_outlet", "Temperature of the water at the outlet.", "degC", "t_w2"),
            Output("condensate", "Condensate.", "kg/h", "m_k"),
            Output("effectiveness", "Effectiveness, of temperature when dry, of enthalpy when wet.", "1", "ε"),
            Output("utilization", "Capacity needed over capacity.", "1", "u"),
        ),
        formulas=(
            "dry: Q_d = ε_d·C_min·(t_1 − t_w1), C_a = m_a·c_p, c_p = 1.006 + 1.86·W_1",
            "NTU = 1/[(1/U_a + 1/U_w)·C_min], r = C_min/C_max",
            "wet: Q_e = ε_w·m_a·[h_1 − h_sat(t_w1)]",
            "NTU_w = 1/[(c_p/U_a + c_s/U_w)·m_a], r_w = m_a·c_s/(m_w·c_w)",
            "c_s = [h_sat(t_w2) − h_sat(t_w1)]/(t_w2 − t_w1)",
            "t_w2 = t_w1 + Q_e/(m_w·c_w)",
            "ε = [1 − exp(−NTU·(1 − r))]/[1 − r·exp(−NTU·(1 − r))]",
            "Q_t = max(Q_d, Q_e)",
            "h_e = h_1 − (Q_t/m_a)/(1 − exp(−N_a)), h_sat(t_e) = h_e",
            "N_a = U_a/(m_a·c_p)",
            "t_2 = t_e + (t_1 − t_e)·exp(−N_a)",
            "W_2 = (h_1 − Q_t/m_a − 1.006·t_2)/(2501 + 1.86·t_2)",
            "Q_s = m_a·c_p·(t_1 − t_2), Q_l = Q_t − Q_s",
            "SHF = Q_s/Q_t, ξ = Q_t/Q_s",
            "m_k = 3600·m_a·(W_1 − W_2)",
            "u = Q_n/Q_t",
        ),
        assumptions=(
            "Air and water flow against each other, which is right for coils of four and more rows.",
            "Heat and water move alike between air and wet surface (Lewis number of 1).",
            (
                "The coil is all dry or all wet. Both ways give a little less than a coil that is wet in part, so the "
                "larger one counts."
            ),
        ),
        limitations=(
            (
                "The conductances must be for your air and water flow. Take them from tests or from the maker; water "
                "on the fins changes the air side by 10 to 20 %."
            ),
            "The capacity of a coil that is wet in part is up to about 5 % larger.",
            "The heat of the condensate is left out, below 2 %.",
            "For one or two rows the crossflow gives less.",
        ),
        sources=(
            PNL_COIL,
            PSYCHROLIB,
            own(
                "Enthalpy method",
                "On a wet surface the difference of enthalpy between air and saturated air at the surface drives heat and water together; the saturation line is taken as straight over the range of the water.",
            ),
        ),
        related=(
            "mechanical/N-5003",
            "mechanical/D-1009",
            "mechanical/N-5102",
        ),
        formula=_formula,
    )
)

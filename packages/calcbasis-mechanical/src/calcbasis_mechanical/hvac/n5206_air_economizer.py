"""mechanical/N-5206 — cooling with outdoor air: economizer."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import (
    ALTITUDE,
    MOLAR_RATIO,
    PRESSURE,
    PSYCHROLIB,
    air_inputs,
    air_pressure,
    enthalpy,
    humidity_from,
    own,
    scope_error,
    vapor_pressure,
)

CALC_ID = "mechanical/N-5206"


def _formula(v, ctx):
    pressure = air_pressure(CALC_ID, v, ctx)
    tr, wr = humidity_from(CALC_ID, v, "return_", pressure)
    hr, tc = enthalpy(tr, wr), v["coil_temperature"]
    least, most = v["least_share"], v["largest_share"]
    if tc >= tr:
        raise scope_error(CALC_ID, "the coil air is not colder than the return air.", "Check coil_temperature.")
    if least > most:
        raise scope_error(CALC_ID, "the least share is above the largest one.", "Check least_share and largest_share.")
    p = v["coil_humidity"] * vapor_pressure(tc)
    if p >= pressure:
        raise scope_error(CALC_ID, "the pressure is too low for this coil.", "Check absolute_pressure.")
    wc = MOLAR_RATIO * p / (pressure - p)
    hc = enthalpy(tc, wc)

    def load(x: float, to: float, wo: float) -> float:
        h, w = x * enthalpy(to, wo) + (1.0 - x) * hr, x * wo + (1.0 - x) * wr
        t = (h - 2501.0 * w) / (1.006 + 1.86 * w)
        if t <= tc + 1e-9:
            return 0.0
        return v["supply_flow"] * max((h - hc) if w > wc else (1.006 + 1.86 * w) * (t - tc), 0.0)

    base = with_control = free = partial = total = 0.0
    for row in v["bins"]:
        to, hours = row["temperature"], row["hours"]
        vapor = row["relative_humidity"] * vapor_pressure(to)
        if vapor >= pressure:
            raise scope_error(CALC_ID, "a state of the outdoor air is impossible.", "Check absolute_pressure.")
        wo = MOLAR_RATIO * vapor / (pressure - vapor)
        cooler, lighter = to < tr, enthalpy(to, wo) < hr
        is_open = {"temperature": cooler, "enthalpy": lighter, "both": cooler and lighter}[v["control"]]
        share_o = least
        if is_open:
            share_o = most if to > tc else min(max((tr - tc) / (tr - to), least), most)
        plain, better = load(least, to, wo), load(share_o, to, wo)
        base += plain * hours
        with_control += better * hours
        total += hours
        if better <= 1e-6 * v["supply_flow"]:
            free += hours
        elif share_o > least:
            partial += hours
    out = {
        "cooling_base": base,
        "cooling_economizer": with_control,
        "saving": base - with_control,
        "free_hours": free,
        "partial_hours": partial,
        "total_hours": total,
    }
    if base > 0.0:
        out["saving_share"] = (base - with_control) / base
        if with_control > base * (1.0 + 1e-9):
            ctx.warn("control_costs_energy", "The control brings in air that costs more cooling. Use control both.")
    if v["cooling_cop"] is not None:
        out["electricity_saved"] = out["saving"] / v["cooling_cop"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Air economizer: hours and energy of cooling with outdoor air",
        version="1.0.0",
        summary=(
            "Cooling load of an air system over the year with and without a control that takes more outdoor air "
            "when it is cool, by temperature, by enthalpy or by both, from the hours of the outdoor states."
        ),
        keywords=(
            "air economizer",
            "free cooling hours",
            "enthalpy control outdoor air",
            "dry bulb changeover",
            "outdoor air cooling",
            "bin method cooling",
            "新风经济器",
            "过渡季全新风",
            "焓值控制",
            "免费供冷",
            "新风供冷小时数",
            "变新风比",
        ),
        inputs=(
            *air_inputs("return_", "return air", "_r"),
            Param(
                "bins",
                "States of the outdoor air in the hours with cooling demand.",
                kind="table",
                min_rows=1,
                max_rows=200,
                fields=(
                    Param("temperature", "Temperature.", unit="degC", symbol="t_j", hard_min=-40.0, hard_max=60.0),
                    Param("relative_humidity", "Relative humidity.", symbol="φ_j", hard_min=0.0, hard_max=1.0),
                    Param("hours", "Hours in which the state occurs.", unit="h", symbol="h_j", hard_min=0.0),
                ),
            ),
            Param(
                "supply_flow",
                "Mass flow of the supply air (dry air).",
                unit="kg/s",
                symbol="m_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "coil_temperature",
                "Temperature of the air behind the coil.",
                unit="degC",
                symbol="t_c",
                hard_min=2.0,
                hard_max=30.0,
            ),
            Param(
                "coil_humidity",
                "Relative humidity of the air behind a wet coil.",
                symbol="φ_c",
                hard_min=0.7,
                hard_max=1.0,
                default=0.95,
                default_reason="usual for coils of four and more rows",
            ),
            Param("least_share", "Least share of outdoor air.", symbol="x_l", hard_min=0.0, hard_max=1.0),
            Param(
                "largest_share",
                "Largest share of outdoor air that ducts and dampers allow.",
                symbol="x_h",
                hard_min=0.0,
                hard_max=1.0,
                default=1.0,
                default_reason="ducts for full outdoor air",
            ),
            Param(
                "control",
                "When more outdoor air is taken: temperature, below the return temperature; enthalpy, below the return enthalpy; both, only if both are lower.",
                kind="choice",
                choices=("temperature", "enthalpy", "both"),
                default="enthalpy",
                default_reason="least cooling in humid weather",
            ),
            Param(
                "cooling_cop",
                "Cold per electricity of the cooling plant.",
                symbol="COP_c",
                hard_min=0.1,
                hard_max=30.0,
                required=False,
            ),
            PRESSURE,
            ALTITUDE,
        ),
        outputs=(
            Output("cooling_base", "Cooling with the least outdoor air.", "kW*h", "Q_a"),
            Output("cooling_economizer", "Cooling with the control.", "kW*h", "Q_b"),
            Output("saving", "Cooling saved.", "kW*h", "Q_v"),
            Output("saving_share", "Share saved.", "1", "s_v"),
            Output("free_hours", "Hours without any cooling by the plant.", "h", "h_f"),
            Output("partial_hours", "Hours with more outdoor air and some cooling by the plant.", "h", "h_p"),
            Output("total_hours", "All hours of the table.", "h", "h_t"),
            Output("electricity_saved", "Electricity saved.", "kW*h", "E_v"),
        ),
        formulas=(
            "control open: x_j = (t_r − t_c)/(t_r − t_j) within x_l and x_h, or x_h (t_j > t_c)",
            "control closed: x_j = x_l",
            "h_m = x_j·h_o + (1 − x_j)·h_r, W_m = x_j·W_o + (1 − x_j)·W_r",
            "wet: q_j = m_s·(h_m − h_c) if W_m > W_c = W(t_c, φ_c), not below 0",
            "dry: q_j = m_s·(1.006 + 1.86·W_m)·(t_m − t_c), not below 0",
            "Q_b = Σ q_j·h_j; Q_a the same with x_j = x_l",
            "Q_v = Q_a − Q_b, s_v = Q_v/Q_a",
            "E_v = Q_v/COP_c",
        ),
        assumptions=(
            "The supply air has the same flow and the same temperature behind the coil in all hours.",
            "The state of the return air stays the same.",
        ),
        limitations=(
            "Use only hours in which the rooms ask for cooling and the system runs.",
            "In dry cool weather much outdoor air dries the rooms. Humidifying can cost more than the saving.",
            "Sensors of enthalpy drift. A poor sensor can lose the advantage over the temperature control.",
            "Exhaust fans and dampers must cope with the large flow of outdoor air.",
        ),
        sources=(
            PSYCHROLIB,
            own(
                "Balance of each outdoor state",
                "Mixture of outdoor and return air, cooled to the state behind the coil, times the hours of the state.",
            ),
        ),
        related=(
            "mechanical/N-5004",
            "mechanical/N-5208",
            "mechanical/N-1007",
        ),
        formula=_formula,
    )
)

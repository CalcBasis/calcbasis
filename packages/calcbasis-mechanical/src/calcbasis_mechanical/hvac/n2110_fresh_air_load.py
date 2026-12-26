"""mechanical/N-2110 — load of the fresh air."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import ALTITUDE, PRESSURE, PSYCHROLIB, air_inputs, air_pressure, enthalpy, humidity_from, own, volume

CALC_ID = "mechanical/N-2110"


def _formula(v, ctx):
    pressure = air_pressure(CALC_ID, v, ctx)
    ti, wi = humidity_from(CALC_ID, v, "room_", pressure)
    to, wo = humidity_from(CALC_ID, v, "outdoor_", pressure)
    mass = v["flow"] / 3600.0 * (v["density"] or 1.0 / volume(to, wo, pressure))
    warm = mass * (1.006 + 1.86 * wo) * (to - ti)
    wet = mass * (wo - wi) * (2501.0 + 1.86 * ti)
    sensible, latent = (1.0 - v["sensible_recovery"]) * warm, (1.0 - v["moisture_recovery"]) * wet
    if warm * wet < 0.0:
        ctx.warn("opposite_signs", "Heat and moisture have opposite signs: do not simply add them for a coil.")
    return {
        "total": sensible + latent,
        "sensible": sensible,
        "latent": latent,
        "without_recovery": warm + wet,
        "moisture": 3600.0 * (1.0 - v["moisture_recovery"]) * mass * (wo - wi),
        "mass_flow": mass,
        "outdoor_enthalpy": enthalpy(to, wo),
        "room_enthalpy": enthalpy(ti, wi),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Load of the fresh air: sensible, latent and total, with heat recovery",
        version="1.0.0",
        summary=(
            "Cooling or heating load that fresh air puts on an air conditioning system, split into heat and "
            "moisture, with the saving by a heat recovery unit."
        ),
        keywords=(
            "fresh air load",
            "ventilation load",
            "outdoor air cooling load",
            "latent load fresh air",
            "enthalpy difference method",
            "新风负荷",
            "新风冷负荷",
            "新风热负荷",
            "焓差法",
            "全热回收",
        ),
        inputs=(
            Param("flow", "Flow of fresh air.", unit="m**3/h", symbol="L_f", hard_min=0.0, hard_min_exclusive=True),
            *air_inputs("room_", "air in the room", "_i"),
            *air_inputs("outdoor_", "outdoor air", "_o"),
            Param(
                "density",
                "Mass of dry air per volume that belongs to the flow, such as 1.2 kg/m³ for a flow at standard state; that of the outdoor air if left out.",
                unit="kg/m**3",
                symbol="ρ_a",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "sensible_recovery",
                "Temperature efficiency of heat recovery.",
                symbol="η_t",
                hard_min=0.0,
                hard_max=1.0,
                default=0.0,
                default_reason="no heat recovery",
            ),
            Param(
                "moisture_recovery",
                "Moisture efficiency of heat recovery.",
                symbol="η_w",
                hard_min=0.0,
                hard_max=1.0,
                default=0.0,
                default_reason="no recovery of moisture",
            ),
            PRESSURE,
            ALTITUDE,
        ),
        outputs=(
            Output("total", "Load with heat recovery; negative in winter, when it is a heating load.", "kW", "Q_f"),
            Output("sensible", "Sensible part.", "kW", "Q_s"),
            Output("latent", "Latent part.", "kW", "Q_l"),
            Output("without_recovery", "Load without heat recovery.", "kW", "Q_u"),
            Output("moisture", "Water to be removed; negative when it has to be added.", "kg/h", "G_w"),
            Output("mass_flow", "Flow of dry air.", "kg/s", "m_a"),
            Output("outdoor_enthalpy", "Enthalpy of the outdoor air.", "kJ/kg", "h_o"),
            Output("room_enthalpy", "Enthalpy of the air in the room.", "kJ/kg", "h_i"),
        ),
        formulas=(
            "m_a = ρ_a·L_f/3600",
            "Q_u = m_a·(h_o − h_i)",
            "Q_s = (1 − η_t)·m_a·(1.006 + 1.86·W_o)·(t_o − t_i)",
            "Q_l = (1 − η_w)·m_a·(W_o − W_i)·(2501 + 1.86·t_i)",
            "Q_f = Q_s + Q_l",
            "G_w = 3600·(1 − η_w)·m_a·(W_o − W_i)",
        ),
        assumptions=("The fresh air is brought to the state of the room.",),
        limitations=(
            (
                "In dry summers the latent part can be negative. A coil cannot use this unless the room itself needs "
                "drying."
            ),
            "Heat recovery saves nothing when its fans need more power than it moves: see mechanical/N-5201.",
        ),
        sources=(
            PSYCHROLIB,
            own("Load of fresh air", "Balance of energy and water between outdoor air and air of the room."),
        ),
        related=(
            "mechanical/N-5004",
            "mechanical/N-5201",
            "mechanical/N-2109",
        ),
        formula=_formula,
    )
)

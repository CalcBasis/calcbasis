"""mechanical/H-6106 — heater and freezing time of a water tank."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import fraction, own, positive, scope_error
from ._ground import AHTT_ICE, HEAT_WATER, LATENT_WATER
from ._insulation import AMBIENT, CONDUCTIVITY, SURFACE, THICKNESS

CALC_ID = "mechanical/H-6106"


FREEZE = own(
    "Heat balance of a mixed tank with inflow",
    "Derived from the balance of energy before and during freezing.",
)


def _formula(v, ctx):
    air, held = v["ambient_temperature"], v["holding_temperature"]
    if air >= held:
        raise scope_error(CALC_ID, "the air is not colder than the water.", "No heater is needed.")
    if v["inflow"] and v["inflow_temperature"] is None:
        raise CalcError("missing_input", f"{CALC_ID}: inflow needs inflow_temperature.", hint="Give both.")
    wall = v["insulation_thickness"] / 1000.0 / v["conductivity"] + 1.0 / v["coefficient"]
    conductance = v["area"] / wall + v["bridge_conductance"]
    loss = conductance * (held - air)
    stream = v["inflow"] / 3600.0 * HEAT_WATER
    warm = v["inflow_temperature"]
    brought = stream * (warm - held) if stream else 0.0
    out = {
        "heat_loss": loss / 1000.0,
        "heater_power": v["reserve"] * max(loss - brought, 0.0) / 1000.0,
        "conductance": conductance,
    }
    if warm is not None and warm > held:
        out["needed_inflow"] = 3600.0 * loss / (HEAT_WATER * (warm - held))
    drain = -conductance * air - (stream * warm if stream else 0.0)  # heat taken from water at 0 °C
    if drain > 0.0:
        end = -drain / (conductance + stream)
        first = v["water_mass"] * HEAT_WATER / (conductance + stream) * math.log((held - end) / -end) / 3600.0
        second = v["ice_share"] * v["water_mass"] * LATENT_WATER * 1000.0 / drain / 3600.0
        out["time_to_zero"], out["time_to_ice"], out["time_total"] = first, second, first + second
    else:
        ctx.warn("no_freezing", "The water does not reach 0 °C under these conditions.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Freeze protection of a water tank: heater and time without heat",
        version="1.0.0",
        summary=(
            "Heater that keeps an insulated water tank above freezing on the design day, the time it can stand "
            "without heat until it reaches 0 °C and until a share of it is ice, and the inflow that would do "
            "instead of a heater."
        ),
        keywords=(
            "tank freeze protection heater",
            "water tank freezing time",
            "fire water tank heating",
            "tank heater sizing winter",
            "prevent water tank freezing",
            "水箱防冻加热",
            "消防水箱防冻",
            "水池防冻加热功率",
            "水箱冻结时间",
            "水箱电加热功率",
        ),
        inputs=(
            positive("water_mass", "Mass of the water.", "kg", "m"),
            positive("area", "Outer area that loses heat.", "m**2", "A"),
            THICKNESS,
            CONDUCTIVITY,
            SURFACE,
            Param(
                "bridge_conductance",
                "Heat flow through supports, nozzles and bare parts per kelvin.",
                unit="W/K",
                symbol="G_b",
                hard_min=0.0,
                default=0.0,
                default_reason="none",
            ),
            AMBIENT,
            Param(
                "holding_temperature",
                "Temperature to be held.",
                unit="degC",
                symbol="t_h",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=60.0,
            ),
            Param(
                "inflow",
                "Water that flows through all the time.",
                unit="kg/h",
                symbol="m_i",
                hard_min=0.0,
                default=0.0,
                default_reason="standing water",
            ),
            Param(
                "inflow_temperature",
                "Its temperature.",
                unit="degC",
                symbol="t_i",
                hard_min=0.0,
                hard_max=100.0,
                required=False,
            ),
            Param(
                "reserve",
                "Factor on the heater.",
                unit="1",
                symbol="S",
                hard_min=1.0,
                hard_max=3.0,
                default=1.0,
                default_reason="no reserve",
            ),
            fraction(
                "ice_share",
                "Share of the water that may freeze.",
                "x_i",
                default=0.1,
                default_reason="heaters and pipes stay free",
            ),
        ),
        outputs=(
            Output("heat_loss", "Heat loss at the temperature held.", "kW", "Q"),
            Output("heater_power", "Heater with its reserve.", "kW", "P"),
            Output("time_to_zero", "Time without heater from the temperature held to 0 °C.", "h", "τ_0"),
            Output("time_to_ice", "Further time until the share is frozen.", "h", "τ_i"),
            Output("time_total", "Both times together.", "h", "τ"),
            Output("needed_inflow", "Inflow that holds the temperature without a heater.", "kg/h", "m_n"),
            Output("conductance", "Heat flow per kelvin.", "W/K", "G"),
        ),
        formulas=(
            "G = A/(s/k + 1/h) + G_b, Q = G·(t_h − t_a)",
            "P = S·max(Q − m_i·c·(t_i − t_h), 0), c = 4220 J/(kg·K)",
            (
                "without heater: t_e = (G·t_a + m_i·c·t_i)/(G + m_i·c), τ_0 = m·c/(G + m_i·c)·ln((t_h − t_e)/(0 − "
                "t_e)) for t_e < 0"
            ),
            "τ_i = x_i·m·333.3 kJ/kg/(−G·t_a − m_i·c·t_i)",
            "m_n = Q/(c·(t_i − t_h)) for t_i > t_h",
        ),
        assumptions=(
            (
                "The water is mixed, and the wall has its temperature; the heat stored in wall and insulation is left "
                "out."
            ),
            "Ice does not add to the insulation, which is on the safe side.",
        ),
        limitations=(
            (
                "Water below about 4 °C rises, so ice forms at the top first and on bare metal before the mean "
                "reaches 0 °C."
            ),
            "Thin lines, level gauges and valves freeze long before the tank: see mechanical/P-809.",
            "An open surface loses more: add mechanical/H-6107.",
        ),
        sources=(
            FREEZE,
            AHTT_ICE,
        ),
        related=(
            "mechanical/H-5113",
            "mechanical/V-9606",
            "mechanical/H-6107",
            "mechanical/P-809",
        ),
        formula=_formula,
    )
)

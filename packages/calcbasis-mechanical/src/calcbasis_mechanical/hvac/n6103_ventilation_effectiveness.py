"""mechanical/N-6103 — ventilation effectiveness and air exchange efficiency."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import NIELSEN_1999, NPTEL_JETS, missing, scope_error

CALC_ID = "mechanical/N-6103"


def _ratio(low: float, out: float, zone: float, what: str) -> float:
    if zone == low or (out - low) / (zone - low) <= 0.0:
        raise scope_error(
            CALC_ID,
            f"these {what} give no effectiveness.",
            "Exhaust and occupied zone must both lie above, or both below, the supply air.",
        )
    return (out - low) / (zone - low)


def _group(v, names: tuple[str, ...]) -> bool:
    given = [v[name] is not None for name in names]
    if any(given) and not all(given):
        raise missing(CALC_ID, f"{', '.join(names)} belong together.", "Give all three or none.")
    return all(given)


def _formula(v, ctx):
    out = {}
    if _group(v, ("supply_level", "exhaust_level", "zone_level")):
        out["pollutant_effectiveness"] = _ratio(
            v["supply_level"], v["exhaust_level"], v["zone_level"], "concentrations"
        )
        if out["pollutant_effectiveness"] < 0.95:
            ctx.warn(
                "short_circuit", "The exhaust is cleaner than the occupied zone: supply air is lost to the exhaust."
            )
    if _group(v, ("supply_temperature", "exhaust_temperature", "zone_temperature")):
        out["temperature_effectiveness"] = _ratio(
            v["supply_temperature"], v["exhaust_temperature"], v["zone_temperature"], "temperatures"
        )
    if _group(v, ("volume", "flow", "mean_age")):
        constant = out["time_constant"] = 60.0 * v["volume"] / v["flow"]
        out["air_changes"] = v["flow"] / v["volume"]
        out["exchange_efficiency"] = constant / (2.0 * v["mean_age"])
        if out["exchange_efficiency"] > 1.0 + 1e-9:
            raise scope_error(
                CALC_ID,
                "the air exchange efficiency would be above 1.",
                "The mean age cannot be below half of volume over flow: check the three values.",
            )
    if not out:
        raise missing(
            CALC_ID, "there is nothing to work out.", "Give concentrations, temperatures or the age of the air."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Ventilation effectiveness and air exchange efficiency of a room",
        version="1.0.0",
        summary=(
            "How well the air reaches people and carries off heat and pollutants: effectiveness from the "
            "concentrations or the temperatures in supply, exhaust and occupied zone, and the air exchange "
            "efficiency from the mean age of the air."
        ),
        keywords=(
            "ventilation effectiveness",
            "contaminant removal effectiveness",
            "air exchange efficiency",
            "mean age of air",
            "temperature effectiveness",
            "spatial diffusion coefficient",
            "通风效率",
            "换气效率",
            "空气龄",
            "温度效率",
            "排污效率",
            "能量利用系数",
        ),
        inputs=(
            Param(
                "supply_level",
                "Concentration in the supply air, in any unit.",
                unit="1",
                symbol="c_0",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "exhaust_level",
                "Concentration in the exhaust air, in the same unit.",
                unit="1",
                symbol="c_R",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "zone_level",
                "Mean concentration in the occupied zone or at a person, in the same unit.",
                unit="1",
                symbol="c_z",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "supply_temperature",
                "Temperature of the supply air.",
                unit="degC",
                symbol="t_s",
                hard_min=-20.0,
                hard_max=80.0,
                required=False,
            ),
            Param(
                "exhaust_temperature",
                "Temperature of the exhaust air.",
                unit="degC",
                symbol="t_e",
                hard_min=-20.0,
                hard_max=80.0,
                required=False,
            ),
            Param(
                "zone_temperature",
                "Mean temperature of the occupied zone.",
                unit="degC",
                symbol="t_z",
                hard_min=-20.0,
                hard_max=80.0,
                required=False,
            ),
            Param(
                "volume",
                "Volume of the room.",
                unit="m**3",
                symbol="V_r",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "flow", "Supply air.", unit="m**3/h", symbol="V", hard_min=0.0, hard_min_exclusive=True, required=False
            ),
            Param(
                "mean_age",
                "Mean age of the air in the room, from a tracer gas.",
                unit="min",
                symbol="τ_m",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output("pollutant_effectiveness", "Effectiveness for the pollutant.", "1", "ε_c"),
            Output("temperature_effectiveness", "Effectiveness for heat.", "1", "ε_t"),
            Output("exchange_efficiency", "Air exchange efficiency.", "1", "ε_a"),
            Output("time_constant", "Shortest time in which the air could be changed.", "min", "τ_n"),
            Output("air_changes", "Air changes per hour.", "1/h", "N"),
        ),
        formulas=(
            "ε_c = (c_R − c_0)/(c_z − c_0)",
            "ε_t = (t_e − t_s)/(t_z − t_s)",
            "τ_n = 60·V_r/V, N = V/V_r",
            "ε_a = τ_n/(2·τ_m)",
        ),
        assumptions=(
            "Steady state.",
            (
                "Full mixing gives 1 for both effectivenesses and 0.5 for the air exchange efficiency; piston flow "
                "gives an efficiency of 1."
            ),
        ),
        limitations=(
            "Below 1 the air short-circuits from supply to exhaust; displacement ventilation gives more than 1.",
            "The effectiveness holds for this source and place of measurement only.",
            "The mean age is that of the whole room, not of the exhaust air.",
        ),
        sources=(
            NIELSEN_1999,
            NPTEL_JETS,
        ),
        related=(
            "mechanical/N-6107",
            "mechanical/N-3201",
        ),
        formula=_formula,
    )
)

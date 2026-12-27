"""mechanical/H-9302 — radiation error of a gas temperature sensor."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import coefficient, positive, scope_error, temperature
from ._radiation import SIGMA, ZERO, emissivity
from ._sensors import BALANCE, REFERENCE_TEMPERATURE, check_tested, flow_factor, nasa_probe

CALC_ID = "mechanical/H-9302"


PROBE_TESTS = nasa_probe(
    "Equations 6 and 7, tables V and VI, conclusions",
    "Read for the radiation correction of wedge probes. The coefficient of the bare ones follows the wire diameter; "
    "the shielded ones had about 0.8 for all sizes of wire.",
)


def _bisect(function, low: float, high: float) -> float:
    """Zero of a function that rises from low to high; the bounds may come in either order."""
    low, high = min(low, high), max(low, high)
    for _ in range(200):
        middle = (low + high) / 2.0
        low, high = (middle, high) if function(middle) < 0.0 else (low, middle)
    return (low + high) / 2.0


def _tests(v, ctx) -> tuple[float, float]:
    if any(v[n] is None for n in ("mach", "total_pressure", "wire_diameter")):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the probe equations need mach, total_pressure and wire_diameter.",
            hint="Give all three, or use the balance.",
        )
    if not 0.1 <= v["wire_diameter"] <= 1.1:
        raise scope_error(CALC_ID, "the wire lies outside 0.1 mm to 1.1 mm.", "Use the balance.")
    factor = 2.5 * v["wire_diameter"] ** 0.45 if v["method"] == "nasa_bare" else 0.8
    factor /= flow_factor(v["mach"], v["total_pressure"])
    given, wall = v["temperature"] + ZERO, v["wall_temperature"] + ZERO
    if wall > given:
        raise scope_error(CALC_ID, "the probe equations are for walls colder than the gas.", "Use the balance.")

    def gas(t: float) -> float:
        return t + factor * (t / REFERENCE_TEMPERATURE) ** 3.82 * (1.0 - (wall / t) ** 4)

    shown = given if v["reading"] == "indicated" else _bisect(lambda t: gas(t) - given, wall, given)
    check_tested(ctx, v["mach"], v["total_pressure"], shown)
    return gas(shown), shown


def _formula(v, ctx):
    given, wall = v["temperature"] + ZERO, v["wall_temperature"] + ZERO
    if min(given, wall) <= 0.0:
        raise scope_error(CALC_ID, "a temperature is at absolute zero.", "Check the temperatures.")
    if v["method"] != "balance":
        gas, shown = _tests(v, ctx)
        return {"error": shown - gas, "gas_temperature": gas - ZERO, "indicated_temperature": shown - ZERO}
    if v["coefficient"] is None or v["sensor_emissivity"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the balance needs coefficient and sensor_emissivity.",
            hint="mechanical/H-3003 gives the coefficient.",
        )
    if (v["shield_coefficient"] is None) != (v["shield_emissivity"] is None):
        raise CalcError(
            "missing_input", f"{CALC_ID}: a shield needs its coefficient and its emissivity.", hint="Give both or none."
        )
    pull, out = v["sensor_emissivity"] * SIGMA / v["coefficient"], {}
    shield = v["shield_coefficient"] is not None
    if shield:
        push = v["shield_emissivity"] * SIGMA / (2.0 * v["shield_coefficient"])
    seen = wall
    if v["reading"] == "gas":
        gas = given
        if shield:
            seen = _bisect(lambda t: t + push * (t**4 - wall**4) - gas, wall, gas)
        shown = _bisect(lambda t: t + pull * (t**4 - seen**4) - gas, seen, gas)
    else:
        shown = given
        if shield:
            seen = _bisect(lambda t: t + push * (t**4 - wall**4) - shown - pull * (shown**4 - t**4), wall, shown)
        gas = shown + pull * (shown**4 - seen**4)
        if gas <= 0.0:
            raise scope_error(CALC_ID, "the gas would be below absolute zero.", "Check coefficient and temperatures.")
    if shield:
        out["shield_temperature"] = seen - ZERO
    if abs(shown - gas) > 0.1 * gas:
        ctx.warn("large_correction", "The error is above 10 % of the absolute temperature: use a shield or more flow.")
    return out | {
        "error": shown - gas,
        "gas_temperature": gas - ZERO,
        "indicated_temperature": shown - ZERO,
        "radiation_coefficient": v["sensor_emissivity"] * SIGMA * (shown**2 + seen**2) * (shown + seen),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Gas temperature sensor: radiation error, bare or with a shield",
        version="1.0.1",
        summary=(
            "Error of a thermocouple in hot or cold gas because it radiates to walls of another temperature, bare "
            "or behind a radiation shield, from a heat balance or from the tests of NASA on wedge probes."
        ),
        keywords=(
            "thermocouple radiation error",
            "radiation correction gas temperature",
            "radiation shield thermocouple",
            "thermocouple reads low in hot gas",
            "shielded thermocouple",
            "suction pyrometer",
            "热电偶辐射误差",
            "烟气测温误差",
            "遮热罩",
            "气体温度测量",
            "辐射修正",
            "抽气热电偶",
        ),
        inputs=(
            Param(
                "method",
                "Heat balance with given surface coefficients, or the equations fitted to tests of wedge probes of type K wire, bare or in a shield.",
                kind="choice",
                choices=("balance", "nasa_bare", "nasa_shielded"),
                default="balance",
                default_reason="any sensor",
            ),
            Param(
                "reading",
                "What the given temperature is: that shown by the sensor, or the true one of the gas.",
                kind="choice",
                choices=("indicated", "gas"),
                default="indicated",
                default_reason="correct a reading",
            ),
            temperature("temperature", "Temperature shown by the sensor, or true temperature of the gas.", "t_x"),
            temperature("wall_temperature", "Temperature of the walls that the sensor or its shield sees.", "t_w"),
            coefficient(
                "coefficient",
                "Surface coefficient of the gas on the sensor, from mechanical/H-3003 (balance).",
                "h",
                required=False,
            ),
            emissivity("sensor_emissivity", "Emissivity of the sensor (balance).", "ε", required=False),
            coefficient(
                "shield_coefficient",
                "Surface coefficient of the gas on both sides of the shield; left out without a shield (balance).",
                "h_s",
                required=False,
            ),
            emissivity(
                "shield_emissivity", "Emissivity of the outside of the shield (balance).", "ε_s", required=False
            ),
            Param(
                "mach",
                "Mach number of the stream.",
                unit="1",
                symbol="M",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                required=False,
            ),
            positive("total_pressure", "Total pressure of the gas (tests).", "MPa", "p_t", required=False),
            positive("wire_diameter", "Diameter of the thermocouple wire (tests).", "mm", "d", required=False),
        ),
        outputs=(
            Output("error", "Temperature shown less that of the gas.", "K", "Δt"),
            Output("gas_temperature", "Temperature of the gas.", "degC", "t_g"),
            Output("indicated_temperature", "Temperature shown by the sensor.", "degC", "t_i"),
            Output("shield_temperature", "Temperature of the shield.", "degC", "t_s"),
            Output("radiation_coefficient", "Radiation of the sensor as a surface coefficient.", "W/(m**2*K)", "h_r"),
        ),
        formulas=(
            "h·(T_g − T_i) = ε·σ·(T_i⁴ − T_o⁴), T_o = T_w (bare), T_o = T_s (shield)",
            "2·h_s·(T_g − T_s) = ε_s·σ·(T_s⁴ − T_w⁴)",
            "h_r = ε·σ·(T_i² + T_o²)·(T_i + T_o)",
            "T_g − T_i = K_r/(M·p_t/p_0)^0.5·(T_i/555 K)^3.82·[1 − (T_w/T_i)⁴], p_0 = 0.1 MPa (tests)",
            "K_r = 2.5·d^0.45 (nasa_bare), K_r = 0.8 (nasa_shielded, all sizes), d in mm, K_r in K",
        ),
        assumptions=(
            "The gas lets heat rays through; walls and shield surround the sensor, which is small against them.",
            (
                "The shield is thin, passes no ray from sensor to wall, and the small heat from the sensor to it is "
                "left out."
            ),
            "No heat runs along the stem: see mechanical/H-9301.",
        ),
        limitations=(
            "Flue gas with steam, carbon dioxide or soot radiates itself and makes the error smaller.",
            "A shield slows the gas around the sensor: give the coefficient that remains inside.",
            "The equations for the probes match their tests at 810 K to 1420 K; other shapes of probe differ.",
            "The shielded probes of the tests had wires of 0.16 mm to 0.81 mm. Their single results scatter around 0.8, up to about 1.0 for one probe.",
        ),
        sources=(
            BALANCE,
            PROBE_TESTS,
        ),
        related=(
            "mechanical/H-3003",
            "mechanical/H-4003",
            "mechanical/H-9301",
            "mechanical/H-9303",
        ),
        formula=_formula,
    )
)

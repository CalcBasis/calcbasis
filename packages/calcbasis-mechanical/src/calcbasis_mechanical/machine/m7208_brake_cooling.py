"""mechanical/M-7208 — steady temperature and heat dissipation of a brake or clutch."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import exactly_one, positive

CALC_ID = "mechanical/M-7208"
SIGMA = 5.670374419e-8  # W/(m²·K⁴)
KELVIN = 273.15

COOLING = Source(
    title="Newton's law of cooling and the Stefan-Boltzmann law",
    license_status="public_domain",
    note="Heat goes from the surface to the air by convection and to the surroundings by radiation. The Stefan-Boltzmann "
    "constant is 5.670374419e-8 W/(m²·K⁴), fixed by the SI units of 2019.",
)


def _formula(v, ctx):
    given = exactly_one(CALC_ID, v, "heat_flow", "surface_temperature")
    air, area, glow = v["air_temperature"] + KELVIN, v["cooling_area"] / 1e6, v["emissivity"]
    if air <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the air temperature is below absolute zero.",
            hint="Give it in degrees Celsius.",
        )
    share, rest = v["running_share"], v["coefficient_at_rest"]
    if share < 1.0 and rest is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: with a running_share below 1 the coefficient at rest is needed.",
            hint="Give coefficient_at_rest, the heat transfer coefficient while the brake stands still.",
        )
    film = v["heat_transfer_coefficient"] * share + (0.0 if rest is None else rest * (1.0 - share))

    def parts(t: float) -> tuple[float, float]:
        return film * area * (t - air), glow * SIGMA * area * (t**4 - air**4)

    if given == "surface_temperature":
        hot = v["surface_temperature"] + KELVIN
        if hot <= air:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the surface is not warmer than the air, so it gives off no heat.",
                hint="surface_temperature has to be above air_temperature.",
            )
    else:
        heat = 1000.0 * v["heat_flow"]
        low, high = air, air + heat / (film * area)
        for _ in range(200):
            middle = (low + high) / 2.0
            if middle in (low, high):
                break
            low, high = (middle, high) if sum(parts(middle)) < heat else (low, middle)
        hot = (low + high) / 2.0
    convection, radiation = parts(hot)
    total = convection + radiation
    result = {
        "temperature": hot - KELVIN,
        "dissipated_heat": total / 1000.0,
        "convection": convection / 1000.0,
        "radiation": radiation / 1000.0,
        "total_coefficient": total / (area * (hot - air)),
        "heat_per_area": total / area / 1000.0,
    }
    if v["friction_work"] is not None:
        result["stops_per_hour"] = total * 3600.0 / (1000.0 * v["friction_work"])
    limit = v["allowable_temperature"]
    if limit is not None:
        if limit + KELVIN <= air:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the allowable temperature is not above that of the air.",
                hint="Check both temperatures.",
            )
        capacity = sum(parts(limit + KELVIN))
        result["allowable_heat"] = capacity / 1000.0
        result["heat_utilization"] = 100.0 * total / capacity
        if hot - KELVIN > limit * (1.0 + 1e-9):
            ctx.warn("too_hot", f"The surface reaches {hot - KELVIN:.4g} °C, above the allowable {limit:g} °C.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Brake cooling and steady temperature",
        version="1.0.0",
        summary=(
            "Steady temperature of a brake or clutch in continuous work, or the heat it can give off at a given temperature, by "
            "convection and radiation."
        ),
        keywords=(
            "brake cooling",
            "heat dissipation",
            "steady brake temperature",
            "stops per hour",
            "制动器散热",
            "稳态温度",
            "散热能力",
            "连续制动",
        ),
        inputs=(
            positive("heat_flow", "Mean friction heat. Give this or surface_temperature.", "kW", "P", required=False),
            Param("surface_temperature", "Temperature of the surface.", unit="degC", symbol="T_s", required=False),
            positive("cooling_area", "Surface that gives off heat.", "mm**2", "A"),
            positive(
                "heat_transfer_coefficient", "Heat transfer coefficient to the air while turning.", "W/(m**2*K)", "h_r"
            ),
            Param(
                "running_share",
                "Part of the time in which the brake turns.",
                symbol="x",
                default=1.0,
                default_reason="turns all the time",
                hard_min=0.0,
                hard_max=1.0,
            ),
            positive(
                "coefficient_at_rest",
                "Heat transfer coefficient while standing still.",
                "W/(m**2*K)",
                "h_0",
                required=False,
            ),
            Param(
                "emissivity",
                "Emissivity of the surface. Zero leaves out radiation.",
                symbol="ε",
                default=0.0,
                default_reason="radiation not counted, on the safe side",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "air_temperature",
                "Temperature of the air.",
                unit="degC",
                symbol="T_a",
                default=20.0,
                default_reason="room",
            ),
            Param("allowable_temperature", "Allowable temperature.", unit="degC", symbol="T_zul", required=False),
            positive("friction_work", "Heat of one stop, for the number of stops per hour.", "kJ", "W", required=False),
        ),
        outputs=(
            Output("temperature", "Steady temperature of the surface.", "degC", "T_s"),
            Output("dissipated_heat", "Heat given off.", "kW", "P"),
            Output("allowable_heat", "Heat given off at the allowable temperature.", "kW", "P_zul"),
            Output("heat_utilization", "Heat over that at the allowable temperature.", "percent", "U"),
            Output("stops_per_hour", "Stops per hour that produce this heat.", "1/h", "z_h"),
            Output("convection", "Part that goes into the air.", "kW", "P_c"),
            Output("radiation", "Part that is radiated.", "kW", "P_r"),
            Output("total_coefficient", "Heat transfer coefficient of both parts together.", "W/(m**2*K)", "h_t"),
            Output("heat_per_area", "Heat per surface.", "kW/m**2", "q"),
        ),
        formulas=(
            "P = P_c + P_r, h = x·h_r + (1 − x)·h_0",
            "P_c = h·A·(T_s − T_a)",
            "P_r = ε·σ·A·((T_s + 273.15)⁴ − (T_a + 273.15)⁴), σ = 5.670374419·10⁻⁸ W/(m²·K⁴)",
            "h_t = P/(A·(T_s − T_a)), q = P/A, z_h = P/W",
        ),
        assumptions=("Steady state, one temperature over the whole surface, and surroundings as warm as the air.",),
        limitations=(
            "The heat transfer coefficient depends on speed, shape and shielding; take it from tests or from the maker.",
            "Single hard stops give higher peaks; see mechanical/M-7207.",
        ),
        sources=(COOLING,),
        related=("mechanical/M-7104", "mechanical/M-7206", "mechanical/M-7207"),
        formula=_formula,
    )
)

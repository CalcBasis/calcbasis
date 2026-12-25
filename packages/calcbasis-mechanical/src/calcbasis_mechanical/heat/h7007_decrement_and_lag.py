"""mechanical/H-7007 — decrement factor and time lag of a wall to GB 50176."""

from __future__ import annotations

import cmath
import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import coefficient, gb50176, own, positive, scope_error, temperature

CALC_ID = "mechanical/H-7007"


GB_SWING = gb50176(
    "Clauses 3.3.2, 3.4.12 and 3.4.13, tables B.4.1-1 and B.4.1-2",
    "Read for the decrement factor and the time lag, the surface coefficients and the indoor temperature.",
)
MATRIX = own(
    "Periodic heat flow through a layered wall",
    "Derived as the exact solution of the heat equation for a sine wave in each layer; the hours of delay beyond one "
    "period are counted by following the phase from slow to fast swings.",
)
STEPS = 400


def _layers(rows) -> list[tuple[float, float]]:
    """Resistance and heat capacity of each layer per area."""
    out = []
    for n, row in enumerate(rows, 1):
        solid = [row[x] for x in ("thickness", "conductivity", "density", "specific_heat")]
        if row["resistance"] > 0.0 and not any(solid):
            out.append((row["resistance"], 0.0))
        elif row["resistance"] == 0.0 and all(solid):
            d, k, density, heat = solid
            out.append((d / 1000.0 / k, density * heat * d / 1000.0))
        else:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: layer {n} needs thickness, conductivity, density and specific_heat, or only a resistance.",
                hint="Give the one or the other.",
            )
    return out


def _damping(layers, inner: float, outer: float, omega: float) -> tuple[float, float]:
    """Logarithm of outdoor swing over inner face swing, and its phase between -pi and pi."""
    # state (temperature, flux) from the inner face outwards, for a swing of 1 K of the inner face
    t, q, size = 1.0 + 0.0j, inner + 0.0j, 0.0
    for r, c in layers:
        g = cmath.sqrt(1j * omega * r * c)
        if abs(g) < 1e-6:
            t, q = t + r * q, q + 1j * omega * c * t
        else:
            # cosh and sinh without their common factor e^g / 2
            ch, sh = 1.0 + cmath.exp(-2.0 * g), 1.0 - cmath.exp(-2.0 * g)
            t, q = ch * t + r * sh / g * q, g * sh / r * t + ch * q
            size += g.real - math.log(2.0)
            t, q = t * cmath.exp(1j * g.imag), q * cmath.exp(1j * g.imag)
        scale = abs(t)
        t, q, size = t / scale, q / scale, size + math.log(scale)
    t += q / outer
    return size + math.log(abs(t)), cmath.phase(t)


def _formula(v, ctx):
    layers = _layers(v["layers"])
    inner, outer, omega = v["inner_coefficient"], v["outer_coefficient"], 2.0 * math.pi / (v["period"] * 3600.0)
    inertia = sum(math.sqrt(omega * r * c) for r, c in layers)
    if inertia > 100.0:
        raise scope_error(CALC_ID, "no swing of this period passes such a thick wall.", "Check the layers.")
    phase = 0.0
    for n in range(1, STEPS + 1):
        size, angle = _damping(layers, inner, outer, omega * (n / STEPS) ** 2)
        phase += (angle - phase + math.pi) % (2.0 * math.pi) - math.pi
    transmittance = 1.0 / (1.0 / inner + sum(r for r, _ in layers) + 1.0 / outer)
    out = {
        "decrement": math.exp(size),
        "time_lag": phase / (2.0 * math.pi) * v["period"],
        "transmittance": transmittance,
        "thermal_inertia": inertia,
        "heat_capacity": sum(c for _, c in layers),
    }
    if v["outdoor_amplitude"] is not None:
        out["inner_amplitude"] = v["outdoor_amplitude"] / out["decrement"]
        if v["outdoor_mean"] is not None:
            room = v["indoor_temperature"]
            mean = room + transmittance / inner * (v["outdoor_mean"] - room)
            out["inner_maximum"] = mean + out["inner_amplitude"]
    elif v["outdoor_mean"] is not None:
        raise CalcError("missing_input", f"{CALC_ID}: outdoor_mean needs outdoor_amplitude.", hint="Give both.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Decrement factor and time lag of a wall or roof (GB 50176)",
        version="1.0.0",
        summary=(
            "How much a wall or roof damps the daily swing of the outdoor temperature and by how many hours it "
            "delays it, for any layers, with the swing and the highest temperature of its inner face."
        ),
        keywords=(
            "decrement factor",
            "time lag of wall",
            "thermal mass",
            "periodic heat flow",
            "thermal inertia summer",
            "inner surface temperature amplitude",
            "衰减倍数",
            "延迟时间",
            "围护结构隔热",
            "周期传热",
            "GB 50176 热惰性",
            "内表面最高温度",
        ),
        inputs=(
            Param(
                "layers",
                "Layers from the room to the outside; for an air gap give its resistance.",
                kind="table",
                fields=(
                    Param(
                        "thickness",
                        "Thickness of the layer.",
                        unit="mm",
                        symbol="d_i",
                        hard_min=0.0,
                        default=0.0,
                        default_reason="air gap, given by its resistance",
                    ),
                    Param(
                        "conductivity",
                        "Thermal conductivity of the layer.",
                        unit="W/(m*K)",
                        symbol="λ_i",
                        hard_min=0.0,
                        default=0.0,
                        default_reason="air gap, given by its resistance",
                    ),
                    Param(
                        "density",
                        "Density of the layer.",
                        unit="kg/m**3",
                        symbol="ρ_i",
                        hard_min=0.0,
                        default=0.0,
                        default_reason="air gap, given by its resistance",
                    ),
                    Param(
                        "specific_heat",
                        "Specific heat of the layer.",
                        unit="J/(kg*K)",
                        symbol="c_i",
                        hard_min=0.0,
                        default=0.0,
                        default_reason="air gap, given by its resistance",
                    ),
                    Param(
                        "resistance",
                        "Resistance of an air gap or another layer without mass, in place of the rest.",
                        unit="m**2*K/W",
                        symbol="R_i",
                        hard_min=0.0,
                        default=0.0,
                        default_reason="layer given by its material",
                    ),
                ),
                min_rows=1,
                max_rows=12,
            ),
            coefficient(
                "inner_coefficient",
                "Surface coefficient inside.",
                "α_i",
                default=8.7,
                default_reason="GB 50176-2016 table B.4.1-1: walls, floors and flat ceilings",
            ),
            coefficient(
                "outer_coefficient",
                "Surface coefficient outside.",
                "α_e",
                default=19.0,
                default_reason="GB 50176-2016 table B.4.1-2: outer walls and roofs in summer",
            ),
            positive(
                "outdoor_amplitude",
                "Swing of the sol-air or air temperature outside, from mean to peak.",
                "K",
                "Θ_e",
                required=False,
            ),
            temperature("outdoor_mean", "Mean of the sol-air temperature over the day.", "t_m", required=False),
            temperature(
                "indoor_temperature",
                "Indoor temperature, taken as constant.",
                "t_i",
                required=False,
                default=26.0,
                default_reason="GB 50176-2016 clause 3.3.2: air conditioned rooms in summer",
            ),
            positive("period", "Period of the swing.", "h", "P", default=24.0, default_reason="one day"),
        ),
        outputs=(
            Output("decrement", "Decrement factor, outdoor swing over that of the inner face.", "1", "ν"),
            Output("time_lag", "Delay of the peak of the inner face.", "h", "ξ"),
            Output("transmittance", "Heat transfer coefficient K.", "W/(m**2*K)", "K"),
            Output("thermal_inertia", "Thermal inertia index D of all layers.", "1", "D"),
            Output("inner_amplitude", "Swing of the inner face.", "K", "Θ_i"),
            Output("inner_maximum", "Highest temperature of the inner face.", "degC", "t_max"),
            Output("heat_capacity", "Heat capacity per area.", "J/(m**2*K)", "C"),
        ),
        formulas=(
            "ν = Θ_e/Θ_i (3.4.12), ξ = ξ_i − ξ_e (3.4.13)",
            (
                "[θ, q] = Z·[θ, q] through each layer, Z_11 = Z_22 = cosh g, Z_12 = d_i·sinh g/(λ_i·g), Z_21 = "
                "λ_i·g·sinh g/d_i"
            ),
            "g = d_i·(i·ω·ρ_i·c_i/λ_i)^0.5, ω = 2·π/P",
            "ν·e^(i·ω·ξ) = Z_11 + α_i·Z_12 + (Z_21 + α_i·Z_22)/α_e, Z = product of the layers",
            "D = Σ R_i·S_i, S_i = (ω·λ_i·ρ_i·c_i)^0.5",
            "K = 1/(1/α_i + Σ R_i + 1/α_e)",
            "t_max = t_i + K/α_i·(t_m − t_i) + Θ_i",
        ),
        assumptions=(
            (
                "Heat flows straight through even layers, and the outdoor temperature follows one sine wave over the "
                "day."
            ),
            "The indoor air stays at one temperature.",
        ),
        limitations=(
            (
                "The code asks for a program for periodic heat flow with hourly values; this is its exact solution "
                "for a sine wave, close to it when the hourly curve is near a sine. A west wall in the sun is not."
            ),
            "Thermal bridges and moving air in a ventilated gap are not included.",
        ),
        sources=(
            GB_SWING,
            MATRIX,
        ),
        related=(
            "mechanical/H-7001",
            "mechanical/H-7005",
            "mechanical/H-7006",
            "mechanical/H-7101",
        ),
        formula=_formula,
    )
)

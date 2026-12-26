"""Shared inputs, relations and checks of the insulation calculations to GB 50264-2013.

Lengths are inputs in mm and metres in the relations; heat that flows in, to a cold body, counts as negative, as in
the code.
"""

from __future__ import annotations

import math

from calcbasis import CalcError, Param, Source

from ._common import coefficient, dew_point, fraction, positive, saturation_pressure, scope_error, temperature

FIXED_COEFFICIENT = 8.141  # W/(m²·K), clauses 5.8.4-2 and 5.9.4-1
STEP = 10.0  # mm, clause 6.2.3


def gb50264(section: str, note: str) -> Source:
    return Source(
        title="GB 50264-2013 Design code for insulation engineering of industrial equipment and pipe "
        "(工业设备及管道绝热工程设计规范)",
        publisher="Ministry of Housing and Urban-Rural Development of the People's Republic of China",
        year=2013,
        license_status="method_cited",
        section=section,
        url="https://gf.cabr-fire.com/article-11118.htm",
        note=note,
    )


BODY = Param(
    "body",
    "pipe: pipes and round equipment, with their curvature; flat: flat walls and ducts.",
    kind="choice",
    choices=("pipe", "flat"),
)
PIPE = positive(
    "pipe_diameter", "Outer diameter of the pipe or vessel under the insulation.", "mm", "D_0", required=False
)
MEDIUM = temperature(
    "medium_temperature",
    "Temperature of the outer face of the pipe or equipment; without a lining that of the medium.",
    "T_0",
)
AIR = temperature("ambient_temperature", "Temperature of the air around it.", "T_a")
LAMBDA = positive("conductivity", "Thermal conductivity of the insulation at its mean temperature.", "W/(m*K)", "λ")
LAMBDA_1 = positive(
    "inner_conductivity", "Thermal conductivity of the inner layer at its mean temperature.", "W/(m*K)", "λ_1"
)
LAMBDA_2 = positive(
    "outer_conductivity", "Thermal conductivity of the outer layer at its mean temperature.", "W/(m*K)", "λ_2"
)
SURFACE = coefficient("surface_coefficient", "Surface coefficient outside, for example from mechanical/H-5013.", "α_s")
SURFACE_FIXED = coefficient(
    "surface_coefficient",
    "Surface coefficient outside.",
    "α_s",
    default=FIXED_COEFFICIENT,
    default_reason="value that the code sets for this check",
)
CORRECTION = Param(
    "correction",
    "Correction K of the thickness of cold insulation, from mechanical/H-5015; 1 for hot insulation.",
    unit="1",
    symbol="K",
    hard_min=1.0,
    hard_max=1.4,
    default=1.0,
    default_reason="hot insulation",
)
CORRECTION_COLD = Param(
    "correction",
    "Correction K for the ageing and the moisture of cold insulation: 1.1 to 1.2 for foam glass, 1.2 to 1.35 for "
    "polyisocyanurate, 1.2 to 1.4 for the other foams of the code.",
    unit="1",
    symbol="K",
    hard_min=1.0,
    hard_max=1.4,
)
INTERFACE = temperature("interface_temperature", "Temperature chosen between the two layers.", "T_1")
OUTER_LIMIT = temperature(
    "outer_material_limit",
    "Recommended service temperature of the outer material: its upper value on a hot body, its lower one on a cold body.",
    "T_2",
    required=False,
)
DEW = temperature(
    "dew_point", "Dew point of the air; left out, it follows from the relative humidity.", "T_d", required=False
)
HUMIDITY = fraction("relative_humidity", "Relative humidity of the air in the warmest month.", "φ", required=False)


def missing(calc_id: str, text: str, hint: str) -> CalcError:
    return CalcError("missing_input", f"{calc_id}: {text}", hint=hint)


def bare_diameter(calc_id: str, v) -> float | None:
    """Diameter in m, or None for a flat wall."""
    if v["body"] == "flat":
        return None
    if v["pipe_diameter"] is None:
        raise missing(calc_id, "a pipe needs pipe_diameter.", "Give the outer diameter under the insulation.")
    return v["pipe_diameter"] / 1000.0


def difference(calc_id: str, v) -> float:
    apart = v["medium_temperature"] - v["ambient_temperature"]
    if apart == 0.0:
        raise scope_error(calc_id, "medium and air have the same temperature.", "Check the temperatures.")
    return apart


def dew(calc_id: str, v) -> float:
    """Dew point in °C, given or from the relative humidity."""
    if v["dew_point"] is not None:
        if v["dew_point"] > v["ambient_temperature"]:
            raise scope_error(calc_id, "the dew point lies above the temperature of the air.", "Check both.")
        return v["dew_point"]
    if v["relative_humidity"] is None:
        raise missing(calc_id, "the dew point is not known.", "Give dew_point or relative_humidity.")
    return dew_point(calc_id, v["relative_humidity"] * saturation_pressure(calc_id, v["ambient_temperature"]))


def outer_diameter(inner: float, length: float) -> float:
    """D in m with D·ln(D/inner) = length; not smaller than inner."""
    if length <= 0.0:
        return inner
    # Newton's method on y = ln(D/inner), y·e^y = length/inner, from above
    target = length / inner
    y = math.log1p(target)
    for _ in range(60):
        step = (y - target * math.exp(-y)) / (1.0 + y)
        y -= step
        if abs(step) < 1e-15 * y:
            break
    return inner * math.exp(y)


def outer_diameter_line(inner: float, value: float, critical: float) -> float:
    """D in m with ln(D/inner) + critical/D = value where more insulation helps; inner if the bare pipe is enough."""

    def total(y):
        return y + critical / inner * math.exp(-y)

    if total(0.0) >= value:
        return inner
    low = max(math.log(critical / inner), 0.0)
    high = min(max(value, low), 700.0)
    for _ in range(200):
        middle = (low + high) / 2.0
        low, high = (middle, high) if total(middle) < value else (low, middle)
    return inner * math.exp(high)


def rounded(thickness: float) -> float:
    """Next step of 10 mm, clause 6.2.3; thickness in mm."""
    return STEP * math.ceil(round(thickness / STEP, 6))


def resistance(inner: float | None, layers: list[tuple[float, float]], surface: float) -> tuple[list[float], float]:
    """Resistances in m²·K/W per outer area of the layers (thickness in m, conductivity), and the outer diameter in m."""
    if inner is None:
        return [d / k for d, k in layers] + [1.0 / surface], 0.0
    diameters = [inner]
    for d, _ in layers:
        diameters.append(diameters[-1] + 2.0 * d)
    outer = diameters[-1]
    parts = [
        outer / 2.0 * math.log(b / a) / k for a, b, (_, k) in zip(diameters[:-1], diameters[1:], layers, strict=True)
    ]
    return parts + [1.0 / surface], outer


def performance(v, inner: float | None, layers: list[tuple[float, float]], surface: float) -> dict[str, float]:
    """What layers (thickness in mm, conductivity) give: flux per outer area, flow per length, temperatures."""
    parts, outer = resistance(inner, [(d / 1000.0, k) for d, k in layers], surface)
    flux = (v["medium_temperature"] - v["ambient_temperature"]) / sum(parts)
    out = {"flux": flux, "surface": v["ambient_temperature"] + flux / surface}
    if inner is not None:
        out["line"] = math.pi * outer * flux
        out["outer"] = outer * 1000.0
    if len(layers) == 2:
        out["interface"] = v["medium_temperature"] - flux * parts[0]
    return out


def still_convection(diameter: float, surface: float, air: float) -> float:
    """Equation 5.8.4-2, still air; diameter in m, temperatures in °C."""
    return 26.4 / math.sqrt(297.0 + 0.5 * (surface + air)) * ((surface - air) / diameter) ** 0.25


def wind_convection(diameter: float, wind: float) -> float:
    """Equations 5.8.4-3 and 5.8.4-4, wind in m/s and diameter in m."""
    if wind * diameter <= 0.8:
        return 0.08 / diameter + 4.2 * wind**0.618 / diameter**0.382
    return 4.53 * wind**0.805 / diameter**0.195


def warn_hot_surface(ctx, surface: float, air: float) -> None:
    """Clause 5.1.1: 50 °C up to 25 °C of the air, 25 K above warmer air."""
    limit = 50.0 if air <= 25.0 else air + 25.0
    if surface > limit + 1e-9:
        ctx.warn("hot_surface", f"The surface is hotter than the {limit:.4g} °C that clause 5.1.1 allows.")


def check_interface(calc_id: str, ctx, v, interface: float) -> None:
    """Clause 5.6.3: 0.9 of the recommended temperature of the outer material."""
    limit = v["outer_material_limit"]
    if limit is None:
        return
    hot = v["medium_temperature"] > v["ambient_temperature"]
    if (hot and limit <= 0.0) or (not hot and limit > 0.0):
        raise scope_error(
            calc_id,
            "outer_material_limit has the wrong sign for this service.",
            "Give the upper limit on a hot body and the lower limit, at or below 0 °C, on a cold body.",
        )
    if interface > 0.9 * limit + 1e-9 if hot else interface < 0.9 * limit - 1e-9:
        ctx.warn(
            "interface",
            f"The interface at {interface:.4g} °C lies beyond 0.9 of the limit of the outer material: make the inner "
            "layer thicker.",
        )


def check_correction(calc_id: str, v) -> float:
    if v["correction"] != 1.0 and v["medium_temperature"] > v["ambient_temperature"]:
        raise scope_error(calc_id, "the correction K belongs to cold insulation only.", "Leave correction out.")
    return v["correction"]


def flux_and_line(calc_id: str, v) -> tuple[float | None, float | None]:
    if (v["flux_limit"] is None) == (v["line_limit"] is None):
        raise missing(calc_id, "give flux_limit or line_limit.", "Give one of the two.")
    if v["line_limit"] is not None and v["body"] == "flat":
        raise scope_error(calc_id, "a flat wall has no loss per length.", "Give flux_limit.")
    return v["flux_limit"], v["line_limit"]


FLUX_LIMIT = positive(
    "flux_limit",
    "Largest permitted heat flow per outer area of the insulation, without sign: annex B of the code for hot, "
    "mechanical/H-5011 for cold insulation.",
    "W/m**2",
    "Q_m",
    required=False,
)
LINE_LIMIT = positive(
    "line_limit",
    "Largest permitted heat flow per length of pipe, without sign, instead of flux_limit.",
    "W/m",
    "q_m",
    required=False,
)

ECONOMIC_INPUTS = (
    LAMBDA,
    SURFACE,
    positive("energy_price", "Price of the heat or of the cold, in any currency.", "1/GJ", "P_E"),
    positive("insulation_price", "Price of the finished insulation per volume, in the same currency.", "1/m**3", "P_T"),
    Param(
        "operating_hours",
        "Hours of operation in a year.",
        unit="h",
        symbol="t",
        hard_min=0.0,
        hard_min_exclusive=True,
        hard_max=8784.0,
        default=8000.0,
        default_reason="clause 5.8.8 for plants that run all year",
    ),
    fraction("interest_rate", "Interest per year.", "i"),
    Param("years", "Years over which the insulation is paid off.", unit="1", symbol="n", hard_min=1.0, hard_max=100.0),
    positive(
        "flux_limit",
        "Largest permitted heat flow per outer area, annex B of the code; left out, it is not checked.",
        "W/m**2",
        "Q_m",
        required=False,
    ),
    Param(
        "limit_share",
        "Share of flux_limit used for the thickness when the economic one loses too much.",
        unit="1",
        symbol="x_Q",
        hard_min=0.8,
        hard_max=0.9,
        default=0.9,
        default_reason="clause 5.1.1 notes ask for 80 to 90 %",
    ),
)


def economic(calc_id: str, v, ctx, inner: float | None) -> dict[str, float]:
    """Clauses 5.3.2 and 5.1.1; inner is the bare diameter in m, or None when flat."""
    apart = abs(difference(calc_id, v))
    k, surface, rate, years = v["conductivity"], v["surface_coefficient"], v["interest_rate"], v["years"]
    share = rate / -math.expm1(-years * math.log1p(rate)) if rate > 0.0 else 1.0 / years
    root = math.sqrt(v["energy_price"] * k * v["operating_hours"] * apart / (v["insulation_price"] * share))

    def needed(length):
        """From D·ln(D/D_0) in m, thickness in mm."""
        if inner is None:
            return max(length / 2.0, 0.0) * 1000.0
        return (outer_diameter(inner, length) - inner) / 2.0 * 1000.0

    economic_thickness = needed(3.795e-3 * root - 2.0 * k / surface)
    if economic_thickness == 0.0:
        ctx.warn("not_worthwhile", "At these prices insulation does not pay: the economic thickness is 0.")
    out = {"annual_share": share, "economic_thickness": economic_thickness}
    design, limit = economic_thickness, v["flux_limit"]
    if limit is not None:
        lost = abs(performance(v, inner, [(economic_thickness, k)], surface)["flux"])
        if lost > limit * (1.0 + 1e-9):
            design = needed(2.0 * k * (apart / (v["limit_share"] * limit) - 1.0 / surface))
            out["limit_thickness"] = design
            ctx.warn("limit_governs", "The economic thickness loses more than flux_limit, which sets the thickness.")
    chosen = rounded(design)
    result = performance(v, inner, [(chosen, k)], surface)
    if v["medium_temperature"] > v["ambient_temperature"]:
        warn_hot_surface(ctx, result["surface"], v["ambient_temperature"])
    thick = chosen / 1000.0
    volume = thick if inner is None else math.pi * thick * (inner + thick)
    flow = result["flux"] if inner is None else result["line"]
    return out | {
        "thickness": design,
        "rounded_thickness": chosen,
        "heat_flux": result["flux"],
        "surface_temperature": result["surface"],
        "energy_cost": abs(flow) * v["operating_hours"] * 3.6e-6 * v["energy_price"],
        "capital_cost": volume * v["insulation_price"] * share,
        **({} if inner is None else {"line_loss": flow}),
    }

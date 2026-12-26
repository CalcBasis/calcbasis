"""mechanical/H-8006 — conductivity of a refractory between two face temperatures."""

from __future__ import annotations

from dataclasses import dataclass

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import positive, scope_error, temperature

CALC_ID = "mechanical/H-8006"

CASTABLES = Source(
    title="Engineering Development of Coal-Fired High Performance Power Systems, Phase II and III, quarterly report",
    publisher="United Technologies Research Center for the U.S. Department of Energy, DE-AC22-95PC95144",
    year=1996,
    license_status="method_cited",
    section="Report for October to December 1996, exhibit 2.2-15",
    url="https://www.osti.gov/servlets/purl/505144",
    note="Read for the density, the conductivity and the usual operating temperature of the five castables.",
)
FUSED_CAST = Source(
    title="Engineering Development of Coal-Fired High Performance Power Systems, Phase II and III, quarterly report",
    publisher="United Technologies Research Center for the U.S. Department of Energy, DE-AC22-95PC95144",
    year=1996,
    license_status="method_cited",
    section="Report for the third quarter of 1996, exhibits 2.2-27 and 2.2-28",
    note="Read for the conductivity of the six fused cast bricks, measured in a calorimeter to ASTM C 202.",
)

BTU_INCH = 0.1442279  # W/(m·K) in one Btu·in/(h·ft²·°F)
POUND_PER_CUBIC_FOOT = 16.01846  # kg/m³


@dataclass(frozen=True)
class Refractory:
    density: float  # kg/m³
    points: tuple[tuple[float, float], ...]  # °F and W/(m·K)
    usual: float | None = None  # usual mean operating temperature, °F


def _castable(density: float, usual: float, *points: tuple[float, float]) -> Refractory:
    return Refractory(density * POUND_PER_CUBIC_FOOT, tuple((t, k * BTU_INCH) for t, k in points), usual)


def _brick(density: float, first: float, *values: float) -> Refractory:
    return Refractory(density * 1000.0, tuple((first + 200.0 * i, k) for i, k in enumerate(values)))


MATERIALS = {
    "plicast_cement_free_96": _castable(186.0, 2500.0, (1000.0, 15.0), (1500.0, 14.2), (2000.0, 14.0)),
    "narco_cast_60": _castable(145.0, 1600.0, (1000.0, 5.6), (1500.0, 6.0), (2000.0, 6.5)),
    "plicast_lwi_28": _castable(80.0, 2200.0, (1000.0, 2.7), (1500.0, 3.0), (2000.0, 4.0)),
    "plicast_lwi_20": _castable(55.0, 1200.0, (1000.0, 1.3), (1500.0, 1.7)),
    "harbison_walker_26": _castable(66.0, 1500.0, (1000.0, 1.7), (1500.0, 1.9), (2000.0, 2.2)),
    "monofrax_m": _brick(3.40, 1800.0, 4.44, 4.87, 5.53, 6.57),
    "monofrax_l": _brick(3.46, 1800.0, 5.58, 5.70, 5.94, 6.19),
    "jargal_m": _brick(3.37, 1600.0, 4.45, 4.45, 4.59, 4.86),
    "monofrax_e": _brick(4.51, 1600.0, 4.13, 4.11, 3.87, 3.51),
    "monofrax_cs_3": _brick(3.69, 1600.0, 3.06, 2.77, 2.91, 2.92),
    "er_2161": _brick(3.92, 1600.0, 2.70, 2.68, 2.67, 2.62),
}
OWN = ("first_temperature", "first_conductivity", "second_temperature", "second_conductivity")


def _celsius(fahrenheit: float) -> float:
    return (fahrenheit - 32.0) / 1.8


def _at(points, t: float) -> float:
    if t <= points[0][0]:
        return points[0][1]
    for (t1, k1), (t2, k2) in zip(points, points[1:], strict=False):
        if t <= t2:
            return k1 + (k2 - k1) * (t - t1) / (t2 - t1)
    return points[-1][1]


def _integral(points, low: float, high: float) -> float:
    marks = [low, *(t for t, _ in points if low < t < high), high]
    return sum((_at(points, a) + _at(points, b)) / 2.0 * (b - a) for a, b in zip(marks, marks[1:], strict=False))


def _points(v):
    given = [name for name in OWN if v[name] is not None]
    if v["material"] != "own_values":
        if given:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: {given[0]} goes with own_values only.",
                hint="Choose own_values, or leave the two points out.",
            )
        data = MATERIALS[v["material"]]
        return tuple((_celsius(t), k) for t, k in data.points), data
    missing = [name for name in OWN if v[name] is None]
    if missing:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: {', '.join(missing)} missing for own_values.",
            hint="Give two points of the data sheet.",
        )
    t1, k1, t2, k2 = (v[name] for name in OWN)
    if not t2 > t1:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: second_temperature must lie above first_temperature.",
            hint="Give the colder point first.",
        )
    return ((t1, k1), (t2, k2)), None


def _formula(v, ctx):
    points, data = _points(v)
    hot, cold = v["hot_temperature"], v["cold_temperature"]
    if hot < cold:
        raise scope_error(CALC_ID, "The hot face is colder than the cold face.", "Swap the two temperatures.")
    middle, low, high = (hot + cold) / 2.0, points[0][0], points[-1][0]
    if not low - 1e-6 <= middle <= high + 1e-6:
        text = f"The mean temperature {middle:.0f} °C lies outside the data, {low:.0f} to {high:.0f} °C."
        raise scope_error(CALC_ID, text, "Use data of the maker for this temperature with own_values.")
    if cold < low - 1e-6 or hot > high + 1e-6:
        ctx.warn("beyond_data", "A face lies outside the measured range: the value at its end is kept there.")
    mean = _integral(points, cold, hot) / (hot - cold) if hot > cold else _at(points, hot)
    out = {
        "mean_conductivity": mean,
        "middle_conductivity": _at(points, middle),
        "hot_conductivity": _at(points, hot),
        "cold_conductivity": _at(points, cold),
        "data_from": low,
        "data_to": high,
    }
    if data is not None:
        out["density"] = data.density
        if data.usual is not None:
            out["usual_temperature"] = _celsius(data.usual)
            if middle > out["usual_temperature"] + 1e-6:
                ctx.warn("hot_use", "The mean temperature lies above the one this castable usually works at.")
    if v["thickness"] is not None:
        out["heat_flux"] = mean * (hot - cold) / (v["thickness"] / 1000.0)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Conductivity of refractories at high temperature, and its mean across a lining",
        version="1.0.0",
        summary=(
            "Thermal conductivity of five castables and six fused cast bricks between about 540 and 1320 °C, or of "
            "a refractory from two points of its data sheet: at both faces of a lining and as the mean between "
            "them, with the heat flux through a given thickness."
        ),
        keywords=(
            "refractory thermal conductivity",
            "castable conductivity temperature",
            "firebrick thermal conductivity",
            "fused cast alumina conductivity",
            "AZS brick conductivity",
            "temperature dependent conductivity",
            "mean conductivity lining",
            "耐火材料导热系数",
            "浇注料 导热系数",
            "电熔砖 导热系数",
            "耐火砖 高温 导热系数",
            "平均导热系数 炉衬",
        ),
        inputs=(
            Param(
                "material",
                "Castable or fused cast brick by its trade name in the source, or own_values for two points.",
                kind="choice",
                choices=(*MATERIALS, "own_values"),
            ),
            temperature("hot_temperature", "Temperature of the hot face of the layer.", "t_1"),
            temperature("cold_temperature", "Temperature of the cold face of the layer.", "t_2"),
            positive("thickness", "Thickness of the layer, for the heat flux.", "mm", "s", required=False),
            temperature("first_temperature", "Own values: temperature of the colder point.", "t_a", required=False),
            positive("first_conductivity", "Own values: conductivity there.", "W/(m*K)", "k_a", required=False),
            temperature("second_temperature", "Own values: temperature of the hotter point.", "t_b", required=False),
            positive("second_conductivity", "Own values: conductivity there.", "W/(m*K)", "k_b", required=False),
        ),
        outputs=(
            Output("mean_conductivity", "Mean over the layer, for the heat flow through it.", "W/(m*K)", "k_m"),
            Output("middle_conductivity", "Value at the mean of the two temperatures.", "W/(m*K)", "k_c"),
            Output("hot_conductivity", "Value at the hot face.", "W/(m*K)", "k_1"),
            Output("cold_conductivity", "Value at the cold face.", "W/(m*K)", "k_2"),
            Output("heat_flux", "Heat flux through the thickness.", "W/m**2", "q"),
            Output("density", "Density of the material.", "kg/m**3", "ρ"),
            Output("usual_temperature", "Usual mean operating temperature of the castable.", "degC", "t_u"),
            Output("data_from", "Lowest temperature of the data.", "degC", "t_low"),
            Output("data_to", "Highest temperature of the data.", "degC", "t_high"),
        ),
        formulas=(
            "k(t) = k_i + (k_j − k_i)·(t − t_i)/(t_j − t_i) between two measured points, the end value beyond them",
            "k_m = [1/(t_1 − t_2)]·∫ k(t) dt from t_2 to t_1",
            "k_c = k((t_1 + t_2)/2)",
            "q = k_m·(t_1 − t_2)/s",
        ),
        assumptions=(
            "Heat flows straight through a flat layer in a steady state.",
            "The conductivity changes along a straight line between two measured points.",
        ),
        limitations=(
            "The values are those of single products in 1996: ask the maker for the present data of the same grade.",
            "A lining that has been dried badly, or that slag or gas has soaked, conducts differently.",
            "In hydrogen the pores of a castable conduct better, and the values for air are too low.",
            "Own values are not checked against the kind of material.",
        ),
        sources=(CASTABLES, FUSED_CAST),
        related=(
            "mechanical/H-1005",
            "mechanical/H-8001",
            "mechanical/H-8003",
            "mechanical/H-8007",
        ),
        formula=_formula,
    )
)

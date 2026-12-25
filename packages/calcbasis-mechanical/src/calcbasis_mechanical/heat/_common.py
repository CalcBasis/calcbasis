"""Shared inputs, sources and relations of the heat transfer and insulation calculations.

Units inside the formulas: temperatures in °C, lengths in mm as declared and in m in the relations, conductivities
in W/(m·K), surface coefficients in W/(m²·K), vapour pressures in Pa.
"""

from __future__ import annotations

import math

from calcbasis import CalcError, Param, Source

from ..unitops._common import vapor_pressure

T_LOW, T_HIGH = -273.15, 3000.0
MAX_LAYERS = 8


def _ahtt(section: str, note: str) -> Source:
    return Source(
        title="A Heat Transfer Textbook, 6th edition",
        publisher="J. H. Lienhard IV and J. H. Lienhard V, Phlogiston Press",
        year=2024,
        license_status="method_cited",
        section=section,
        url="https://ahtt.mit.edu/wp-content/uploads/2024/04/AHTTv600.pdf",
        note=note,
    )


AHTT_RESISTANCE = _ahtt(
    "Sections 2.3 and 2.4, equations 2.20 to 2.36, examples 2.9 to 2.11",
    "Read for the resistances of slab, cylinder, surface and contact in series and in parallel; the numbers of the "
    "examples are used as verification cases.",
)
AHTT_SOURCE_SLAB = _ahtt(
    "Examples 2.1, 4.6 and 4.7, equations 2.15 and 4.19 to 4.26",
    "Read for the slab with a uniform heat source and different cooling on its two sides.",
)
AHTT_FIN = _ahtt(
    "Section 4.5, equations 4.30 to 4.58, example 4.8",
    "Read for the straight fin with an insulated, a convective and an infinitely distant tip, for its efficiency, "
    "effectiveness and resistance; the numbers of the example are used as verification cases.",
)
AHTT_FIN_ARRAY = _ahtt(
    "Section 4.5, equation 4.58, examples 4.10 and 4.11",
    "Read for a surface with fins and bare parts in parallel, with the wall and the inner side in series; the numbers "
    "of the examples are used as verification cases.",
)


def gb50176(section: str, note: str) -> Source:
    return Source(
        title="GB 50176-2016 Code for thermal design of civil building (民用建筑热工设计规范)",
        publisher="Ministry of Housing and Urban-Rural Development of the People's Republic of China",
        year=2016,
        license_status="method_cited",
        section=section,
        url="https://zh.wikisource.org/wiki/GB_50176-2016_民用建筑热工设计规范",
        note=note,
    )


GB55016 = Source(
    title="GB 55016-2021 General code for building environment (建筑环境通用规范)",
    publisher="Ministry of Housing and Urban-Rural Development of the People's Republic of China",
    year=2021,
    license_status="method_cited",
    section="Clauses 4.2.2 and 4.4.1 to 4.4.3",
    url="https://www.yuanlin8.com/guifan/jianzhu/7e5edeb97b.html",
    note="Read in summary: it takes the place of the mandatory clauses 4.2.11, 6.1.1, 6.2.1 and 7.1.2 of GB 50176-2016, "
    "keeps the limits used here, and sets 60 % relative humidity for the check of surface condensation.",
)


def own(title: str, note: str) -> Source:
    return Source(title=title, publisher="CalcBasis", license_status="own_derivation", note=note)


FOURIER = own(
    "Steady conduction from Fourier's law",
    "Derived from Fourier's law and the balance of energy; no empirical constant is used.",
)


def positive(name: str, description: str, unit: str, symbol: str, **kwargs) -> Param:
    return Param(name, description, unit=unit, symbol=symbol, hard_min=0.0, hard_min_exclusive=True, **kwargs)


def temperature(name: str, description: str, symbol: str, **kwargs) -> Param:
    return Param(name, description, unit="degC", symbol=symbol, hard_min=T_LOW, hard_max=T_HIGH, **kwargs)


def fraction(name: str, description: str, symbol: str, **kwargs) -> Param:
    return Param(name, description, unit="1", symbol=symbol, hard_min=0.0, hard_max=1.0, **kwargs)


def coefficient(name: str, description: str, symbol: str, **kwargs) -> Param:
    return positive(name, description, "W/(m**2*K)", symbol, **kwargs)


def layer_table(description: str, *more: Param, max_rows: int = MAX_LAYERS) -> Param:
    """Layers of a wall, each with a thickness and a conductivity."""
    return Param(
        "layers",
        description,
        kind="table",
        fields=(
            positive("thickness", "Thickness of the layer.", "mm", "d_i"),
            positive("conductivity", "Thermal conductivity of the layer.", "W/(m*K)", "k_i"),
            *more,
        ),
        min_rows=1,
        max_rows=max_rows,
    )


CONTACT = Param(
    "contact_resistance",
    "Thermal resistance of the contact to the next layer, per area.",
    unit="m**2*K/W",
    symbol="r_i",
    hard_min=0.0,
    default=0.0,
    default_reason="layers that touch without a gap",
)


def scope_error(calc_id: str, text: str, hint: str) -> CalcError:
    return CalcError("out_of_scope", f"{calc_id}: {text} No result is returned.", hint=hint)


def chain(first: float, last: float, resistances: list[float]) -> tuple[float, list[float]]:
    """Heat flow through resistances in series and the temperature behind each of them."""
    flow = (first - last) / sum(resistances)
    temperatures, t = [], first
    for r in resistances:
        t -= flow * r
        temperatures.append(t)
    return flow, temperatures


def saturation_pressure(calc_id: str, t: float) -> float:
    """Saturation pressure of water vapour in Pa, over ice below 0 °C."""
    if not -60.0 <= t <= 100.0:
        raise scope_error(calc_id, f"{t:.4g} °C lies outside -60 to 100 °C.", "Check the temperatures.")
    return 1000.0 * vapor_pressure(t)


def dew_point(calc_id: str, pressure: float) -> float:
    """Temperature in °C at which this vapour pressure in Pa saturates."""
    low, high = -60.0, 100.0
    if not saturation_pressure(calc_id, low) <= pressure <= saturation_pressure(calc_id, high):
        raise scope_error(calc_id, "the dew point lies outside -60 to 100 °C.", "Check the relative humidity.")
    for _ in range(100):
        middle = (low + high) / 2.0
        if saturation_pressure(calc_id, middle) < pressure:
            low = middle
        else:
            high = middle
    return (low + high) / 2.0


def fin_parameter(h: float, perimeter: float, k: float, area: float) -> float:
    """m of a fin of constant section, 1/m."""
    return math.sqrt(h * perimeter / (k * area))


def two_limits(calc_id: str, v) -> tuple[float, float, list[float]]:
    """Resistance with separate paths, with isothermal planes, and that of each path, films included."""
    shares = [1.0 - v["share_b"] - v["share_c"], v["share_b"], v["share_c"]]
    if shares[0] <= 0.0:
        raise scope_error(
            calc_id, "paths B and C leave no area for path A.", "Their shares must add up to less than 1."
        )
    if shares[2] == 0.0 and any(row["conductivity_c"] > 0.0 for row in v["layers"]):
        raise CalcError(
            "missing_input",
            f"{calc_id}: a conductivity of path C is given without share_c.",
            hint="Give the share of the area that path C takes.",
        )
    films = v["film_1"] + v["film_2"]
    paths, planes = [films] * 3, films
    for row in v["layers"]:
        d, ka = row["thickness"] / 1000.0, row["conductivity"]
        ks = [ka, row["conductivity_b"] or ka, row["conductivity_c"] or ka]
        paths = [r + d / k for r, k in zip(paths, ks, strict=True)]
        planes += d / sum(f * k for f, k in zip(shares, ks, strict=True))
    upper = 1.0 / sum(f / r for f, r in zip(shares, paths, strict=True))
    return upper, planes, paths


SECTION_PARAMS = (
    Param(
        "section",
        "Cross section: a plate wetted on both faces, a round pin, or any other given by its area and perimeter.",
        kind="choice",
        choices=("plate", "pin", "other"),
    ),
    positive("thickness", "Thickness of the plate.", "mm", "d", required=False),
    positive("width", "Width of the plate along its root.", "mm", "b", required=False),
    positive("diameter", "Diameter of the pin.", "mm", "D", required=False),
    positive("section_area", "Area of another cross section.", "mm**2", "A_s", required=False),
    positive("section_perimeter", "Wetted perimeter of another cross section.", "mm", "P_s", required=False),
)
SECTION_FORMULA = "A_c = d·b, P = 2·(d + b) (plate), A_c = π·D²/4, P = π·D (pin), A_c = A_s, P = P_s (other)"


def fin_section(calc_id: str, v) -> tuple[float, float]:
    """Area in m² and wetted perimeter in m of the cross section."""
    needs = {"plate": ("thickness", "width"), "pin": ("diameter",), "other": ("section_area", "section_perimeter")}
    names = needs[v["section"]]
    missing = [n for n in names if v[n] is None]
    if missing:
        raise CalcError(
            "missing_input",
            f"{calc_id}: section {v['section']} needs {' and '.join(names)}.",
            hint="Give all of them, or choose another section.",
        )
    if v["section"] == "plate":
        d, b = v["thickness"] / 1000.0, v["width"] / 1000.0
        return d * b, 2.0 * (d + b)
    if v["section"] == "pin":
        d = v["diameter"] / 1000.0
        return math.pi / 4.0 * d**2, math.pi * d
    area, perimeter = v["section_area"] * 1e-6, v["section_perimeter"] / 1000.0
    if perimeter**2 < 4.0 * math.pi * area * (1.0 - 1e-9):
        raise scope_error(
            calc_id,
            "the perimeter is smaller than that of a circle of this area.",
            "Give the perimeter in contact with the fluid; for a partly insulated section use a plate or a pin.",
        )
    return area, perimeter


def check_thin(ctx, h: float, area: float, perimeter: float, k: float) -> float:
    """Biot number across the fin; the temperature must be even over the section."""
    biot = h * area / perimeter / k
    if biot > 0.1:
        ctx.warn("thick_fin", "The temperature is not even across the section: the fin theory is too favourable.")
    return biot


def vapor_profile(calc_id: str, v) -> dict:
    """Vapour resistances of the layers and (temperature, vapour pressure, saturation pressure) behind each."""
    rows = v["layers"]
    heat = [r["thickness"] / 1000.0 / r["conductivity"] for r in rows]
    each = [r["thickness"] / 1000.0 / r["permeability"] for r in rows]
    t_in, t_out = v["indoor_temperature"], v["outdoor_temperature"]
    inside = v["indoor_humidity"] * saturation_pressure(calc_id, t_in)
    outside = v["outdoor_humidity"] * saturation_pressure(calc_id, t_out)
    whole, total = v["inner_film"] + sum(heat) + v["outer_film"], sum(each)
    passed, crossed, interfaces = v["inner_film"], 0.0, []
    for r, h in zip(heat, each, strict=True):
        passed += r
        crossed += h
        t = t_in - (t_in - t_out) * passed / whole
        interfaces.append((t, inside - (inside - outside) * crossed / total, saturation_pressure(calc_id, t)))
    return {"inside": inside, "outside": outside, "total": total, "each": each, "interfaces": interfaces}


PCM_HANDBOOK = Source(
    title="NASA TP-1074, A Design Handbook for Phase Change Thermal Control and Energy Storage Devices",
    publisher="W. R. Humphries and E. I. Griggs, NASA Marshall Space Flight Center",
    year=1977,
    license_status="method_cited",
    url="https://ntrs.nasa.gov/api/citations/19780007491/downloads/19780007491.pdf",
    note="Read for the properties that size a store of phase change material and for the use of fins, honeycomb and "
    "other metal fillers; its computed charts of the melting of finned packages are not used.",
)

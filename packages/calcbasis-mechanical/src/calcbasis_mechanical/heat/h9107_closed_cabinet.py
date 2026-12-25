"""mechanical/H-9107 — closed cabinet that cools through its walls."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import own, positive, scope_error, temperature
from ._convection import AHTT_NATURAL, US_ATMOSPHERE, need_range
from ._heatsink import roof_film, upright_film
from ._radiation import AHTT_ENCLOSURE, SIGMA, emissivity

CALC_ID = "mechanical/H-9107"


WALLS = own(
    "Heat balance of a closed cabinet",
    "Derived from the balance of heat at each surface; the sun reaches the inside only through the warm wall.",
)


def _formula(v, ctx):
    height, width, depth, pressure = v["height"], v["width"], v["depth"], v["pressure"] * 1000.0
    need_range(CALC_ID, "the ambient temperature in °C", v["ambient_temperature"], -60.0, 80.0)
    need_range(CALC_ID, "the pressure in kPa", v["pressure"], 20.0, 200.0)
    if v["heat"] + v["sun_heat"] <= 0.0:
        raise scope_error(CALC_ID, "neither heat nor sun is given.", "Give the heat set free inside.")
    outside, given = v["ambient_temperature"] + 273.15, v["inner_coefficient"]
    walls = (1.0 + v["back_free"]) * width * height + 2.0 * v["sides_free"] * depth * height
    top = width * depth
    size, sun = top / (2.0 * (width + depth)), v["sun_heat"] / (walls + top)

    def free(kind, hot, cold):
        """Heat flux of natural convection from hot to cold, with its sign."""
        rise = abs(hot - cold)
        film, length = (roof_film, size) if kind == "roof" else (upright_film, height)
        return film(rise, (hot + cold) / 2.0, pressure, length) * (hot - cold)

    def surface(kind, inside):
        """Temperature of a surface and the heat flux into it from the air inside."""

        def entering(t):
            return given * (inside - t) if given is not None else free(kind, inside, t)

        low, high = min(inside, outside) - 1.0, max(inside, outside) + 200.0
        for _ in range(60):
            t = (low + high) / 2.0
            leaving = free(kind, t, outside) + v["emissivity"] * SIGMA * (t**4 - outside**4)
            low, high = (t, high) if entering(t) + sun > leaving else (low, t)
        return t, entering(t)

    def total(inside):
        wall, side = surface("wall", inside)
        roof, up = surface("roof", inside)
        return side * walls + up * top, wall, roof, up * top

    low, high = outside, outside + 150.0
    if total(high)[0] < v["heat"]:
        raise scope_error(CALC_ID, "the inside would be more than 150 K above the outside.", "Ventilate or cool it.")
    for _ in range(60):
        inside = (low + high) / 2.0
        low, high = (inside, high) if total(inside)[0] < v["heat"] else (low, inside)
    _, wall, roof, up = total(inside)
    rise = inside - outside
    out = {
        "inside": inside - 273.15,
        "inside_rise": rise,
        "area": walls + top,
        "wall": wall - 273.15,
        "roof": roof - 273.15,
    }
    if v["heat"] > 0.0 and rise > 0.0:
        out |= {"transmittance": v["heat"] / ((walls + top) * rise), "roof_share": up / v["heat"]}
    if v["permitted_temperature"] is not None:
        through = total(v["permitted_temperature"] + 273.15)[0]
        out |= {"wall_flow": through, "cooling_power": max(v["heat"] - through, 0.0)}
    if inside > 328.15:
        ctx.warn("hot_inside", "The air inside is above 55 °C: check the limits of the parts.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Closed cabinet: inside temperature and cooling power needed",
        version="1.0.0",
        summary=(
            "Air temperature inside a sealed electrical cabinet or enclosure that gives off its heat through "
            "walls and roof only, with sun if it stands outdoors, and the power of the cooling unit that keeps a "
            "permitted temperature."
        ),
        keywords=(
            "enclosure temperature rise",
            "sealed cabinet heat dissipation",
            "cabinet air conditioner sizing",
            "electrical enclosure cooling",
            "NEMA enclosure temperature rise",
            "outdoor cabinet solar load",
            "机柜温升计算",
            "密闭机箱散热",
            "电气柜空调选型",
            "配电箱温升",
            "户外机柜太阳辐射",
            "控制柜散热计算",
        ),
        inputs=(
            positive("height", "Height of the cabinet.", "m", "H"),
            positive("width", "Width of the cabinet.", "m", "B"),
            positive("depth", "Depth of the cabinet.", "m", "T"),
            Param(
                "back_free",
                "Share of the back that air reaches: 1 free-standing, 0 against a wall.",
                unit="1",
                symbol="x_b",
                hard_min=0.0,
                hard_max=1.0,
                default=1.0,
                default_reason="free-standing",
            ),
            Param(
                "sides_free",
                "Share of the two sides that air reaches: 0 in a row between other cabinets.",
                unit="1",
                symbol="x_s",
                hard_min=0.0,
                hard_max=1.0,
                default=1.0,
                default_reason="free-standing",
            ),
            Param("heat", "Heat set free inside.", unit="W", symbol="P", hard_min=0.0),
            temperature("ambient_temperature", "Temperature of the air outside.", "t_a"),
            emissivity("emissivity", "Emissivity of the outer surface: paint about 0.9, bare metal 0.1 to 0.3.", "ε"),
            Param(
                "sun_heat",
                "Sun taken up by the outer surface: absorptance times irradiance times sunlit area.",
                unit="W",
                symbol="Q_s",
                hard_min=0.0,
                default=0.0,
                default_reason="indoors or in the shade",
            ),
            positive(
                "inner_coefficient",
                "Coefficient inside when a fan stirs the air, in place of natural convection.",
                "W/(m**2*K)",
                "h_i",
                required=False,
            ),
            temperature(
                "permitted_temperature",
                "Highest air temperature allowed inside, for the cooling power.",
                "t_p",
                required=False,
            ),
            positive(
                "pressure",
                "Air pressure.",
                "kPa",
                "p",
                default=101.325,
                default_reason="standard atmosphere at sea level",
            ),
        ),
        outputs=(
            Output("inside", "Temperature of the air inside without cooling unit.", "degC", "t_i"),
            Output("inside_rise", "The same above the air outside.", "delta_degC", "Δt"),
            Output("area", "Surface that gives off heat.", "m**2", "A"),
            Output("wall", "Temperature of the walls.", "degC", "t_w"),
            Output("roof", "Temperature of the roof.", "degC", "t_r"),
            Output("transmittance", "Heat over area and temperature rise.", "W/(m**2*K)", "U"),
            Output("roof_share", "Share of the roof in the heat.", "1", "x_r"),
            Output(
                "wall_flow",
                "Heat that walls and roof let out at the permitted temperature; negative when it comes in.",
                "W",
                "Q_p",
            ),
            Output(
                "cooling_power", "Power the cooling unit has to take out to keep the permitted temperature.", "W", "Q_c"
            ),
        ),
        formulas=(
            "A = (1 + x_b)·B·H + 2·x_s·T·H + B·T",
            "P = Σ A_j·q_j, q_j = h_i·(t_i − t_j)",
            "q_j + Q_s/A = h_o·(t_j − t_a) + ε·σ·(T_j⁴ − T_a⁴)",
            "h_i, h_o: natural convection on an upright plate of height H, roof with size B·T/(2·(B + T))",
            "Q_c = P − Q_p, Q_p = Σ A_j·q_j at t_i = t_p",
        ),
        assumptions=(
            "Thin metal walls without insulation. The bottom gives off nothing.",
            "The air inside has one temperature; walls and roof one each. Sun is spread over the whole surface.",
            "Surroundings at the temperature of the air outside.",
        ),
        limitations=(
            "Radiation from hot parts to the walls inside is left out: the real rise is lower.",
            "The air is warmest at the top, often 5 K to 10 K above the mean in tall cabinets.",
            "Parts packed tightly keep air from the walls: then the rise is higher.",
            "For the design of assemblies the product standard has its own method with tested limits.",
        ),
        sources=(
            WALLS,
            AHTT_NATURAL,
            AHTT_ENCLOSURE,
            US_ATMOSPHERE,
        ),
        related=(
            "mechanical/H-9106",
            "mechanical/H-9104",
            "mechanical/H-3208",
            "mechanical/H-4003",
        ),
        formula=_formula,
    )
)

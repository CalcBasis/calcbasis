"""mechanical/H-9101 — plate fin heat sink in still air."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import AHTT_FIN, own, positive, scope_error, temperature
from ._convection import AHTT_NATURAL, GRAVITY, US_ATMOSPHERE, air, need_range
from ._heatsink import fin_efficiency, gap_of, upright_film
from ._radiation import AHTT_ENCLOSURE, SIGMA, emissivity

CALC_ID = "mechanical/H-9101"


PLATES = Source(
    title="Characteristics of forced and natural convection between vertical plates (thesis, chapter 2)",
    publisher="Middle East Technical University, Ankara",
    license_status="restricted_reference",
    section="Equations 2.9 and 2.10",
    url="https://open.metu.edu.tr/bitstream/handle/11511/23554/index.pdf",
    note="Read for the best gap of upright plates of one temperature after Bar-Cohen and Rohsenow, "
    "2.714 over the fourth root of the plate parameter, which the equation of the coefficient used here gives as well.",
)
PLATE_CHECK = Source(
    title="Numerical investigation of natural convection from inclined plate finned heat sinks (thesis)",
    publisher="Middle East Technical University, Ankara",
    license_status="restricted_reference",
    section="Tables 3.4 and 3.6 to 3.8",
    url="https://open.metu.edu.tr/bitstream/handle/11511/20975/index.pdf",
    note="Read for the best gap of real heat sinks in tests and simulations, to state how far the equation holds.",
)
CHANNEL_LIMITS = own(
    "Natural convection between upright plates",
    "The limit of narrow gaps, z/24, follows from the balance of buoyancy and friction in developed flow; that of wide "
    "gaps is the single plate. They are joined with the exponent 2.",
)


class _Sink:
    def __init__(self, v):
        self.length, self.height, self.thick = (
            v["length"] / 1000.0,
            v["fin_height"] / 1000.0,
            v["fin_thickness"] / 1000.0,
        )
        self.k, self.e, self.pressure = v["conductivity"], v["emissivity"], v["pressure"] * 1000.0
        self.outside = v["air_temperature"] + 273.15

    def flow(self, fins: int, gap: float, base: float) -> dict[str, float]:
        """Heat at a base temperature in K, with its parts."""
        rise, mean, length, height = base - self.outside, (base + self.outside) / 2.0, self.length, self.height
        gas = air(mean, self.pressure)
        z = GRAVITY / mean * rise * gap**4 * gas["prandtl"] / (gas["kinematic"] ** 2 * length)
        h = gas["conductivity"] / gap / math.sqrt(576.0 / z**2 + 2.87 / math.sqrt(z))
        outer = upright_film(rise, mean, self.pressure, length)
        eta = fin_efficiency(h, self.k, self.thick, height)
        inner = h * (fins - 1) * (2.0 * height * eta + gap) * length
        convection = rise * (inner + outer * (2.0 * height * eta + fins * self.thick) * length)
        opening = gap * (length + 2.0 * height)
        dark = 1.0 / (1.0 + opening / ((2.0 * height + gap) * length) * (1.0 / self.e - 1.0))
        faces = dark * (fins - 1) * opening + self.e * (2.0 * height + fins * self.thick) * length
        radiation = eta * SIGMA * (base**4 - self.outside**4) * faces
        return {"heat": convection + radiation, "h": h, "eta": eta, "radiation": radiation, "z": z}


def _formula(v, ctx):
    if (v["heat"] is None) == (v["base_temperature"] is None):
        raise CalcError("missing_input", f"{CALC_ID}: give heat or base_temperature.", hint="Give exactly one.")
    gap, sink, fins = gap_of(CALC_ID, v), _Sink(v), v["fins"]
    need_range(CALC_ID, "the air temperature in °C", v["air_temperature"], -50.0, 100.0)
    need_range(CALC_ID, "the pressure in kPa", v["pressure"], 20.0, 500.0)
    if v["heat"] is None:
        base = v["base_temperature"] + 273.15
        if not sink.outside < base <= 523.15:
            raise scope_error(CALC_ID, "the base has to lie above the air and at 250 °C or below.", "Check it.")
    else:
        low, high = sink.outside, 523.15
        if sink.flow(fins, gap, high)["heat"] < v["heat"]:
            raise scope_error(CALC_ID, "the base would be hotter than 250 °C.", "Use a larger sink or a fan.")
        for _ in range(100):
            base = (low + high) / 2.0
            low, high = (base, high) if sink.flow(fins, gap, base)["heat"] < v["heat"] else (low, base)
        base = high
    state = sink.flow(fins, gap, base)
    rise = base - sink.outside
    width, best, most = v["width"] / 1000.0, fins, state["heat"]
    for n in range(2, int(width / sink.thick) + 1):
        other = (width - n * sink.thick) / (n - 1)
        if other < 0.0005 or n > 500:
            break
        heat = sink.flow(n, other, base)["heat"]
        if heat > most:
            best, most = n, heat
    if base > 373.15:
        ctx.warn("hot_base", "The base is above 100 °C: check the limit of the parts and of touch.")
    if most > 1.15 * state["heat"]:
        ctx.warn("other_fins", "Another number of fins of the same size would give off over 15 % more heat.")
    return {
        "base": base - 273.15,
        "heat_flow": state["heat"],
        "resistance": rise / state["heat"],
        "fin_gap": gap * 1000.0,
        "channel_coefficient": state["h"],
        "fin_efficiency": state["eta"],
        "radiation_share": state["radiation"] / state["heat"],
        "best_gap": 2.714 * gap / state["z"] ** 0.25 * 1000.0,
        "best_fins": best,
        "best_resistance": rise / most,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Plate fin heat sink in still air: temperature, resistance and best fin gap",
        version="1.0.0",
        summary=(
            "Temperature and thermal resistance of a heat sink with upright plate fins that is cooled by natural "
            "convection and radiation, or the heat it gives off at a permitted temperature, with the number of "
            "fins that cools best."
        ),
        keywords=(
            "heat sink natural convection",
            "heat sink thermal resistance",
            "optimum fin spacing",
            "passive heat sink calculation",
            "plate fin heat sink",
            "finned heat sink temperature",
            "散热器自然对流",
            "散热片热阻",
            "最佳肋片间距",
            "自然冷却散热器",
            "型材散热器计算",
            "散热片温升",
        ),
        inputs=(
            positive("width", "Width of the base, across the fins.", "mm", "B"),
            positive("length", "Length of the fins, along the flow.", "mm", "L"),
            positive("fin_height", "Height of the fins above the base.", "mm", "H"),
            positive("fin_thickness", "Thickness of the fins.", "mm", "t"),
            Param("fins", "Number of fins.", unit="1", symbol="n", hard_min=2, hard_max=500, whole=True),
            positive("conductivity", "Conductivity of the fins.", "W/(m*K)", "k"),
            positive("heat", "Heat to give off.", "W", "P", required=False),
            temperature("base_temperature", "Temperature of the base, in place of the heat.", "t_b", required=False),
            temperature("air_temperature", "Temperature of the air and of the walls around.", "t_a"),
            emissivity(
                "emissivity",
                "Emissivity of the surface: anodized or painted about 0.8 to 0.9, bare aluminium 0.05 to 0.1.",
                "ε",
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
            Output("base", "Temperature of the base.", "degC", "t_s"),
            Output("heat_flow", "Heat given off.", "W", "Q"),
            Output("resistance", "Thermal resistance from the base to the air.", "K/W", "R"),
            Output("fin_gap", "Gap between the fins.", "mm", "s"),
            Output("channel_coefficient", "Coefficient of convection between the fins.", "W/(m**2*K)", "h"),
            Output("fin_efficiency", "Efficiency of the fins.", "1", "η"),
            Output("radiation_share", "Share of the radiation.", "1", "x_r"),
            Output("best_gap", "Gap of thin plates that gives the most heat for the width.", "mm", "s_b"),
            Output(
                "best_fins",
                "Number of fins of the same size that gives off the most heat at this base temperature.",
                "1",
                "n_b",
            ),
            Output("best_resistance", "Thermal resistance with that number.", "K/W", "R_b"),
        ),
        formulas=(
            "s = (B − n·t)/(n − 1), z = g·β·(T_s − T_a)·s⁴·Pr/(ν²·L)",
            "h·s/k_a = (576/z² + 2.87/z^0.5)^(−1/2)",
            "h_o on the outer fins and tips: upright plate of height L",
            "η = tanh(m·H)/(m·H), m = (2·h/(k·t))^0.5",
            "Q = Δt·[h·(n − 1)·(2·H·η + s)·L + h_o·(2·H·η + n·t)·L] + Q_r",
            (
                "Q_r = η·σ·(T_s⁴ − T_a⁴)·[ε_c·(n − 1)·s·(L + 2·H) + ε·(2·H + n·t)·L], ε_c = 1/[1 + (L + 2·H)·s/((2·H "
                "+ s)·L)·(1/ε − 1)]"
            ),
            "s_b = 2.714·s/z^(1/4), R = (T_s − T_a)/Q",
        ),
        assumptions=(
            (
                "The base is upright with the fins vertical, its back is insulated, and air reaches the lower edge "
                "freely."
            ),
            "The base has one temperature: add mechanical/H-1405 for a small source on it.",
            "The air has the properties at the mean of base and air temperature.",
        ),
        limitations=(
            (
                "Low fins draw air in from the front as well: tests with 5 mm to 25 mm high fins of 250 mm length "
                "found the best gap at about 11 mm, where the equation of thin plates gives 8 mm; the optimum is "
                "flat."
            ),
            "Fins that lie level, or a sink that lies with its base up or down, give off clearly less.",
            "Other hot parts close by take away the radiation.",
        ),
        sources=(
            PLATES,
            PLATE_CHECK,
            AHTT_NATURAL,
            AHTT_FIN,
            US_ATMOSPHERE,
            AHTT_ENCLOSURE,
        ),
        related=(
            "mechanical/H-9102",
            "mechanical/H-9104",
            "mechanical/H-1405",
            "mechanical/H-3208",
            "mechanical/H-1303",
        ),
        formula=_formula,
    )
)

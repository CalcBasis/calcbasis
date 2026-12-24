"""mechanical/M-1108 — properties of engineering plastics, with the change of length by heat and moisture."""

from __future__ import annotations

from typing import NamedTuple

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._strength import optional

CALC_ID = "mechanical/M-1108"


def sheet(name: str, url: str) -> Source:
    return Source(
        title=f"{name}, product data sheet",
        publisher="Mitsubishi Chemical Advanced Materials",
        license_status="method_cited",
        url=url,
        note="Read on 2026-12-23: ISO values of dry specimens at 23 °C.",
    )


SHEETS = (
    sheet("Ertacetal C (POM-C)", "https://www.mcam.com/mam/37337/GEP-Ertacetal%C2%AE%20C%20POM-C_en_US.pdf"),
    sheet("Ertacetal H (POM-H)", "https://www.mcam.com/mam/37348/GEP-Ertacetal%C2%AE%20H%20POM-H_en_US.pdf"),
    sheet("Ertalon 66 SA (PA 66)", "https://mcam.com/mam/51899/GEP-Ertalon%C2%AE%2066%20SA%20PA66_de_DE.pdf"),
    sheet("Ertalon 6 SA (PA 6)", "https://mcam.com/mam/51011/Bronymec-GEP-Ertalon%C2%AE%206%20SA%20PA6_en_US.pdf"),
    sheet("Ertalyte (PET)", "https://www.mcam.com/mam/54370/GEP-Ertalyte%E2%84%A2%20PET_en_US.pdf"),
    sheet("Ketron 1000 (PEEK)", "https://www.mcam.com/mam/54294/AEP-Ketron%E2%84%A2%201000%20PEEK_en_US.pdf"),
)
WET = Source(
    title="Ertalon 66 SA and Ertalon 6 SA, product data sheets of Quadrant (now Mitsubishi Chemical Advanced Materials)",
    publisher="Quadrant EPP, reprinted by Susheng",
    license_status="method_cited",
    url="https://sushengpolymer.com/media/pdf/1gZfZK_Quadrant-EPP-ERTALON-66-SA.pdf",
    note="Read on 2026-12-23: modulus, yield stress and moisture in balance with air of 23 °C and 50 % humidity. PA 6: "
    "https://sushengpolymer.com/media/pdf/IQX6Ag_Quadrant-EPP-ERTALON-6-SA.pdf",
)
SWELLING = Source(
    title="Swelling of a plastic by water that adds its own volume (own derivation)",
    license_status="own_derivation",
    note="1 + 3·Δl/l ≈ 1 + w·ρ/ρ_w. Some of the water fills free space, so the real growth is smaller.",
)


class Plastic(NamedTuple):
    density: float  # g/cm³
    modulus: float  # MPa, dry
    strength: float  # MPa, dry
    stress_1: float  # MPa, compressive stress at 1 % strain, dry
    expansion: tuple[tuple[float, float], ...]  # upper end of the range in °C, mean value from 23 °C in 1e-6/K
    conductivity: float  # W/(m·K)
    lowest: float  # °C
    highest: float  # °C, 20 000 h in air
    melting: float  # °C
    water_day: float  # %, 24 h in water
    water_full: float  # %, saturated in water
    room: tuple[float, float, float] | None = None  # moisture in %, modulus and yield stress at 23 °C, 50 % humidity


PLASTICS = {
    "POM_C": Plastic(1.41, 3000.0, 66.0, 23.0, ((60.0, 110.0), (100.0, 125.0)), 0.31, -50.0, 100.0, 165.0, 0.24, 0.80),
    "POM_H": Plastic(1.43, 3700.0, 78.0, 29.0, ((60.0, 95.0), (100.0, 110.0)), 0.31, -50.0, 90.0, 180.0, 0.21, 0.80),
    "PA66": Plastic(
        1.14,
        3550.0,
        90.0,
        32.0,
        ((60.0, 80.0), (100.0, 95.0)),
        0.28,
        -30.0,
        80.0,
        260.0,
        0.60,
        8.0,
        (2.4, 1650.0, 55.0),
    ),
    "PA6": Plastic(
        1.14,
        3300.0,
        80.0,
        31.0,
        ((60.0, 90.0), (100.0, 105.0)),
        0.28,
        -40.0,
        70.0,
        220.0,
        1.28,
        9.0,
        (2.6, 1400.0, 45.0),
    ),
    "PET": Plastic(1.39, 3500.0, 90.0, 33.0, ((60.0, 60.0), (100.0, 80.0)), 0.29, -20.0, 100.0, 245.0, 0.07, 0.50),
    "PEEK": Plastic(1.31, 4300.0, 115.0, 38.0, ((100.0, 50.0), (150.0, 55.0)), 0.25, -50.0, 250.0, 340.0, 0.06, 0.45),
}


PEEK_ABOVE_150 = 130.0  # 1e-6/K, above the glass transition


def heat_strain(material: str, temperature: float) -> float:
    """Growth from 23 °C to the temperature in millionths of the length."""
    steps = PLASTICS[material].expansion
    slope = next((value for end, value in steps if temperature <= end), steps[-1][1])
    if material == "PEEK" and temperature > 150.0:
        return slope * (150.0 - 23.0) + PEEK_ABOVE_150 * (temperature - 150.0)
    return slope * (temperature - 23.0)


def _formula(v, ctx):
    p = PLASTICS[v["material"]]
    moisture, modulus, strength = 0.0, p.modulus, p.strength
    if v["condition"] == "air_50_percent":
        if p.room is None:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the data sheet of {v['material']} has no values for damp plastic.",
                hint="Take condition dry. This plastic takes up so little water that the difference is small.",
            )
        moisture, modulus, strength = p.room
    elif v["condition"] == "soaked":
        moisture, modulus, strength = p.water_full, None, None
    out = {
        "density": p.density,
        "compressive_stress": p.stress_1,
        "expansion": dict(p.expansion)[100.0],
        "conductivity": p.conductivity,
        "lowest_temperature": p.lowest,
        "highest_temperature": p.highest,
        "melting_temperature": p.melting,
        "moisture": moisture,
        "moisture_day": p.water_day,
    }
    if modulus is not None:
        out |= {"modulus": modulus, "strength": strength}
        if v["stress"] is not None:
            out["strain"] = 100.0 * v["stress"] / modulus
            out["strength_use"] = v["stress"] / strength
            if out["strength_use"] > 1.0 + 1e-9:
                ctx.warn("stress_high", "The stress is above the strength of the plastic at 23 °C.")
            elif out["strain"] > 1.0 + 1e-9:
                ctx.warn(
                    "strain_high",
                    "The strain is above 1 %. The plastic no longer follows Hooke's law and creeps strongly.",
                )
    elif v["stress"] is not None:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the data sheets give no strength of soaked plastic.",
            hint="Leave the stress out, or take condition air_50_percent for polyamides.",
        )
    heat = v["temperature"]
    if heat is not None:
        if heat > p.highest + 1e-9:
            ctx.warn("temperature_high", "This is above the temperature for 20 000 hours in air.")
        if heat < p.lowest - 1e-9:
            ctx.warn("temperature_low", "This is below the lowest temperature. The plastic may break when it is hit.")
        if heat != 23.0:
            out["expansion"] = heat_strain(v["material"], heat) / (heat - 23.0)
    if v["length"] is not None:
        out["moisture_growth"] = v["length"] * ((1.0 + moisture / 100.0 * p.density) ** (1.0 / 3.0) - 1.0)
        if heat is not None:
            out["heat_growth"] = v["length"] * heat_strain(v["material"], heat) * 1e-6
            out["total_growth"] = out["moisture_growth"] + out["heat_growth"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Properties of engineering plastics (POM, PA 6, PA 66, PET, PEEK), dry and damp",
        version="1.0.0",
        summary="Strength, stiffness, expansion, temperature limits and moisture of six engineering plastics from their data sheets, "
        "with the strain under your stress and the growth of a part by heat and moisture.",
        keywords=(
            "engineering plastic properties",
            "POM acetal tensile modulus",
            "PA66 nylon strength conditioned",
            "PEEK properties",
            "nylon moisture swelling",
            "plastic thermal expansion",
            "plastic gear material data",
            "工程塑料性能",
            "POM 弹性模量",
            "尼龙 PA66 吸水 尺寸变化",
            "PEEK 许用温度",
            "塑料 线膨胀系数",
        ),
        inputs=(
            Param(
                "material",
                "Plastic without fillers: acetal copolymer or homopolymer, extruded PA 66 or PA 6, PET, PEEK.",
                kind="choice",
                choices=tuple(PLASTICS),
            ),
            Param(
                "condition",
                "Dry, in balance with air of 23 °C and 50 % humidity (polyamides only), or soaked in water.",
                kind="choice",
                choices=("dry", "air_50_percent", "soaked"),
                default="dry",
                default_reason="the state of the data sheets",
            ),
            optional("stress", "Tensile stress in the part, for a short time at 23 °C.", "MPa", "σ"),
            Param(
                "temperature",
                "Temperature of the part.",
                unit="degC",
                symbol="T",
                required=False,
                hard_min=-100.0,
                hard_max=300.0,
            ),
            optional("length", "Length of the part when it is dry, at 23 °C.", "mm", "l"),
        ),
        outputs=(
            Output("modulus", "Modulus of elasticity at 23 °C.", "MPa", "E"),
            Output("strength", "Tensile strength at 23 °C; for damp polyamide the yield stress.", "MPa", "σ_u"),
            Output("compressive_stress", "Compressive stress at 1 % strain, dry.", "MPa", "σ_c"),
            Output("density", "Density.", "g/cm**3", "ρ"),
            Output("expansion", "Mean linear expansion from 23 °C to T, or to 100 °C without T.", "um/(m*K)", "α"),
            Output("conductivity", "Thermal conductivity.", "W/(m*K)", "λ"),
            Output("lowest_temperature", "Lowest temperature in service.", "degC", "T_min"),
            Output("highest_temperature", "Highest temperature for 20 000 hours in air.", "degC", "T_max"),
            Output("melting_temperature", "Melting temperature.", "degC", "T_m"),
            Output("moisture", "Water in the plastic, share of the mass.", "percent", "w"),
            Output("moisture_day", "Water that a thin test piece takes up in 24 hours under water.", "percent", "w_24"),
            Output("strain", "Elastic strain under your stress.", "percent", "ε"),
            Output("strength_use", "Stress over strength.", "1", "u"),
            Output("moisture_growth", "Upper estimate of the growth by water.", "mm", "Δl_w"),
            Output("heat_growth", "Growth from 23 °C to T, negative in the cold.", "mm", "Δl_T"),
            Output("total_growth", "Both together.", "mm", "Δl"),
        ),
        formulas=(
            "E, σ_u, α, w and the other properties from the data sheets",
            "ε = σ/E, u = σ/σ_u",
            "Δl_w = l·((1 + w·ρ/ρ_w)^(1/3) − 1), ρ_w = 1 g/cm³",
            "Δl_T = l·α·(T − 23 °C), Δl = Δl_w + Δl_T",
        ),
        assumptions=(
            "Extruded stock shapes, natural color, without fibers or lubricants.",
            "Water adds its full volume, the same in all directions.",
        ),
        limitations=(
            "The values are averages of one maker, not minimum values. Take the data sheet of your grade for the final design.",
            "The strength falls fast with temperature and with time under load. The values here are for short loads at 23 °C.",
            "Thick parts need months to take up their water. The growth by water is an upper estimate.",
        ),
        sources=(*SHEETS, WET, SWELLING),
        related=("mechanical/M-1111", "mechanical/M-1014", "mechanical/M-8204"),
        formula=_formula,
    )
)

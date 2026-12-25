"""mechanical/H-3208 — closed cabinet cooled by still air and radiation."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import positive, scope_error, temperature
from ._convection import (
    AHTT_NATURAL,
    GRAVITY,
    US_ATMOSPHERE,
    air,
    free_plate,
    free_plate_small,
    need_range,
    vertical_plate,
    vertical_plate_any,
)
from ._radiation import SIGMA, emissivity

CALC_ID = "mechanical/H-3208"


def _formula(v, ctx):
    b, t, height = v["width"] / 1000.0, v["depth"] / 1000.0, v["height"] / 1000.0
    outside, e = v["air_temperature"], v["emissivity"]
    if (v["heat_input"] is None) == (v["surface_temperature"] is None):
        raise CalcError(
            "missing_input", f"{CALC_ID}: give heat_input or surface_temperature.", hint="Give one of the two."
        )
    need_range(CALC_ID, "the air temperature in °C", outside, -50.0, 80.0)
    need_range(CALC_ID, "the pressure in kPa", v["pressure"], 20.0, 500.0)
    sides, top = 2.0 * height * (b + t), b * t
    bottom = top if v["bottom"] == "free" else 0.0
    small = top / (2.0 * (b + t))

    def faces(surface):
        rise = surface - outside
        mean = (surface + outside) / 2.0 + 273.15
        gas = air(mean, v["pressure"] * 1000.0)
        pr = gas["prandtl"]

        def rayleigh(x):
            return GRAVITY / mean * rise * x**3 * pr / gas["kinematic"] ** 2

        def film(nu, x):
            return nu * gas["conductivity"] / x

        ra = rayleigh(height)
        h1 = film(vertical_plate(ra, pr) if ra <= 1e9 else vertical_plate_any(ra, pr), height)
        ra = rayleigh(small)
        h2 = film(free_plate_small(ra, pr) if ra < 1e7 else free_plate(ra, pr), small)
        h3 = film(0.58 * rayleigh(min(b, t)) ** 0.2, min(b, t)) if bottom else 0.0
        hot, cold = surface + 273.15, outside + 273.15
        hr = e * SIGMA * (hot**2 + cold**2) * (hot + cold)
        flow = rise * ((h1 + hr) * sides + (h2 + hr) * top + (h3 + hr if bottom else 0.0) * bottom)
        return flow, h1, h2, h3, hr

    if v["surface_temperature"] is not None:
        surface = v["surface_temperature"]
        if not outside < surface <= 200.0:
            raise scope_error(
                CALC_ID,
                f"the outside has to lie above the air and at 200 °C or below, not at {surface:.4g} °C.",
                "Check the temperatures.",
            )
    else:
        low, high = outside, 200.0
        if faces(high)[0] < v["heat_input"]:
            raise scope_error(CALC_ID, "the outside would be hotter than 200 °C.", "Use a larger box or a fan.")
        for _ in range(100):
            surface = (low + high) / 2.0
            low, high = (surface, high) if faces(surface)[0] < v["heat_input"] else (low, surface)
        surface = high
    rise = surface - outside
    flow, h1, h2, h3, hr = faces(surface)
    if surface > 60.0:
        ctx.warn("hot_surface", "The outside is above 60 °C: check the limit for surfaces that people can touch.")
    out = {
        "surface": surface,
        "rise": rise,
        "heat_flow": flow,
        "side_coefficient": h1,
        "top_coefficient": h2,
        "radiation_coefficient": hr,
        "radiation_share": rise * hr * (sides + top + bottom) / flow,
        "side_share": rise * (h1 + hr) * sides / flow,
    }
    if bottom:
        out["bottom_coefficient"] = h3
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Closed cabinet in still air: surface temperature for its heat, or the heat it can give off",
        version="1.0.0",
        summary=(
            "Temperature of the outside of a closed box, cabinet or machine housing that gives off a known heat "
            "by natural convection and radiation, or the heat it gives off at an allowed temperature, face by "
            "face, at any altitude."
        ),
        keywords=(
            "enclosure surface temperature",
            "control cabinet heat dissipation",
            "sealed box natural cooling",
            "electrical enclosure temperature rise",
            "housing heat loss still air",
            "机柜散热",
            "配电箱温升",
            "密闭外壳自然散热",
            "控制柜表面温度",
            "设备外壳温升",
        ),
        inputs=(
            positive("width", "Outer width.", "mm", "B"),
            positive("depth", "Outer depth.", "mm", "T"),
            positive("height", "Outer height.", "mm", "H"),
            positive("heat_input", "Heat to give off.", "W", "P", required=False),
            temperature(
                "surface_temperature", "Mean temperature of the outside, in place of the heat.", "t_g", required=False
            ),
            temperature("air_temperature", "Temperature of the air and of the walls around.", "t_f"),
            emissivity("emissivity", "Emissivity of the outside; painted sheet has about 0.9.", "ε"),
            Param(
                "bottom",
                "Bottom free in the air, or closed off by the floor.",
                kind="choice",
                choices=("free", "closed"),
                default="closed",
                default_reason="the box stands on the floor or on a plinth",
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
            Output("surface", "Mean temperature of the outside.", "degC", "t_s"),
            Output("rise", "Outside above the air.", "delta_degC", "Δt"),
            Output("heat_flow", "Heat given off.", "W", "Q"),
            Output("side_coefficient", "Convection coefficient of the four sides.", "W/(m**2*K)", "h_1"),
            Output("top_coefficient", "Convection coefficient of the top.", "W/(m**2*K)", "h_2"),
            Output("bottom_coefficient", "Convection coefficient of the bottom.", "W/(m**2*K)", "h_3"),
            Output("radiation_coefficient", "Coefficient of radiation.", "W/(m**2*K)", "h_r"),
            Output("radiation_share", "Share of the heat that leaves by radiation.", "1", "x_r"),
            Output("side_share", "Share of the heat that leaves through the sides.", "1", "x_s"),
        ),
        formulas=(
            "Air at t_a = (t_s + t_f)/2, β = 1/T_a; Ra = g·β·Δt·x³·Pr/ν² with the length x of each face",
            (
                "h_1: Nu = 0.68 + 0.670·Ra^(1/4)/[1 + (0.492/Pr)^(9/16)]^(4/9) (Ra ≤ 10⁹), {0.825 + 0.387·Ra^(1/6)/[1 "
                "+ (0.492/Pr)^(9/16)]^(8/27)}² (above), x = H"
            ),
            (
                "h_2, x = B·T/(2·(B + T)): Nu_1 = 0.560·Ra^(1/4)/[1 + (0.492/Pr)^(9/16)]^(4/9), Nu = 1.4/ln(1 + "
                "1.4/Nu_1) for Nu_1 < 10, else Nu_1 (Ra < 10⁷); 0.14·Ra^(1/3)·(1 + 0.0107·Pr)/(1 + 0.01·Pr) (above)"
            ),
            "h_3: Nu = 0.58·Ra^(1/5), x = min(B, T); 0 when closed",
            "h_r = ε·σ·(T_s² + T_f²)·(T_s + T_f)",
            (
                "Q = Δt·[(h_1 + h_r)·A_1 + (h_2 + h_r)·A_2 + (h_3 + h_r)·A_3], A_1 = 2·H·(B + T), A_2 = B·T, A_3 = "
                "B·T (0 when closed), solved for t_s when P is given"
            ),
            "x_r = Δt·h_r·(A_1 + A_2 + A_3)/Q, x_s = Δt·(h_1 + h_r)·A_1/Q",
        ),
        assumptions=(
            (
                "The whole outside has one temperature, warmer than the air; the walls around have the temperature of "
                "the air."
            ),
            "Nothing stands close to the box; the air is still.",
        ),
        limitations=(
            "The air inside is hotter than the outside by the resistance of the inner surface.",
            "Openings, fans, fins and sunshine are not covered.",
            "The real outside is hotter at the top than at the bottom.",
        ),
        sources=(
            AHTT_NATURAL,
            US_ATMOSPHERE,
        ),
        related=(
            "mechanical/H-3201",
            "mechanical/H-4008",
            "mechanical/H-4303",
            "mechanical/F-7004",
        ),
        formula=_formula,
    )
)

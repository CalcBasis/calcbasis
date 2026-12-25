"""mechanical/R-9103 — Bending of a tank wall from temperature or moisture (GB 50069)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import _LIBRARY, _MOHURD, _read, positive
from ._beam import (
    CONCRETE,
    CONCRETE_GRADE,
    gb50010,
    modulus_of_concrete,
    need_together,
    statics,
)

CALC_ID = "mechanical/R-9103"
gb50069 = _read(
    "GB 50069-2002, Structural design code for special structures of water supply and waste water engineering",
    _MOHURD,
    2002,
    _LIBRARY + "1021fe2962.html",
)


def _formula(v, ctx):
    h, modulus = v["thickness"], modulus_of_concrete(v["concrete"]) * v["stiffness_factor"]
    given = need_together(
        CALC_ID,
        "Give all four values of the heat flow, or none.",
        inside_temperature=v["inside_temperature"],
        outside_temperature=v["outside_temperature"],
        conductivity=v["conductivity"],
        air_transfer=v["air_transfer"],
    )
    if v["cause"] == "temperature":
        if not given:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the temperature difference needs both temperatures, conductivity and air_transfer.",
                hint="For moisture choose cause moisture.",
            )
        wall = h / 1000.0 / v["conductivity"]
        part = wall / (1.0 / v["air_transfer"] + wall)
        difference = part * (v["inside_temperature"] - v["outside_temperature"])
    else:
        if given:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: moisture needs no temperatures.",
                hint="The code sets an equal temperature difference of 10 °C.",
            )
        difference = 10.0
    size = abs(difference)
    nu = v["poisson"]
    moment = modulus * 1e-5 * size * h**2 / (12.0 * (1.0 - nu))
    result = {
        "difference": size,
        "wall_moment": moment / 1000.0,
        "face_stress": 6.0 * moment / h**2,
    }
    if difference < 0.0:
        ctx.warn("outside_is_warmer", "The outside is warmer, so the inner face is pulled.")
    if v["shape"] == "round":
        if v["radius"] is None:
            raise CalcError(
                "missing_input", f"{CALC_ID}: a round wall needs radius.", hint="Radius to the middle of the wall."
            )
        radius = v["radius"] * 1000.0
        if radius < 5.0 * h:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the wall is too thick for its radius.",
                hint="Thin shell theory needs a radius of at least 5 wall thicknesses.",
            )
        decay = (3.0 * (1.0 - nu**2)) ** 0.25 / math.sqrt(radius * h)
        plate = modulus * h**3 / (12.0 * (1.0 - nu**2))
        move = moment / (2.0 * decay**2 * plate)
        hoop = modulus * h * move / radius
        result.update(
            {
                "edge_hoop_force": hoop,
                "edge_hoop_moment": (1.0 - nu) * moment / 1000.0,
                "edge_stress": hoop / h + 6.0 * (1.0 - nu) * moment / h**2,
                "edge_reach": math.pi / decay / 1000.0,
                "edge_movement": move,
            }
        )
        if v["height"] is not None and v["height"] < math.pi / decay / 1000.0:
            ctx.warn(
                "low_wall", "The wall is lower than the reach of the edge. Its foot changes the forces at the top."
            )
    if 6.0 * moment / h**2 > CONCRETE[v["concrete"]][2] and v["stiffness_factor"] == 1.0:
        ctx.warn(
            "wall_cracks",
            "The stress is above the tensile strength. The wall cracks and the real moment is smaller. Repeat with a lower stiffness_factor.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Bending of a tank wall from temperature or moisture (GB 50069)",
        version="1.0.0",
        summary="Temperature difference between the two faces of an open-air tank wall and the bending moments and hoop force it causes in a round or a flat concrete wall, to GB 50069, 4.3.6, and shell theory.",
        keywords=(
            "water tank",
            "tank wall",
            "temperature gradient",
            "moisture difference",
            "thermal bending",
            "hoop force",
            "水池",
            "池壁",
            "壁面温差",
            "湿度当量温差",
            "温度弯矩",
            "薄壳理论",
            "GB 50069",
        ),
        inputs=(
            Param(
                "shape",
                "round: cylinder with a free top edge. flat: flat wall held along its edges.",
                kind="choice",
                choices=("round", "flat"),
            ),
            Param(
                "cause",
                "temperature: difference between liquid and air. moisture: the code's equal temperature difference of 10 °C.",
                kind="choice",
                choices=("temperature", "moisture"),
            ),
            positive("thickness", "Thickness of the wall.", "mm", "h"),
            positive("radius", "round: radius to the middle of the wall.", "m", "r", False),
            positive("height", "round: height of the wall, for a check of the reach of the edge.", "m", "H", False),
            CONCRETE_GRADE,
            Param(
                "inside_temperature",
                "Temperature of the liquid, for example its mean in the coldest month.",
                unit="degC",
                symbol="T_m",
                required=False,
            ),
            Param(
                "outside_temperature",
                "Temperature of the air, for example its mean in the coldest month.",
                unit="degC",
                symbol="T_a",
                required=False,
            ),
            positive("conductivity", "Thermal conductivity of the wall.", "W/(m*K)", "λ", False),
            positive("air_transfer", "Heat transfer coefficient between wall and air.", "W/(m**2*K)", "β", False),
            Param(
                "poisson",
                "Poisson's ratio of the concrete.",
                unit="1",
                symbol="ν",
                default=0.2,
                default_reason="concrete, GB/T 50010, 4.1.8",
                hard_min=0.0,
                hard_max=0.45,
            ),
            Param(
                "stiffness_factor",
                "Real stiffness over that of the uncracked wall.",
                unit="1",
                symbol="k_c",
                default=1.0,
                default_reason="no cracks",
                hard_min=0.05,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("difference", "Temperature difference between the two faces.", "delta_degC", "Δt"),
            Output("wall_moment", "Moment in both directions away from free edges.", "kN*m/m", "M"),
            Output("face_stress", "Stress of the uncracked faces there.", "MPa", "σ"),
            Output(
                "edge_hoop_force",
                "round: hoop force at the free top. It is a pull if the inside is warmer.",
                "kN/m",
                "N_θ",
            ),
            Output("edge_hoop_moment", "round: hoop moment at the free top.", "kN*m/m", "M_θ"),
            Output("edge_stress", "round: largest hoop stress at the free top.", "MPa", "σ_e"),
            Output("edge_reach", "round: height over which the free top changes the forces.", "m", "l_e"),
            Output("edge_movement", "round: movement of the free top along the radius.", "mm", "w_e"),
        ),
        formulas=(
            "Δt = (h/λ)/(1/β + h/λ)·(T_m − T_a), or 10 °C for moisture",
            "M = E·α_c·Δt·h²/[12·(1 − ν)], α_c = 1e-5 per °C, E = k_c·E_c",
            "σ = 6·M/h²",
            "Free top: μ_e = [3·(1 − ν²)]^0.25/√(r·h), D_e = E·h³/[12·(1 − ν²)]",
            "w_e = M/(2·μ_e²·D_e), N_θ = E·h·w_e/r",
            "M_θ = (1 − ν)·M, σ_e = N_θ/h + 6·M_θ/h², l_e = π/μ_e",
        ),
        assumptions=(
            "The temperature changes in a straight line through the wall.",
            "The wall can move along its middle plane. Only the turning is held.",
            "At the free top the upright moment is zero. The loads that remove it make the hoop force.",
        ),
        limitations=(
            "The difference follows GB 50069-2002. No newer edition was found in December 2026; check before use.",
            "The moments follow the theory of thin shells and plates, not a clause of the code.",
            "The code uses these loads only in combinations with the quasi-permanent factor 1.0. Partial factors are not in the results.",
            "For tanks in the ground or with insulation the code asks for no such check.",
            "For a flat wall with a free top edge the moment falls to zero there. Use a plate calculation for this.",
        ),
        sources=(
            gb50069("4.3.6", "Temperature and moisture difference."),
            statics,
            gb50010("4.1.5 and 4.1.8", "Stiffness and thermal expansion."),
        ),
        related=(
            "mechanical/R-9101",
            "mechanical/R-9102",
            "mechanical/R-9107",
        ),
        formula=_formula,
    )
)

"""mechanical/Q-2108 — inlet of an inducer after Brumfield."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import INDUCER, G, bisect, scope_error

CALC_ID = "mechanical/Q-2108"


def _formula(v, ctx):
    omega = v["speed"] * math.pi / 30.0
    flow = v["flow"] / 3600.0 / (1.0 - v["hub_ratio"] ** 2)

    def design(k: float) -> tuple[float, float, float]:
        """Flow coefficient, tip speed and NPSH at the optimum for a cavitation number."""
        phi = math.sqrt(k / (2.0 * (1.0 + k)))
        tip = (omega**2 * flow / (math.pi * phi)) ** (1.0 / 3.0)
        return phi, tip, 0.75 * k * tip**2 / G

    if not design(1e-5)[2] <= v["npsh"] <= design(1.0)[2]:
        raise scope_error(
            CALC_ID, "no inducer with a cavitation number of 1e-5 to 1 fits this NPSH.", "Check flow, speed and npsh."
        )
    number = bisect(lambda k: design(k)[2] - v["npsh"], 1e-5, 1.0)
    phi, tip, _ = design(number)
    if number < 0.006:
        ctx.warn(
            "beyond_tests", "The source reports no cavitation number below 0.006: lower the speed or raise the NPSH."
        )
    out = {
        "cavitation_number": number,
        "tip_diameter": 2000.0 * tip / omega,
        "flow_coefficient": phi,
        "tip_speed": tip,
        "inlet_velocity": phi * tip,
        "flow_angle": math.degrees(math.atan(phi)),
        "suction_specific_speed": v["speed"] * math.sqrt(v["flow"] / 3600.0) / v["npsh"] ** 0.75,
    }
    if v["known_cavitation_number"] is not None:
        _, tip, least = design(v["known_cavitation_number"])
        out["least_npsh"] = least
        out["least_diameter"] = 2000.0 * tip / omega
        if least > v["npsh"] * (1.0 + 1e-9):
            ctx.warn("npsh_too_low", "Blades with the known cavitation number need more NPSH.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Inlet of an inducer after Brumfield",
        version="1.0.0",
        summary="Inlet diameter, flow coefficient and tip speed of an inducer with the best suction performance for a flow, a speed and an NPSH, the cavitation number at which its blades must work, and the least NPSH for a cavitation number that is known to work.",
        keywords=(
            "inducer",
            "Brumfield criterion",
            "suction specific speed",
            "blade cavitation number",
            "turbopump",
            "low NPSH",
            "诱导轮",
            "汽蚀比转速",
            "叶片汽蚀数",
            "低汽蚀余量",
            "进口直径",
        ),
        inputs=(
            Param(
                "flow",
                "Flow through the inducer, with leakage that flows back.",
                unit="m**3/h",
                symbol="Q",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("speed", "Speed.", unit="rpm", symbol="n", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "npsh", "NPSH available at the inducer.", unit="m", symbol="NPSH", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "hub_ratio",
                "Hub diameter over tip diameter at the inlet.",
                symbol="ν",
                required=False,
                default=0.3,
                default_reason="middle of 0.2 to 0.4 for a pump driven from the rear",
                hard_min=0.0,
                hard_max=0.8,
            ),
            Param(
                "known_cavitation_number",
                "Lowest cavitation number at which such blades have worked.",
                symbol="K_z",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.5,
            ),
        ),
        outputs=(
            Output("cavitation_number", "Cavitation number at which the blades must work.", "1", "K"),
            Output("tip_diameter", "Inlet tip diameter.", "mm", "D"),
            Output("flow_coefficient", "Meridional over tip speed.", "1", "φ"),
            Output("tip_speed", "Tip speed.", "m/s", "u"),
            Output("inlet_velocity", "Meridional velocity.", "m/s", "c_m"),
            Output("flow_angle", "Angle of the relative flow at the tip, from the tangential direction.", "deg", "β"),
            Output("suction_specific_speed", "Suction specific speed n·√Q/NPSH^0.75 with rpm, m³/s and m.", "1", "S"),
            Output("least_npsh", "Least NPSH with the known cavitation number.", "m", "NPSH_z"),
            Output("least_diameter", "Inlet tip diameter for it.", "mm", "D_z"),
        ),
        formulas=(
            "2·g·NPSH/u² = φ² + K·(1 + φ²)",
            "φ = √{K/[2·(1 + K)]}, so that NPSH = 0.75·K·u²/g",
            "D = {4·Q/[π·(1 − ν²)·φ·u]}^(1/2), u = π·D·n",
            "S = n·√Q/NPSH^0.75, β = atan φ",
        ),
        assumptions=(
            "The liquid enters without swirl and with an even velocity.",
            "The liquid behaves like cold water, so vapour does not cool the cavity.",
            "The inlet is cylindrical over one blade spacing.",
        ),
        limitations=(
            "Head, blade number, blade shape and strength of the inducer are not covered.",
            "An inducer sized for the best suction may surge or recirculate at part flow.",
            "The cavitation number depends on the thickness and wedge of the leading edges and must come from tests.",
        ),
        sources=(INDUCER,),
        related=(
            "mechanical/Q-2102",
            "mechanical/Q-2110",
            "mechanical/P-340",
        ),
        formula=_formula,
    )
)

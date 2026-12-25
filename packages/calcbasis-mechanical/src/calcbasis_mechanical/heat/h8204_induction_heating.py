"""mechanical/H-8204 — induction heating of a round bar."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import own, positive, scope_error

CALC_ID = "mechanical/H-8204"


EDDY = own(
    "Eddy currents in a long round bar in a field along its axis",
    "Solved from the equations of Maxwell without displacement current; the field in the bar follows Bessel functions.",
)
MU_0 = 4.0e-7 * math.pi


def _ratio(z: complex) -> complex:
    """I1(z)/I0(z) by its continued fraction, or the first terms for large z."""
    if abs(z) > 2000.0:
        return 1.0 - 1.0 / (2.0 * z)
    f = 0.0 + 0.0j
    for n in range(int(abs(z)) + 60, 0, -1):
        f = 1.0 / (2.0 * n / z + f)
    return f


def _formula(v, ctx):
    d, rho = v["diameter"] / 1000.0, v["resistivity"] * 1e-6
    depth = math.sqrt(rho / (math.pi * v["frequency"] * MU_0 * v["permeability"]))
    ratio = d / depth
    if not 0.01 <= ratio <= 1e6:
        raise scope_error(CALC_ID, "diameter over depth lies outside 0.01 to 1 000 000.", "Check the frequency.")
    factor = ((1.0 + 1.0j) * _ratio((1.0 + 1.0j) * ratio / 2.0)).real
    surface = math.pi * d * v["heated_length"] / 1000.0
    out = {"penetration_depth": depth * 1000.0, "depth_ratio": ratio, "power_factor": factor}
    heating = [v[n] for n in ("throughput", "specific_heat", "temperature_rise")]
    if v["field_strength"] is not None and any(x is not None for x in heating):
        raise CalcError(
            "conflicting_input", f"{CALC_ID}: field and throughput are both given.", hint="Give one of them."
        )
    if v["field_strength"] is not None:
        field = v["field_strength"] * 1000.0
        power = field**2 * rho / depth * factor * surface
    elif all(x is not None for x in heating):
        power = heating[0] / 3600.0 * heating[1] * heating[2]
        field = math.sqrt(power / (surface * rho / depth * factor))
    else:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give field_strength, or throughput with specific_heat and temperature_rise.",
            hint="One of the two is needed.",
        )
    if ratio < 3.0:
        ctx.warn("low_frequency", "The bar is less than three depths thick: a higher frequency heats it better.")
    out |= {
        "power": power / 1000.0,
        "surface_power": power / surface / 1000.0,
        "needed_field": field / 1000.0,
        "ampere_turns": field * v["heated_length"] / 1e6,
    }
    if v["supply_efficiency"] is not None:
        if v["supply_efficiency"] > 1.0:
            raise scope_error(CALC_ID, "the efficiency is above 1.", "Give a share of 1.")
        out["supply_power"] = power / 1000.0 / v["supply_efficiency"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Induction heating of a round bar: depth of the current, frequency and field",
        version="1.0.0",
        summary=(
            "Depth to which the induced current goes into a round bar in a long coil, how well the frequency "
            "suits the diameter, the field and ampere turns for a wanted output, and the power from the supply."
        ),
        keywords=(
            "induction heating skin depth",
            "penetration depth of current",
            "induction frequency for a bar",
            "ampere turns induction coil",
            "billet induction heater power",
            "eddy current heating",
            "感应加热透入深度",
            "集肤深度",
            "感应加热频率选择",
            "感应加热功率",
            "安匝数",
            "棒料感应透热",
        ),
        inputs=(
            positive("diameter", "Diameter of the bar.", "mm", "D"),
            positive("resistivity", "Electrical resistivity of the bar at its temperature.", "uohm*m", "ρ_e"),
            Param(
                "permeability",
                "Relative magnetic permeability of the bar.",
                unit="1",
                symbol="μ_r",
                hard_min=1.0,
                default=1.0,
                default_reason="not magnetic, or steel above its Curie point",
            ),
            positive("frequency", "Frequency of the current.", "Hz", "f"),
            positive("heated_length", "Length of bar in the coil.", "mm", "L"),
            positive(
                "field_strength",
                "Field at the surface of the bar, root mean square; equal to current times turns over the length of a long coil.",
                "kA/m",
                "H",
                required=False,
            ),
            positive("throughput", "Mass heated per hour, instead of the field.", "kg/h", "m", required=False),
            positive("specific_heat", "Mean specific heat of the bar.", "J/(kg*K)", "c", required=False),
            positive("temperature_rise", "Rise of the mean temperature of the bar.", "K", "Δt", required=False),
            positive("supply_efficiency", "Heat in the bar over the power from the supply.", "1", "η", required=False),
        ),
        outputs=(
            Output("penetration_depth", "Depth at which the current of a thick bar falls to 37 %.", "mm", "δ"),
            Output("depth_ratio", "Diameter over the depth.", "1", "D/δ"),
            Output("power_factor", "Heat of the bar over that of a thick bar in the same field.", "1", "F"),
            Output("power", "Heat set free in the bar.", "kW", "P"),
            Output("surface_power", "Heat per surface of the bar.", "kW/m**2", "p"),
            Output("needed_field", "Field at the surface.", "kA/m", "H_n"),
            Output("ampere_turns", "Current times turns of a long coil of this length.", "kA", "I·N"),
            Output("supply_power", "Power from the supply.", "kW", "P_s"),
        ),
        formulas=(
            "δ = [ρ_e/(π·f·μ_0·μ_r)]^0.5, μ_0 = 4·π·10⁻⁷ H/m",
            "p = H²·ρ_e/δ·F",
            "F = Re[(1 + j)·I_1(z)/I_0(z)], z = (1 + j)·D/(2·δ)",
            "P = p·π·D·L = m·c·Δt, P_s = P/η",
            "I·N = H·L",
        ),
        assumptions=(
            "The coil is long against its diameter and the field at the bar is even.",
            "Resistivity and permeability are constant over the bar.",
            "No heat is lost from the bar on the way: put losses into the efficiency.",
        ),
        limitations=(
            "Magnetic steel: the permeability falls with the field and vanishes near 770 °C; do both states.",
            "Short coils and a wide gap between coil and bar need more ampere turns.",
            (
                "The heat is set free near the surface: the core follows by conduction, see mechanical/H-1102 and "
                "H-2005."
            ),
            "Below D/δ of about 3 the bar becomes transparent to the field and the efficiency falls.",
        ),
        sources=(EDDY,),
        related=(
            "mechanical/H-8201",
            "mechanical/H-8203",
            "mechanical/H-2005",
            "mechanical/H-1102",
        ),
        formula=_formula,
    )
)

"""mechanical/N-8108 — superheat and force balance of a thermostatic expansion valve."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import NPTEL_EXPANSION, missing

CALC_ID = "mechanical/N-8108"


def _formula(v, ctx):
    area = v["bellows_area"] / 1e6  # m²
    force, wanted, slope = v["spring_force"], v["superheat"], v["saturation_slope"]
    if (force is None) == (wanted is None):
        raise missing(CALC_ID, "the spring is not clear.", "Give spring_force or superheat, not both.")
    if force is None:
        difference = wanted * slope  # kPa
        force = difference * 1000.0 * area
    else:
        difference = force / (1000.0 * area)
        wanted = difference / slope
    out = {
        "superheat": wanted,
        "spring_force": force,
        "pressure_difference": difference,
        "equalizer_superheat": v["equalizer_loss"] / slope,
    }
    if v["evaporator_pressure"] is not None:
        low = v["evaporator_pressure"]
        out["power_pressure"] = low + difference
        out["bulb_force"] = 1000.0 * area * out["power_pressure"]
        out["evaporator_force"] = 1000.0 * area * low
    if wanted < 2.0:
        ctx.warn("small_superheat", "Below about 2 K the valve hunts and liquid can reach the compressor.")
    if wanted > 12.0:
        ctx.warn("large_superheat", "A large superheat wastes evaporator surface and heats the compressor.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Thermostatic expansion valve: superheat from the spring force and the bellows",
        version="1.0.0",
        summary=(
            "Static superheat of a thermostatic expansion valve from the balance of the three forces on its "
            "needle stand, the spring force that a wanted superheat asks for, and the pressures of the power "
            "fluid and of the evaporator."
        ),
        keywords=(
            "thermostatic expansion valve",
            "TEV superheat",
            "static superheat",
            "bellows force balance",
            "spring setting expansion valve",
            "feeler bulb pressure",
            "热力膨胀阀",
            "过热度",
            "静态过热度",
            "波纹管",
            "膜片受力平衡",
            "感温包",
        ),
        inputs=(
            Param(
                "bellows_area",
                "Area of the bellows or of the diaphragm.",
                unit="mm**2",
                symbol="A_b",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100000.0,
            ),
            Param(
                "spring_force",
                "Force of the adjusting spring, if the superheat is wanted from it.",
                unit="N",
                symbol="F_s",
                hard_min=0.0,
                hard_max=10000.0,
                required=False,
            ),
            Param(
                "superheat",
                "Superheat that the valve has to keep, if the spring force is wanted from it.",
                unit="delta_degC",
                symbol="Δt_s",
                hard_min=0.1,
                hard_max=30.0,
                required=False,
            ),
            Param(
                "saturation_slope",
                "Slope of the saturation line of the refrigerant at the evaporating temperature, dp/dt.",
                unit="kPa/K",
                symbol="s_p",
                hard_min=0.5,
                hard_max=500.0,
            ),
            Param(
                "evaporator_pressure",
                "Absolute pressure in the evaporator, for the two forces.",
                unit="kPa",
                symbol="P_e",
                hard_min=1.0,
                hard_max=20000.0,
                required=False,
            ),
            Param(
                "equalizer_loss",
                "Pressure that the evaporator loses between the valve and the bulb, with an internal equalizer.",
                unit="kPa",
                symbol="Δp_v",
                hard_min=0.0,
                hard_max=500.0,
                default=0.0,
                default_reason="an external equalizer, which takes the pressure at the bulb",
            ),
        ),
        outputs=(
            Output("superheat", "Superheat that the valve keeps.", "delta_degC", "Δt_s"),
            Output("spring_force", "Force of the spring.", "N", "F_s"),
            Output("pressure_difference", "Difference of the pressures over the bellows.", "kPa", "ΔP"),
            Output("power_pressure", "Pressure of the power fluid in the bulb.", "kPa", "P_p"),
            Output("bulb_force", "Force of the power fluid on the bellows.", "N", "F_p"),
            Output("evaporator_force", "Force of the evaporator pressure on the bellows.", "N", "F_e"),
            Output(
                "equalizer_superheat",
                "Superheat that the pressure loss of the evaporator adds with an internal equalizer.",
                "delta_degC",
                "Δt_v",
            ),
        ),
        formulas=(
            "F_p = A_b·P_p, F_e = A_b·P_e",
            "F_s = F_p − F_e = A_b·(P_p − P_e)",
            "ΔP = F_s/A_b",
            "Δt_s = ΔP/s_p",
            "P_p = P_e + ΔP",
            "Δt_v = Δp_v/s_p",
        ),
        assumptions=(
            (
                "The needle stand is in balance: the force of the power fluid holds against the force of the "
                "evaporator pressure and the force of the spring."
            ),
            (
                "The power fluid is the same as the refrigerant, so its pressure is the saturation pressure at the "
                "temperature of the bulb."
            ),
            (
                "Over the few kelvin of the superheat the saturation line is a straight line with the slope that is "
                "given."
            ),
        ),
        limitations=(
            (
                "The superheat changes a little with the evaporating temperature, because the slope of the saturation "
                "line changes. Give the slope at the temperature that is of interest."
            ),
            (
                "A valve with cross charge has another power fluid, for which the pressure has to come from its own "
                "saturation line."
            ),
            (
                "With an internal equalizer the pressure loss of the evaporator adds to the superheat; the result "
                "Δt_v says how much."
            ),
            (
                "Friction of the needle and of the stand, and the force of the flow on the needle, are not in the "
                "balance. Makers give the opening superheat of the valve."
            ),
            (
                "The capacity of the valve at this opening is not in the result; use mechanical/N-8107 for the flow "
                "through the orifice."
            ),
        ),
        sources=(NPTEL_EXPANSION,),
        related=(
            "mechanical/N-8107",
            "mechanical/N-8106",
            "mechanical/N-8005",
        ),
        formula=_formula,
    )
)

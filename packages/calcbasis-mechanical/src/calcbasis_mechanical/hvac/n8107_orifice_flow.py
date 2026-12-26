"""mechanical/N-8107 — flow through the orifice of an expansion valve."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import NPTEL_EXPANSION, missing, scope_error

CALC_ID = "mechanical/N-8107"


def _formula(v, ctx):
    high, low = v["upstream_pressure"], v["downstream_pressure"]
    if low >= high:
        raise scope_error(CALC_ID, "the pressure does not fall.", "upstream_pressure must be above the downstream.")
    small, big = v["orifice_diameter"], v["upstream_diameter"]
    if big is not None and big <= small:
        raise scope_error(CALC_ID, "the pipe is not wider than the orifice.", "Check the two diameters.")
    beta = 0.0 if big is None else small / big
    approach = 1.0 / math.sqrt(1.0 - beta**4)
    coefficient = v["discharge_coefficient"] * approach
    area = math.pi * (small / 1000.0) ** 2 / 4.0
    density, drop = v["upstream_density"], 1000.0 * (high - low)
    mass = coefficient * density * v["expansion_factor"] * area * math.sqrt(2.0 * drop / density)
    out = {
        "mass_flow": 3600.0 * mass,
        "volume_flow": 3600.0 * mass / density,
        "velocity": mass / (density * area),
        "approach_factor": approach,
        "flow_coefficient": coefficient,
        "pressure_difference": high - low,
        "area": 1e6 * area,
    }
    load, effect = v["cooling_load"], v["refrigeration_effect"]
    if (load is None) != (effect is None):
        raise missing(CALC_ID, "the check of the size is half given.", "Give cooling_load and refrigeration_effect.")
    if load is not None:
        if effect <= 0.0:
            raise scope_error(CALC_ID, "the refrigeration effect is not above zero.", "Check refrigeration_effect.")
        out["needed_flow"] = 3600.0 * load / effect
        out["utilization"] = out["needed_flow"] / out["mass_flow"]
        if out["utilization"] > 1.0:
            ctx.warn("orifice_small", "The orifice carries less than the capacity asks for at this pressure.")
    if beta > 0.5:
        ctx.warn("beta_large", "With a wide orifice in a narrow pipe the simple form of the approach factor is rough.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Expansion valve orifice: flow from the pressure difference",
        version="1.0.0",
        summary=(
            "Refrigerant that flows through the orifice of an expansion valve or of a metering device, from the "
            "pressure difference over it, with the velocity of approach, the discharge coefficient and the factor "
            "for the compressibility."
        ),
        keywords=(
            "orifice flow expansion valve",
            "discharge coefficient",
            "velocity of approach factor",
            "flow coefficient orifice",
            "metering device flow",
            "expansion valve capacity",
            "节流孔板流量",
            "膨胀阀孔口",
            "流量系数",
            "流出系数",
            "孔口流量",
        ),
        inputs=(
            Param(
                "orifice_diameter",
                "Diameter of the orifice.",
                unit="mm",
                symbol="d_2",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=200.0,
            ),
            Param(
                "upstream_diameter",
                "Inner diameter of the pipe before the orifice, for the velocity of approach.",
                unit="mm",
                symbol="d_1",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1000.0,
                required=False,
            ),
            Param(
                "upstream_pressure",
                "Absolute pressure before the orifice.",
                unit="kPa",
                symbol="P_1",
                hard_min=1.0,
                hard_max=20000.0,
            ),
            Param(
                "downstream_pressure",
                "Absolute pressure after the orifice.",
                unit="kPa",
                symbol="P_2",
                hard_min=1.0,
                hard_max=20000.0,
            ),
            Param(
                "upstream_density",
                "Density of the fluid before the orifice.",
                unit="kg/m**3",
                symbol="ρ_1",
                hard_min=0.1,
                hard_max=2000.0,
            ),
            Param(
                "discharge_coefficient",
                "Discharge coefficient of the orifice.",
                symbol="C_D",
                hard_min=0.3,
                hard_max=1.0,
                default=0.61,
                default_reason="usual value of a sharp edged orifice in liquid",
            ),
            Param(
                "expansion_factor",
                "Factor for the compressibility of the fluid.",
                symbol="Y",
                hard_min=0.3,
                hard_max=1.0,
                default=1.0,
                default_reason="a liquid, which does not expand",
            ),
            Param(
                "cooling_load",
                "Capacity that this flow has to serve, for the check of the size.",
                unit="kW",
                symbol="Q_e",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "refrigeration_effect",
                "Refrigeration effect per kg, with the capacity.",
                unit="kJ/kg",
                symbol="q_e",
                required=False,
            ),
        ),
        outputs=(
            Output("mass_flow", "Flow through the orifice.", "kg/h", "m_r"),
            Output("volume_flow", "Flow by volume before the orifice.", "m**3/h", "Q_a"),
            Output("velocity", "Velocity in the orifice.", "m/s", "V_2"),
            Output("approach_factor", "Factor for the velocity of approach.", "1", "M"),
            Output(
                "flow_coefficient",
                "Flow coefficient, the discharge coefficient times the factor of approach.",
                "1",
                "K",
            ),
            Output("pressure_difference", "Pressure over the orifice.", "kPa", "ΔP"),
            Output("area", "Area of the orifice.", "mm**2", "A_2"),
            Output("needed_flow", "Flow that the capacity asks for.", "kg/h", "m_n"),
            Output("utilization", "Needed flow over the flow of the orifice.", "1", "u"),
        ),
        formulas=(
            "A_2 = π·d_2²/4, β = d_2/d_1",
            "M = 1/√(1 − β⁴)",
            "K = C_D·M",
            "ΔP = P_1 − P_2",
            "m_r = K·ρ_1·Y·A_2·√(2·ΔP/ρ_1)",
            "V_2 = m_r/(ρ_1·A_2)",
            "m_n = Q_e/q_e",
        ),
        assumptions=(
            "Steady flow of one phase before the orifice.",
            (
                "The density before the orifice counts for the whole flow; the factor Y carries what the expansion "
                "changes."
            ),
        ),
        limitations=(
            (
                "Refrigerant that flashes in the orifice no longer follows this equation. The liquid stays liquid in "
                "a metastable state through a short orifice, which is why the single-phase form still fits "
                "measurements; with a long passage or much flash gas the flow is lower."
            ),
            (
                "The discharge coefficient belongs to the shape of the orifice and to the Reynolds number. Take it "
                "from the maker or from a test."
            ),
            (
                "The factor Y is 1 for a liquid. For a vapour it has to come from the ratio of the pressures and of "
                "the specific heats."
            ),
            (
                "A valve is not a fixed orifice: its area changes with the superheat. Use mechanical/N-8108 for the "
                "force balance."
            ),
        ),
        sources=(NPTEL_EXPANSION,),
        related=(
            "mechanical/N-8106",
            "mechanical/N-8108",
            "mechanical/F-1203",
        ),
        formula=_formula,
    )
)

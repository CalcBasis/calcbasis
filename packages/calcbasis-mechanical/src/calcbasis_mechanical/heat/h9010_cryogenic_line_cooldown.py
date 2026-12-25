"""mechanical/H-9010 — cooldown and losses of a cryogenic transfer line."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import own, positive, scope_error
from ._cryogenic import MATERIAL, NIST_SOLIDS, has_heat, heat_integral, integral, kelvin, need_material, specific_heat

CALC_ID = "mechanical/H-9010"


COOLDOWN = own(
    "Heat balance of a line that is cooled by evaporating liquid",
    "Derived from the balance of energy, with three assumptions for the temperature at which the vapour leaves.",
)


def _formula(v, ctx):
    name, cold, warm, latent = v["material"], v["liquid_temperature"], v["start_temperature"], v["latent_heat"] * 1e3
    need_material(CALC_ID, ctx, name, cold, warm)
    if not has_heat(name, cold):
        raise scope_error(
            CALC_ID, f"the source has no specific heat of {name} from {cold:.4g} K on.", "Choose another material."
        )
    if 2.0 * v["wall"] > v["outer_diameter"]:
        raise scope_error(CALC_ID, "the wall is thicker than half the diameter.", "Check the pipe.")
    length, vapor_heat = v["length"], v["vapor_specific_heat"]
    section = math.pi * (v["outer_diameter"] - v["wall"]) * v["wall"] / 1e6
    mass = section * length * v["density"] + v["fittings_mass"]
    stored = mass * heat_integral(name, cold, warm)
    mixed = integral(lambda t: specific_heat(name, t) / (latent + vapor_heat * (t - cold)), cold, warm)
    leak = v["heat_leak"] * length
    out = {
        "cold_mass": mass,
        "heat_stored": stored / 1e6,
        "liquid_least": stored / (latent + vapor_heat * (warm - cold)),
        "liquid_mixed": mass * mixed,
        "liquid_most": stored / latent,
        "pipe_content_share": vapor_heat * (warm - cold) / latent,
        "service_heat": leak,
        "service_vapor": leak / latent * 3600.0,
    }
    if v["flow"] is not None:
        per_mass = leak / (v["flow"] / 3600.0)
        heat = v["liquid_specific_heat"]
        if heat is None and v["subcooling"] > 0.0:
            raise CalcError(
                "missing_input", f"{CALC_ID}: subcooling needs liquid_specific_heat.", hint="Give both or none."
            )
        spare = v["subcooling"] * (heat or 0.0)
        share = max(per_mass - spare, 0.0) / latent
        if share >= 1.0:
            raise scope_error(CALC_ID, "all liquid evaporates on the way.", "Raise the flow or lower the heat leak.")
        out["vapor_share"] = share
        if heat is not None:
            out["temperature_rise"] = min(per_mass / heat, v["subcooling"])
        if share > 0.01:
            ctx.warn("much_vapor", "More than 1 % of the mass is vapour at the end: a large share of the volume.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cryogenic transfer line: liquid to cool it down and loss in service",
        version="1.0.0",
        summary=(
            "Liquid that a warm line for liquid nitrogen, LNG, oxygen or hydrogen uses until it is cold, between "
            "the best and the worst use of the cold vapour, and the vapour or temperature rise that its heat leak "
            "causes in service."
        ),
        keywords=(
            "transfer line cooldown",
            "cryogenic pipe chilldown liquid consumption",
            "vacuum jacketed pipe heat leak",
            "liquid nitrogen line loss",
            "LNG line cooldown",
            "低温管道预冷",
            "预冷耗液量",
            "真空绝热管漏热",
            "液氮管道损失",
            "LNG 管道预冷",
        ),
        inputs=(
            MATERIAL,
            positive("outer_diameter", "Outer diameter of the inner pipe.", "mm", "D"),
            positive("wall", "Wall of the inner pipe.", "mm", "s"),
            positive("length", "Length of the line.", "m", "L"),
            positive("density", "Density of the pipe material.", "kg/m**3", "ρ"),
            Param(
                "fittings_mass",
                "Mass of valves and fittings of the same material that also get cold.",
                unit="kg",
                symbol="m_f",
                hard_min=0.0,
                default=0.0,
                default_reason="bare pipe",
            ),
            kelvin("start_temperature", "Temperature of the warm line.", "T_h"),
            kelvin("liquid_temperature", "Temperature of the liquid.", "T_c"),
            positive("latent_heat", "Heat of evaporation.", "kJ/kg", "r"),
            positive("vapor_specific_heat", "Mean specific heat of the vapour.", "J/(kg*K)", "c_p"),
            Param(
                "heat_leak",
                "Heat leak of the cold line per length.",
                unit="W/m",
                symbol="q",
                hard_min=0.0,
                default=0.0,
                default_reason="left out",
            ),
            positive("flow", "Flow in service.", "kg/h", "m", required=False),
            positive(
                "liquid_specific_heat",
                "Specific heat of the liquid, for its temperature rise.",
                "J/(kg*K)",
                "c_l",
                required=False,
            ),
            Param(
                "subcooling",
                "Boiling point at the lowest pressure of the line less the temperature of the liquid at the inlet.",
                unit="delta_degC",
                symbol="Δt_s",
                hard_min=0.0,
                default=0.0,
                default_reason="liquid at its boiling point",
            ),
        ),
        outputs=(
            Output("cold_mass", "Mass that is cooled.", "kg", "m_p"),
            Output("heat_stored", "Heat to take out of it.", "MJ", "E"),
            Output("liquid_least", "Liquid used if the vapour leaves at the start temperature.", "kg", "m_1"),
            Output(
                "liquid_mixed",
                "Liquid used if the vapour leaves with the temperature that the pipe has at the time.",
                "kg",
                "m_2",
            ),
            Output("liquid_most", "Liquid used if the vapour leaves cold.", "kg", "m_3"),
            Output(
                "pipe_content_share", "Heat of the vapour from cold to warm over the heat of evaporation.", "1", "x_p"
            ),
            Output("service_heat", "Heat that leaks into the cold line.", "W", "Q"),
            Output("service_vapor", "Vapour made in service at most.", "kg/h", "m_v"),
            Output("vapor_share", "Share of the flow that is vapour at the end.", "1", "x_v"),
            Output("temperature_rise", "Warming of the liquid along the line, before it boils.", "delta_degC", "Δt"),
        ),
        formulas=(
            "m_p = π·(D − s)·s·L·ρ + m_f, E = m_p·∫c·dT from T_c to T_h",
            "m_1 = E/[r + c_p·(T_h − T_c)], m_3 = E/r",
            "m_2 = m_p·∫c·dT/[r + c_p·(T − T_c)] from T_c to T_h",
            "Q = q·L, m_v = Q/r",
            "Δt = min[Q/(m·c_l), Δt_s], x_v = max[Q/m − c_l·Δt_s, 0]/r",
        ),
        assumptions=(
            "The heat leak during cooldown and the jacket are left out: slow cooldown takes more liquid.",
            "The filling of the cold line comes on top.",
        ),
        limitations=(
            (
                "Cool down slowly: a pipe that gets cold at the bottom first bends upwards, and trapped liquid can "
                "surge."
            ),
            "Short lines come close to liquid_most, long ones to liquid_least.",
            "Vapour in the line raises the pressure loss far above that of the liquid.",
        ),
        sources=(
            COOLDOWN,
            NIST_SOLIDS,
        ),
        related=(
            "mechanical/H-9006",
            "mechanical/H-9001",
            "mechanical/H-9003",
            "mechanical/P-423",
        ),
        formula=_formula,
    )
)

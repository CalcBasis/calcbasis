"""mechanical/H-2301 — amount of phase change material."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import PCM_HANDBOOK, own, positive, scope_error, temperature

CALC_ID = "mechanical/H-2301"


PCM_STORE = own(
    "Heat content of a material that melts", "Derived from the balance of energy; all properties are inputs."
)


def _formula(v, ctx):
    if (v["heat"] is None) == (v["mass"] is None):
        raise CalcError("missing_input", f"{CALC_ID}: give either heat or mass.", hint="The other one is computed.")
    low, melt, high = v["low_temperature"], v["melting_temperature"], v["high_temperature"]
    if not low <= melt <= high:
        raise scope_error(
            CALC_ID,
            "the melting temperature lies outside the two temperatures.",
            "Without a change of phase use mechanical/H-2305.",
        )
    parts = (
        v["specific_heat_solid"] * (melt - low) / 1e6,
        v["usable_share"] * v["latent_heat"] / 1e3,
        v["specific_heat_liquid"] * (high - melt) / 1e6,
    )  # MJ/kg
    mass = v["mass"] if v["mass"] is not None else v["heat"] / sum(parts)
    solid, liquid = 1000.0 * mass / v["density_solid"], 1000.0 * mass / v["density_liquid"]
    container = max(solid, liquid) / (1.0 - v["free_space"])
    heat = mass * sum(parts)
    return {
        "mass_needed": mass,
        "heat_stored": heat,
        "latent_share": parts[1] / sum(parts),
        "solid_part": mass * parts[0],
        "latent_part": mass * parts[1],
        "liquid_part": mass * parts[2],
        "solid_volume": solid,
        "liquid_volume": liquid,
        "container_volume": container,
        "volume_change": v["density_solid"] / v["density_liquid"] - 1.0,
        "energy_density": 1000.0 * heat / container,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Phase change material: amount, heat stored and volume",
        version="1.0.0",
        summary=(
            "Mass and volume of a material that melts and freezes to hold an amount of heat between two "
            "temperatures, or the heat that a mass holds, split into solid, melting and liquid, with room for its "
            "expansion: paraffin, salt hydrates, ice stores."
        ),
        keywords=(
            "phase change material sizing",
            "PCM heat storage capacity",
            "latent heat storage",
            "paraffin thermal storage",
            "ice storage capacity",
            "相变材料用量",
            "相变蓄热",
            "潜热蓄热量",
            "石蜡蓄热",
            "冰蓄冷量",
        ),
        inputs=(
            positive("heat", "Heat to be stored; gives the mass.", "MJ", "Q", required=False),
            positive("mass", "Mass of the material; gives the heat.", "kg", "m", required=False),
            temperature("low_temperature", "Lowest temperature of the material.", "t_1"),
            temperature("melting_temperature", "Melting temperature.", "t_m"),
            temperature("high_temperature", "Highest temperature of the material.", "t_2"),
            positive("latent_heat", "Latent heat of fusion.", "kJ/kg", "r"),
            positive("specific_heat_solid", "Specific heat of the solid.", "J/(kg*K)", "c_s"),
            positive("specific_heat_liquid", "Specific heat of the liquid.", "J/(kg*K)", "c_l"),
            positive("density_solid", "Density of the solid.", "kg/m**3", "ρ_s"),
            positive("density_liquid", "Density of the liquid.", "kg/m**3", "ρ_l"),
            positive(
                "usable_share",
                "Share of the material that melts and freezes in each cycle.",
                "1",
                "x_u",
                hard_max=1.0,
                default=1.0,
                default_reason="all of it",
            ),
            Param(
                "free_space",
                "Share of the container kept free above the larger volume.",
                unit="1",
                symbol="x_g",
                hard_min=0.0,
                hard_max=0.9,
                default=0.0,
                default_reason="no gas space",
            ),
        ),
        outputs=(
            Output("mass_needed", "Mass of the material.", "kg", "m_x"),
            Output("heat_stored", "Heat stored between the two temperatures.", "MJ", "Q_x"),
            Output("latent_share", "Share of the latent heat in it.", "1", "x_r"),
            Output("solid_part", "Heat to warm the solid to its melting point.", "MJ", "Q_s"),
            Output("latent_part", "Heat to melt it.", "MJ", "Q_r"),
            Output("liquid_part", "Heat to warm the liquid above it.", "MJ", "Q_l"),
            Output("solid_volume", "Volume when solid.", "L", "V_s"),
            Output("liquid_volume", "Volume when liquid.", "L", "V_l"),
            Output("container_volume", "Volume of the container.", "L", "V_c"),
            Output("volume_change", "Growth of the volume on melting.", "1", "x_V"),
            Output("energy_density", "Heat stored per volume of the container.", "MJ/m**3", "q_V"),
        ),
        formulas=(
            "q = c_s·(t_m − t_1) + x_u·r + c_l·(t_2 − t_m), m_x = Q/q or m, Q_x = m_x·q",
            "Q_s = m_x·c_s·(t_m − t_1), Q_r = m_x·x_u·r, Q_l = m_x·c_l·(t_2 − t_m), x_r = Q_r/Q_x",
            "V_s = m_x/ρ_s, V_l = m_x/ρ_l, x_V = ρ_s/ρ_l − 1",
            "V_c = max(V_s, V_l)/(1 − x_g), q_V = Q_x/V_c",
        ),
        assumptions=(
            "All of the material passes through the two temperatures and melts at one temperature.",
            "The part that does not change its phase is counted with its sensible heat only.",
        ),
        limitations=(
            (
                "How fast the heat goes in and out is another question: see mechanical/H-2303 for a plate and "
                "mechanical/H-2201 for a layer."
            ),
            "Salt hydrates separate and undercool: prove the usable share by cycling tests.",
        ),
        sources=(
            PCM_STORE,
            PCM_HANDBOOK,
        ),
        related=(
            "mechanical/H-2303",
            "mechanical/H-2305",
            "mechanical/H-2201",
        ),
        formula=_formula,
    )
)

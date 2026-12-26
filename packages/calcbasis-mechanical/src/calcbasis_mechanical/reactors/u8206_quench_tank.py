"""mechanical/U-8206 — quench tank for a reactor discharge."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import ZERO, fraction, missing, nonnegative, one_of, own, positive, scope_error, temperature
from ._thermal import PROPERTIES

CALC_ID = "mechanical/U-8206"


def _formula(v, ctx):
    mass, hot, cold = v["discharged_mass"], v["discharge_temperature"], v["quench_temperature"]
    if hot <= cold:
        raise scope_error(CALC_ID, "the discharge is not hotter than the cold liquid.", "Check the temperatures.")
    if v["vapour_share"] > 0.0 and v["latent_heat"] is None:
        raise missing(CALC_ID, "vapour needs its heat of condensation.", "Give latent_heat.")
    extra = v["reaction_heat"] + v["vapour_share"] * (v["latent_heat"] or 0.0)  # kJ/kg
    cp, cq = v["specific_heat"], v["quench_heat"]
    if one_of(CALC_ID, v, ("end_temperature", "quench_mass")) == "end_temperature":
        end = v["end_temperature"]
        if end <= cold:
            raise scope_error(CALC_ID, "the end temperature is not above that of the cold liquid.", "Raise it.")
        need = mass * (cp * (hot - end) + extra) / (cq * (end - cold))
        if need <= 0.0:
            raise scope_error(CALC_ID, "the discharge needs no cooling for this temperature.", "Lower end_temperature.")
    else:
        need = v["quench_mass"]
        end = cold + mass * (cp * (hot - cold) + extra) / (need * cq + mass * cp)
    cold_volume = need / v["quench_density"]
    liquid = cold_volume + mass / v["density"]
    tank = liquid / v["filling"]
    out = {
        "quench_result": need,
        "quench_volume": cold_volume,
        "temperature_mixed": end,
        "liquid_volume": liquid,
        "tank_volume": tank,
        "heat": need * cq * (end - cold) / 1000.0,
        "mass_ratio": need / mass,
    }
    if v["gas_pressure"] is not None:
        if v["filling"] == 1.0:
            raise scope_error(CALC_ID, "a closed tank cannot be filled up.", "Lower filling.")
        out["gas_end"] = v["gas_pressure"] * (tank - cold_volume) / (tank - liquid) * (end + ZERO) / (cold + ZERO)
    if end > hot:
        ctx.warn("hotter", "The mixture gets hotter than the discharge: use more cold liquid.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Quench tank for the discharge of a reactor: liquid and volume",
        version="1.0.0",
        summary=(
            "Cold liquid that a quench or catch tank must hold to cool the content dumped from a reactor and to "
            "condense its vapour, the size of the tank, the end temperature, and the gas pressure if the tank is "
            "closed."
        ),
        keywords=(
            "quench tank",
            "dump tank",
            "catch tank",
            "blowdown tank sizing",
            "emergency discharge",
            "passive quench",
            "急冷罐",
            "收集罐",
            "泄放收集",
            "紧急排放罐",
            "淬灭",
            "事故罐",
            "冷却水量",
        ),
        inputs=(
            positive("discharged_mass", "Mass of liquid and vapour that comes over.", "kg", "m_e"),
            temperature("discharge_temperature", "Temperature of the discharge.", "t_e"),
            *PROPERTIES,
            fraction(
                "vapour_share",
                "Share of this mass that arrives as vapour and condenses.",
                "x_v",
                required=False,
                default=0.0,
                default_reason="liquid only",
            ),
            positive("latent_heat", "Heat of condensation of the vapour.", "kJ/kg", "h_v", required=False),
            nonnegative(
                "reaction_heat",
                "Heat that the discharge can still release by reaction, per mass.",
                "kJ/kg",
                "q_r",
                required=False,
                default=0.0,
                default_reason="reaction stopped",
            ),
            temperature("quench_temperature", "Temperature of the cold liquid at the start.", "t_q"),
            positive(
                "quench_heat",
                "Specific heat capacity of the cold liquid.",
                "kJ/(kg*K)",
                "c_q",
                required=False,
                default=4.18,
                default_reason="water",
            ),
            positive(
                "quench_density",
                "Density of the cold liquid.",
                "kg/m**3",
                "ρ_q",
                required=False,
                default=1000.0,
                default_reason="water",
            ),
            temperature(
                "end_temperature",
                "Highest temperature allowed after mixing. Give this or the mass of cold liquid.",
                "t_a",
                required=False,
            ),
            positive("quench_mass", "Mass of cold liquid that is there.", "kg", "m_g", required=False),
            Param(
                "filling",
                "Highest share of the tank filled with liquid after the discharge.",
                unit="1",
                symbol="f_L",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                required=False,
                default=0.8,
                default_reason="choice of this calculation; leave more room for foam",
            ),
            positive(
                "gas_pressure",
                "Absolute pressure of the gas in a closed tank at the start, for the pressure at the end.",
                "bar",
                "p_1",
                required=False,
            ),
        ),
        outputs=(
            Output("quench_result", "Cold liquid.", "kg", "m_q"),
            Output("quench_volume", "Volume of the cold liquid.", "m**3", "V_q"),
            Output("temperature_mixed", "Temperature after mixing.", "degC", "t_x"),
            Output("liquid_volume", "Volume of the liquid after the discharge.", "m**3", "V_L"),
            Output("tank_volume", "Volume of the tank.", "m**3", "V_T"),
            Output("heat", "Heat that the cold liquid takes up.", "MJ", "Q"),
            Output("mass_ratio", "Cold liquid per mass of discharge.", "1", "f_m"),
            Output(
                "gas_end",
                "Absolute pressure of the gas that is squeezed and warmed in a closed tank, without vapour.",
                "bar",
                "p_2",
            ),
        ),
        formulas=(
            "m_q·c_q·(t_x − t_q) = m_e·[c_p·(t_e − t_x) + x_v·h_v + q_r]",
            "V_q = m_q/ρ_q, V_L = V_q + m_e/ρ, V_T = V_L/f_L",
            "Q = m_q·c_q·(t_x − t_q)/1000, f_m = m_q/m_e",
            "p_2 = p_1·(V_T − V_q)/(V_T − V_L)·T_x/T_q",
        ),
        assumptions=(
            "All vapour condenses and all liquid mixes. No heat is lost and the volumes add up.",
            "No heat of dilution or reaction between the two liquids.",
        ),
        limitations=(
            (
                "Vapour condenses fully only if it enters well below the surface through a sparger and the liquid "
                "stays well below its boiling point."
            ),
            (
                "Gas that does not condense passes through: a vented tank needs a vent for it, a closed one more "
                "pressure than given here."
            ),
            "The vapour pressure of the liquids comes on top of the gas pressure.",
            "Check that content and quench liquid may be mixed.",
            "This does not size the relief line, see S-7009.",
        ),
        sources=(
            own(
                "Heat and volume balance of the tank",
                "The heat of the discharge warms the cold liquid; the gas space shrinks by the volume that comes over.",
            ),
        ),
        related=(
            "mechanical/U-8107",
            "mechanical/U-8002",
        ),
        formula=_formula,
    )
)

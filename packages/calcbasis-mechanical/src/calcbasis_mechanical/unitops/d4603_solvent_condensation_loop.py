"""mechanical/D-4603 — solvent recovery from a closed nitrogen loop."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import BALANCE, positive, scope_error, share

CALC_ID = "mechanical/D-4603"


def _formula(v, ctx):
    pressure, condenser, gas_mass = v["absolute_pressure"], v["condenser_vapor_pressure"], v["gas_molar_mass"]
    if condenser >= pressure:
        raise scope_error(CALC_ID, "at this condenser temperature the solvent boils.", "Cool the condenser further.")
    ratio = v["solvent_molar_mass"] / gas_mass
    y2 = ratio * condenser / (pressure - condenser)
    leaving = v["dryer_saturation"] * v["dryer_vapor_pressure"]
    if leaving >= pressure:
        raise scope_error(CALC_ID, "the dryer would hold solvent vapour only.", "Lower the temperature or saturation.")
    y1 = ratio * leaving / (pressure - leaving)
    if y1 <= y2:
        raise scope_error(
            CALC_ID, "the gas from the dryer holds no more solvent than the condenser leaves in it.", "Cool further."
        )
    t1, t2 = v["dryer_outlet_temperature"], v["condenser_temperature"]
    if t2 >= t1:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the condenser must be colder than the dryer.", hint="Check both temperatures."
        )
    solvent = v["solvent_evaporation"]
    gas = solvent / (y1 - y2)
    cg, cv = v["gas_specific_heat"] / 1000.0, v["vapor_specific_heat"] / 1000.0
    sensible = gas * (cg + y1 * cv) * (t1 - t2) / 3600.0
    latent = solvent * v["latent_heat"] / 3600.0
    return {
        "gas_flow": gas,
        "loading_in": y1,
        "loading_out": y2,
        "recovery_per_pass": 1.0 - y2 / y1,
        "condenser_duty": sensible + latent,
        "latent_duty": latent,
        "sensible_duty": sensible,
        "volume_share_out": condenser / pressure,
        "purge_loss": v["purge_flow"] * y2,
        "recovered_solvent": max(solvent - v["purge_flow"] * y2, 0.0),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Solvent recovery in a closed drying loop: gas flow and condenser",
        version="1.0.0",
        summary=(
            "Inert gas to circulate and condenser duty when solvent from a dryer is condensed out of a closed "
            "nitrogen loop, with the solvent left in the gas and lost with the purge."
        ),
        keywords=(
            "solvent recovery dryer",
            "closed loop drying",
            "nitrogen loop dryer",
            "solvent condenser",
            "inert gas drying",
            "溶剂回收",
            "闭路循环干燥",
            "氮气循环干燥",
            "溶剂冷凝器",
            "惰性气体干燥",
        ),
        inputs=(
            positive("solvent_evaporation", "Solvent evaporated in the dryer.", "kg/h", "m_v"),
            positive("solvent_molar_mass", "Molar mass of the solvent.", "g/mol", "M_v"),
            positive(
                "gas_molar_mass",
                "Molar mass of the inert gas.",
                "g/mol",
                "M_g",
                required=False,
                default=28.0134,
                default_reason="nitrogen",
            ),
            Param(
                "absolute_pressure",
                "Absolute pressure in the loop.",
                unit="kPa",
                symbol="p",
                required=False,
                default=101.325,
                default_reason="atmospheric pressure",
                hard_min=1.0,
                hard_max=1000.0,
            ),
            Param(
                "dryer_outlet_temperature",
                "Temperature of the gas behind the dryer.",
                unit="degC",
                symbol="t_1",
                hard_min=-100.0,
                hard_max=300.0,
            ),
            positive("dryer_vapor_pressure", "Vapour pressure of the solvent at that temperature.", "kPa", "p_1"),
            share("dryer_saturation", "Saturation of the gas behind the dryer.", "φ_1", hard_min_exclusive=True),
            Param(
                "condenser_temperature",
                "Temperature of the gas behind the condenser.",
                unit="degC",
                symbol="t_2",
                hard_min=-150.0,
                hard_max=200.0,
            ),
            positive("condenser_vapor_pressure", "Vapour pressure of the solvent at that temperature.", "kPa", "p_2"),
            positive("latent_heat", "Heat of condensation of the solvent.", "kJ/kg", "r_v"),
            positive(
                "gas_specific_heat",
                "Specific heat of the inert gas.",
                "J/(kg*K)",
                "c_g",
                required=False,
                default=1040.0,
                default_reason="nitrogen",
            ),
            positive(
                "vapor_specific_heat",
                "Specific heat of the solvent vapour.",
                "J/(kg*K)",
                "c_v",
                required=False,
                default=1500.0,
                default_reason="typical of organic vapours",
            ),
            Param(
                "purge_flow",
                "Inert gas purged from the loop behind the condenser.",
                unit="kg/h",
                symbol="G_p",
                required=False,
                default=0.0,
                default_reason="tight loop",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("gas_flow", "Inert gas to circulate.", "kg/h", "G"),
            Output("loading_in", "Solvent per kg of inert gas before the condenser.", "1", "Y_1"),
            Output("loading_out", "Solvent per kg of inert gas behind the condenser.", "1", "Y_2"),
            Output("recovery_per_pass", "Share of the vapour that condenses in one pass.", "1", "y_c"),
            Output("condenser_duty", "Duty of the condenser.", "kW", "q"),
            Output("latent_duty", "Part of it that condenses the solvent.", "kW", "q_l"),
            Output("sensible_duty", "Part of it that cools the gas and the vapour.", "kW", "q_s"),
            Output("volume_share_out", "Volume share of the solvent behind the condenser.", "1", "z_2"),
            Output("purge_loss", "Solvent lost with the purge.", "kg/h", "m_p"),
            Output("recovered_solvent", "Solvent recovered as liquid.", "kg/h", "m_r"),
        ),
        formulas=(
            "Y_2 = (M_v/M_g)·p_2/(p − p_2), Y_1 = (M_v/M_g)·φ_1·p_1/(p − φ_1·p_1)",
            "G = m_v/(Y_1 − Y_2), y_c = 1 − Y_2/Y_1",
            "q_l = m_v·r_v/3600",
            "q_s = G·(c_g/1000 + Y_1·c_v/1000)·(t_1 − t_2)/3600, q = q_l + q_s",
            "z_2 = p_2/p, m_p = G_p·Y_2, m_r = m_v − m_p",
        ),
        assumptions=(("The gas leaves the condenser saturated with solvent. Gas and vapour are ideal gases."),),
        limitations=(
            ("Fog that passes the condenser carries more solvent than the equilibrium; fit a demister."),
            (
                "Keep the oxygen of the loop below the limit for the solvent and watch it; without inert gas see "
                "mechanical/D-4602."
            ),
            ("Water in the product also condenses and can freeze on a cold condenser."),
        ),
        sources=(BALANCE,),
        related=(
            "mechanical/D-4602",
            "mechanical/D-2309",
            "mechanical/D-4101",
        ),
        formula=_formula,
    )
)

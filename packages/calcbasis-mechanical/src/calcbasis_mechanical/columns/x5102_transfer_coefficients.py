"""mechanical/X-5102 — conversion of mass transfer coefficients."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import R_GAS, ZERO, fraction, inner_fraction, one_of, own, positive, value_error

CALC_ID = "mechanical/X-5102"


FORMS = own(
    "Forms of a mass transfer coefficient",
    "Derived from the same molar flux written with different driving forces, for an ideal gas; the drift factor is the "
    "log mean of the resting component in the film model.",
)
GAS = ("velocity_coefficient", "fraction_coefficient", "pressure_coefficient")


def _formula(v, ctx):
    name = one_of(CALC_ID, v, *GAS, "liquid_velocity_coefficient", "liquid_fraction_coefficient")
    value = v[name]
    if name not in GAS:
        c = v["liquid_concentration"]
        speed = value if name == "liquid_velocity_coefficient" else value / c
        return {"k_velocity": speed, "k_fraction": speed * c}
    pascal = 1000.0 * v["pressure"]
    c = pascal / (R_GAS * (v["temperature"] + ZERO))
    share = {GAS[0]: value * c, GAS[1]: value, GAS[2]: value * pascal}[name]
    out = {"k_velocity": share / c, "k_fraction": share, "k_pressure": share / pascal, "gas_concentration": c}
    bulk, surface = v["solute_bulk"], v["solute_interface"]
    if (bulk is None) != (surface is None):
        raise CalcError(
            "missing_input", f"{CALC_ID}: the drift needs solute_bulk and solute_interface.", hint="Give both or none."
        )
    if bulk is not None:
        if surface >= 1.0:
            raise value_error(CALC_ID, "at the interface there must be some resting gas.", "Check solute_interface.")
        gap = bulk - surface
        drift = math.log((1.0 - surface) / (1.0 - bulk)) / gap if abs(gap) > 1e-7 else 1.0 / (1.0 - bulk)
        out.update(drift_factor=drift, k_counter=share / drift)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Conversion of mass transfer coefficients: velocity, mole fraction and pressure basis",
        version="1.0.0",
        summary=(
            "A mass transfer coefficient of the gas or of the liquid film in its usual forms, for driving forces "
            "in concentration, mole fraction and partial pressure, with the correction for a resting gas."
        ),
        keywords=(
            "convert mass transfer coefficient",
            "kc to ky",
            "kG to kc",
            "kL to kx",
            "film mass transfer coefficient units",
            "log mean inert pressure correction",
            "equimolar counterdiffusion coefficient",
            "传质系数换算",
            "气膜传质系数",
            "液膜传质系数",
            "传质分系数单位",
            "漂流因子",
        ),
        inputs=(
            positive(
                "velocity_coefficient",
                "Gas film: coefficient k_c for a difference of concentration.",
                "m/s",
                "k_c",
                required=False,
            ),
            positive(
                "fraction_coefficient",
                "Gas film: coefficient k_y for a difference of mole fraction.",
                "mol/(m**2*s)",
                "k_y",
                required=False,
            ),
            positive(
                "pressure_coefficient",
                "Gas film: coefficient k_G for a difference of partial pressure.",
                "mol/(m**2*s*Pa)",
                "k_G",
                required=False,
            ),
            positive(
                "liquid_velocity_coefficient",
                "Liquid film: coefficient k_L for a difference of concentration.",
                "m/s",
                "k_L",
                required=False,
            ),
            positive(
                "liquid_fraction_coefficient",
                "Liquid film: coefficient k_x for a difference of mole fraction.",
                "mol/(m**2*s)",
                "k_x",
                required=False,
            ),
            Param(
                "temperature",
                "Temperature of the gas.",
                unit="degC",
                symbol="t",
                hard_min=-200.0,
                hard_max=2000.0,
                default=25.0,
                default_reason="room temperature",
            ),
            positive(
                "pressure",
                "Absolute total pressure of the gas.",
                "kPa",
                "P",
                default=101.325,
                default_reason="normal atmosphere",
            ),
            inner_fraction("solute_bulk", "Mole fraction of the solute in the bulk of the gas.", "y_b", required=False),
            fraction(
                "solute_interface", "Mole fraction of the solute in the gas at the interface.", "y_i", required=False
            ),
            positive(
                "liquid_concentration",
                "Moles per volume of the liquid.",
                "mol/m**3",
                "c_L",
                default=55345.0,
                default_reason="water at 25 °C",
            ),
        ),
        outputs=(
            Output("k_velocity", "Coefficient for a difference of concentration in the film given.", "m/s", "k_cu"),
            Output(
                "k_fraction", "Coefficient for a difference of mole fraction in the film given.", "mol/(m**2*s)", "k_yu"
            ),
            Output(
                "k_pressure", "Gas film: coefficient for a difference of partial pressure.", "mol/(m**2*s*Pa)", "k_Gu"
            ),
            Output("gas_concentration", "Moles per volume of the gas.", "mol/m**3", "c_G"),
            Output("drift_factor", "Gas film: P over the log mean pressure of the resting gas.", "1", "f_D"),
            Output("k_counter", "Gas film: coefficient k_y for equimolar counterdiffusion.", "mol/(m**2*s)", "k_y0"),
        ),
        formulas=(
            "c_G = P/(R·T)",
            "gas film: k_y = k_c·c_G = k_G·P",
            "liquid film: k_x = k_L·c_L",
            "f_D = ln[(1 − y_i)/(1 − y_b)]/(y_b − y_i), and 1/(1 − y_b) for y_i = y_b",
            "k_y0 = k_y/f_D",
        ),
        assumptions=(
            "The gas is ideal.",
            (
                "One solute diffuses through a gas or liquid that rests, as in absorption; the correction leads to "
                "the coefficient for equal flows both ways, as in distillation."
            ),
        ),
        limitations=(
            (
                "Overall coefficients K_y, K_x add the resistances of both films with the slope of the equilibrium "
                "line; they are not converted here."
            ),
            "Coefficients times area per volume (k·a) convert in the same way.",
            "Below 5 % of solute the correction is small.",
        ),
        sources=(FORMS,),
        related=(
            "mechanical/S-4107",
            "mechanical/X-5110",
            "mechanical/X-5203",
            "mechanical/S-5008",
        ),
        formula=_formula,
    )
)

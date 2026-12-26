"""mechanical/X-5110 — transfer units from a test of a packed column."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import fraction, own, positive, scope_error, value_error

CALC_ID = "mechanical/X-5110"


TEST = own(
    "Transfer units from end compositions with straight lines",
    "Derived by integration of the balance over the height with straight operating and equilibrium lines.",
)


def _formula(v, ctx):
    gas, solvent, slope = v["gas_flow"], v["liquid_flow"], v["equilibrium_slope"]
    y1, y2, x2 = v["gas_bottom"], v["gas_top"], v["liquid_top"]
    if abs(y1 - y2) < 1e-15:
        raise value_error(CALC_ID, "the gas does not change.", "Check gas_bottom and gas_top.")
    x1 = x2 + gas * (y1 - y2) / solvent
    if x1 < 0.0:
        raise value_error(CALC_ID, "the gas takes up more than the liquid brings.", "Check flows and contents.")
    bottom, top = y1 - slope * x1, y2 - slope * x2
    if bottom * (y1 - y2) <= 0.0 or top * (y1 - y2) <= 0.0:
        raise scope_error(
            CALC_ID,
            "the contents pass the equilibrium, which no column does.",
            "Check the slope of the equilibrium line, the flows and the samples.",
        )
    ratio = bottom / top
    mean = (bottom - top) / math.log(ratio) if abs(ratio - 1.0) > 1e-7 else 0.5 * (bottom + top)
    units = (y1 - y2) / mean
    height, factor = v["packed_height"] / units, solvent / (slope * gas)
    volumetric = gas / (math.pi / 4.0 * v["column_diameter"] ** 2 * height)
    out = {
        "gas_units": units,
        "gas_unit_height": height,
        "liquid_unit_height": factor * height,
        "volumetric_coefficient": volumetric,
        "mean_driving_force": abs(mean),
        "liquid_bottom_balance": x1,
        "absorption_factor": factor,
    }
    if v["pressure"] is not None:
        out["pressure_coefficient"] = volumetric / v["pressure"]
    if v["liquid_bottom"] is not None:
        error = solvent * (v["liquid_bottom"] - x2) / (gas * (y1 - y2)) - 1.0
        out["balance_error"] = error
        if abs(error) > 0.1:
            ctx.warn("balance", "Gas and liquid differ by more than 10 % in the solute moved.")
    if min(abs(bottom) / max(y1, slope * x1), abs(top) / max(y2, slope * x2)) < 0.05:
        ctx.warn("near_equilibrium", "One end is close to equilibrium: the result depends on small errors.")
    if max(y1, y2) > 0.1:
        ctx.warn("concentrated", "Above 10 % of solute the lines are curved: this is only an estimate.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Height of a transfer unit and volumetric coefficient from a column test",
        version="1.0.0",
        summary=(
            "Number and height of the transfer units and the volumetric mass transfer coefficient of a packed "
            "absorber or stripper from the measured contents of gas and liquid at both ends."
        ),
        keywords=(
            "HTU from test data",
            "measured mass transfer coefficient packed column",
            "KGa from experiment",
            "number of transfer units from compositions",
            "log mean driving force absorption",
            "absorption column experiment",
            "传质单元高度测定",
            "体积传质系数测定",
            "吸收实验",
            "对数平均推动力",
            "总传质系数",
            "传质单元数",
        ),
        inputs=(
            positive("packed_height", "Height of the packing.", "m", "Z"),
            positive("column_diameter", "Inner diameter of the column.", "m", "D"),
            positive("gas_flow", "Molar flow of the gas.", "kmol/h", "G"),
            positive("liquid_flow", "Molar flow of the liquid.", "kmol/h", "L"),
            positive("equilibrium_slope", "Slope m of the equilibrium line y = m·x.", "1", "m"),
            fraction("gas_bottom", "Mole fraction of the solute in the gas at the bottom, where it enters.", "y_1"),
            fraction("gas_top", "Mole fraction of the solute in the gas at the top, where it leaves.", "y_2"),
            fraction(
                "liquid_top",
                "Mole fraction of the solute in the liquid at the top, where it enters.",
                "x_2",
                default=0.0,
                default_reason="clean liquid",
            ),
            fraction(
                "liquid_bottom",
                "Measured mole fraction of the solute in the liquid at the bottom, for a check of the balance.",
                "x_1",
                required=False,
            ),
            positive(
                "pressure", "Absolute pressure, for the coefficient on partial pressure.", "kPa", "P", required=False
            ),
        ),
        outputs=(
            Output("gas_units", "Number of overall transfer units of the gas.", "1", "N_OG"),
            Output("gas_unit_height", "Height of an overall transfer unit of the gas.", "m", "H_OG"),
            Output("liquid_unit_height", "Height of an overall transfer unit of the liquid.", "m", "H_OL"),
            Output(
                "volumetric_coefficient",
                "Overall coefficient of the gas times area per volume, for mole fractions.",
                "kmol/(m**3*hour)",
                "K_ya",
            ),
            Output(
                "pressure_coefficient", "The same coefficient for partial pressures.", "kmol/(m**3*hour*kPa)", "K_Ga"
            ),
            Output("mean_driving_force", "Log mean of the distance from equilibrium in the gas.", "1", "Δy_m"),
            Output(
                "liquid_bottom_balance",
                "Mole fraction in the liquid at the bottom that the balance gives.",
                "1",
                "x_1b",
            ),
            Output(
                "balance_error",
                "Solute that the liquid takes up as measured over that which the gas loses, less 1.",
                "1",
                "e_b",
            ),
            Output("absorption_factor", "Absorption factor L/(m·G).", "1", "A"),
        ),
        formulas=(
            "x_1b = x_2 + G·(y_1 − y_2)/L",
            "Δy_1 = y_1 − m·x_1b, Δy_2 = y_2 − m·x_2, Δy_m = (Δy_1 − Δy_2)/ln(Δy_1/Δy_2)",
            "N_OG = (y_1 − y_2)/Δy_m, H_OG = Z/N_OG, H_OL = A·H_OG",
            "A = L/(m·G), K_ya = 4·G/(π·D²·H_OG), K_Ga = K_ya/P",
            "e_b = L·(x_1 − x_2)/[G·(y_1 − y_2)] − 1",
        ),
        assumptions=(
            "Dilute solute, below about 5 %, so that the flows and lines are straight.",
            "Plug flow of gas and liquid against each other; constant temperature.",
        ),
        limitations=(
            (
                "Close to equilibrium at one end a small error of the analysis changes the result a lot: the "
                "calculation warns."
            ),
            "A balance error above some 10 % means that the samples or the flows are wrong.",
            "End effects below and above the packing are counted as packing; test two heights to separate them.",
            "The coefficient changes with the loads of gas and liquid.",
        ),
        sources=(TEST,),
        related=(
            "mechanical/S-4107",
            "mechanical/S-4108",
            "mechanical/X-5102",
            "mechanical/X-7301",
        ),
        formula=_formula,
    )
)

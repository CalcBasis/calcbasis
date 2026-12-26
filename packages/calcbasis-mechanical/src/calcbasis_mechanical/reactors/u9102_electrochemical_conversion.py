"""mechanical/U-9102 — conversion of an electrochemical reactor at the limiting current."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import missing, one_of, own, positive
from ._electrochemistry import FARADAY, REACTOR_PAPER

CALC_ID = "mechanical/U-9102"


def _formula(v, ctx):
    batch = v["reactor"] == "batch"
    if batch and (v["volume"] is None or v["time"] is None):
        raise missing(CALC_ID, "a batch needs its volume and time.", "Give volume and time.")
    if not batch and v["flow"] is None:
        raise missing(CALC_ID, "a reactor with flow needs the flow.", "Give flow.")
    # transfer units per area of electrode
    each = 3600.0 * v["mass_transfer"] * (v["time"] / v["volume"] if batch else 1.0 / v["flow"])
    if one_of(CALC_ID, v, ("electrode_area", "conversion")) == "conversion":
        x = v["conversion"]
        units = x / (1.0 - x) if v["reactor"] == "stirred" else -math.log1p(-x)
        area = units / each
    else:
        area = v["electrode_area"]
        units = each * area
        x = units / (1.0 + units) if v["reactor"] == "stirred" else -math.expm1(-units)
    first = v["electrons"] * FARADAY * v["mass_transfer"] * v["concentration"]
    out = {
        "conversion_result": x,
        "area_result": area,
        "concentration_end": v["concentration"] * (1.0 - x),
        "current_start": first * area,
        "current_end": first * (1.0 - x) * area,
        "density_start": first,
        "density_end": first * (1.0 - x),
        "transfer_units": units,
    }
    charge = v["electrons"] * FARADAY * v["concentration"] * x / 3600.0
    if batch:
        out["charge"] = charge * v["volume"]
    else:
        out["current_total"] = charge * v["flow"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Electrochemical reactor at the limiting current: conversion",
        version="1.0.0",
        summary=(
            "Conversion in a batch, plug flow or stirred electrochemical reactor whose reaction is limited by the "
            "transport to the electrode, with the limiting current at the start and at the end, or the electrode "
            "area for a wanted conversion."
        ),
        keywords=(
            "limiting current",
            "electrochemical reactor conversion",
            "mass transfer controlled electrolysis",
            "metal recovery electrolysis",
            "electrode area",
            "space velocity electrolysis",
            "极限电流",
            "电化学反应器",
            "传质控制电解",
            "电极面积",
            "金属回收",
            "电解转化率",
        ),
        inputs=(
            Param(
                "reactor",
                "Kind of reactor.",
                kind="choice",
                choices=("batch", "plug_flow", "stirred"),
                default="plug_flow",
                default_reason="usual for a flow through the gap between plates",
            ),
            positive("electrons", "Moles of electrons per mole of the reactant.", "1", "z"),
            positive("concentration", "Concentration of the reactant at the start or the inlet.", "mol/m**3", "C_0"),
            positive("mass_transfer", "Mass transfer coefficient at the electrode.", "m/s", "k_e"),
            positive(
                "electrode_area",
                "Area of the electrode. Give this or the wanted conversion.",
                "m**2",
                "A_g",
                required=False,
            ),
            Param(
                "conversion",
                "Wanted conversion of the reactant.",
                unit="1",
                symbol="X_g",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.9999,
                required=False,
            ),
            positive("flow", "Flow of the liquid, for the reactors with flow.", "m**3/h", "q", required=False),
            positive("volume", "Volume of the liquid, for the batch.", "m**3", "V", required=False),
            positive("time", "Time of the batch.", "h", "θ", required=False),
        ),
        outputs=(
            Output("conversion_result", "Conversion of the reactant.", "1", "X"),
            Output("area_result", "Area of the electrode.", "m**2", "A_e"),
            Output("concentration_end", "Concentration at the end or the outlet.", "mol/m**3", "C_e"),
            Output("current_start", "Limiting current at the concentration of the start or the inlet.", "A", "I_0"),
            Output(
                "current_end", "Limiting current at the end; in the stirred reactor the working current.", "A", "I_e"
            ),
            Output("density_start", "Limiting current density at the start or the inlet.", "A/m**2", "j_0"),
            Output("density_end", "Limiting current density at the end or the outlet.", "A/m**2", "j_e"),
            Output("charge", "Charge for the conversion, in a batch.", "A*h", "Q"),
            Output("current_total", "Total current, with flow.", "A", "I_t"),
            Output("transfer_units", "Number of transfer units.", "1", "x"),
        ),
        formulas=(
            "x = k_e·A_e·θ·3600/V (batch), 3600·k_e·A_e/q (flow)",
            "X = 1 − exp(−x) (batch, plug flow), x/(1 + x) (stirred), C_e = C_0·(1 − X)",
            "j_0 = z·F·k_e·C_0, j_e = z·F·k_e·C_e, I = j·A_e",
            "I_t = z·F·q·C_0·X/3600, Q = z·F·V·C_0·X/3600",
        ),
        assumptions=(
            (
                "Every molecule that reaches the electrode reacts: the potential holds the limiting current over the "
                "whole electrode."
            ),
            "Constant volume, constant transfer coefficient, one reaction of the reactant.",
        ),
        limitations=(
            (
                "With a constant current above the limiting one the rest goes into side reactions such as hydrogen; "
                "the current efficiency falls."
            ),
            "Take the transfer coefficient from tests or a correlation for the cell.",
            "Gas bubbles and rough deposits change the transfer.",
        ),
        sources=(
            own("Mass balance with transport to the electrode as the rate", "Integrated for the three ideal reactors."),
            REACTOR_PAPER,
        ),
        related=(
            "mechanical/U-9101",
            "mechanical/U-9105",
            "mechanical/U-3101",
        ),
        formula=_formula,
    )
)

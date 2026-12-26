"""mechanical/U-9104 — electrolysis with a recirculated tank."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import one_of, own, positive
from ._electrochemistry import FARADAY, REACTOR_PAPER

CALC_ID = "mechanical/U-9104"


def _formula(v, ctx):
    flow, volume, start = v["flow"], v["volume"], v["concentration"]
    transfer = 3600.0 * v["mass_transfer"] * v["electrode_area"]  # m³/h
    units = transfer / flow
    share = -math.expm1(-units) if v["cell"] == "plug_flow" else units / (1.0 + units)
    speed = share * flow / volume
    if one_of(CALC_ID, v, ("conversion", "time")) == "conversion":
        x = v["conversion"]
        time = -math.log1p(-x) / speed
    else:
        time = v["time"]
        x = -math.expm1(-speed * time)
    out = {
        "conversion_result": x,
        "time_result": time,
        "concentration_end": start * (1.0 - x),
        "conversion_pass": share,
        "passes": flow * time / volume,
        "time_ratio": units / share,
    }
    if v["electrons"] is not None:
        first = v["electrons"] * FARADAY * share * flow * start / 3600.0
        out |= {
            "current_start": first,
            "current_end": first * (1.0 - x),
            "charge": v["electrons"] * FARADAY * volume * start * x / 3600.0,
        }
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Electrolysis with a recirculated tank: time and conversion",
        version="1.0.0",
        summary=(
            "Conversion after a time, or the time for a conversion, when a solution is pumped from a tank through "
            "an electrochemical cell at the limiting current and back, with the current at the start and the "
            "charge."
        ),
        keywords=(
            "batch recirculation electrolysis",
            "electrochemical cell reservoir",
            "recirculated batch reactor",
            "metal recovery",
            "wastewater electrolysis time",
            "limiting current",
            "循环电解",
            "循环槽",
            "电解时间",
            "极限电流",
            "废水电解",
            "金属回收",
        ),
        inputs=(
            positive("concentration", "Concentration at the start.", "mol/m**3", "C_0"),
            positive("mass_transfer", "Mass transfer coefficient at the electrode.", "m/s", "k_m"),
            positive("electrode_area", "Area of the electrode.", "m**2", "A"),
            positive("flow", "Flow through the cell.", "m**3/h", "q"),
            positive("volume", "Volume of the solution in tank and pipes.", "m**3", "V"),
            Param(
                "cell",
                "Flow in the cell: plug flow or mixed.",
                kind="choice",
                choices=("plug_flow", "stirred"),
                default="plug_flow",
                default_reason="narrow channel",
            ),
            Param(
                "conversion",
                "Wanted conversion in the tank. Give this or the time.",
                unit="1",
                symbol="X_g",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.999999,
                required=False,
            ),
            positive("time", "Time of electrolysis.", "h", "θ_g", required=False),
            positive(
                "electrons", "Moles of electrons per mole that reacts, for the current.", "1", "z", required=False
            ),
        ),
        outputs=(
            Output("conversion_result", "Conversion in the tank.", "1", "X"),
            Output("time_result", "Time.", "h", "θ"),
            Output("concentration_end", "Concentration at the end.", "mol/m**3", "C"),
            Output("conversion_pass", "Conversion in one pass through the cell.", "1", "X_p"),
            Output("passes", "Volumes of the solution pumped through the cell.", "1", "N_V"),
            Output("time_ratio", "Time over that with an endless flow.", "1", "f_t"),
            Output("current_start", "Limiting current at the start.", "A", "I_0"),
            Output("current_end", "Limiting current at the end.", "A", "I_1"),
            Output("charge", "Charge used for the reaction.", "A*h", "Q"),
        ),
        formulas=(
            "X_p = 1 − exp(−3600·k_m·A/q) (plug flow), 3600·k_m·A/(q + 3600·k_m·A) (mixed)",
            "C = C_0·exp(−X_p·q·θ/V), X = 1 − C/C_0",
            "N_V = q·θ/V, f_t = 3600·k_m·A/(X_p·q)",
            "I_0 = z·F·X_p·q·C_0/3600, I_1 = I_0·C/C_0, Q = z·F·V·(C_0 − C)/3600",
        ),
        assumptions=(
            "The tank is mixed and holds nearly all of the solution, so the cell always works in a steady state.",
            (
                "The reaction runs at the limiting current all the time, no side reaction makes or uses up the "
                "substance."
            ),
        ),
        limitations=(
            (
                "With a current below the limiting current at the start the conversion rises slower, in a straight "
                "line with the time."
            ),
            (
                "A current above the limiting current goes into side reactions such as hydrogen or oxygen; the charge "
                "of the source is then higher than here."
            ),
            "A higher flow also raises the mass transfer coefficient; put it in anew.",
        ),
        sources=(
            REACTOR_PAPER,
            own("Mole balance of the tank", "The tank loses in each pass the share that the cell converts."),
        ),
        related=(
            "mechanical/U-9102",
            "mechanical/U-9101",
        ),
        formula=_formula,
    )
)

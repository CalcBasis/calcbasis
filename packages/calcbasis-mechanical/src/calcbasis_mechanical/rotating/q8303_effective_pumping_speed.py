"""mechanical/Q-8303 — effective pumping speed of a vacuum line."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import VACUUM, scope_error

CALC_ID = "mechanical/Q-8303"


def _formula(v, ctx):
    pump = v["pump_speed"] * v["pumps"]
    line = 1.0 / sum(1.0 / (row["parallel"] * row["conductance"]) for row in v["conductances"])
    speed = pump * line / (pump + line)
    out = {"effective_speed": speed, "line_conductance": line, "speed_share": speed / pump}
    if v["gas_load"] is not None:
        base = 1000.0 * v["base_pressure"]
        out["pump_pressure"] = base + 3600.0 * v["gas_load"] / pump
        out["vessel_pressure"] = base + 3600.0 * v["gas_load"] / speed
    if v["wanted_speed"] is not None:
        if v["wanted_speed"] >= pump:
            raise scope_error(
                CALC_ID, "no line gives more than the speed of the pump itself.", "Use a larger pump or more pumps."
            )
        out["needed_conductance"] = v["wanted_speed"] * pump / (pump - v["wanted_speed"])
    if speed < 0.5 * pump:
        ctx.warn(
            "line_limits",
            "The line takes more than half of the pump speed; a wider or shorter pipe helps more than a larger pump.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Effective pumping speed of a vacuum line",
        version="1.0.0",
        summary="Pumping speed that is left at a vessel after the pipes, valves and traps between it and the vacuum pump, with the pressure at the vessel for a gas load and the conductance needed for a wanted speed.",
        keywords=(
            "effective pumping speed",
            "vacuum conductance",
            "conductance in series",
            "vacuum line",
            "vacuum pump sizing",
            "有效抽速",
            "流导",
            "流导串联",
            "真空管道",
            "真空泵选型",
        ),
        inputs=(
            Param(
                "pump_speed",
                "Pumping speed at the inlet of one pump.",
                unit="m**3/h",
                symbol="S",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pumps",
                "Equal pumps side by side at the end of the line.",
                symbol="n",
                required=False,
                default=1.0,
                default_reason="one pump",
                hard_min=1.0,
                whole=True,
                hard_max=50.0,
            ),
            Param(
                "conductances",
                "Parts of the line in series, each with its conductance and how many of them lie side by side.",
                kind="table",
                fields=(
                    Param(
                        "conductance", "Conductance of one part.", unit="m**3/h", hard_min=0.0, hard_min_exclusive=True
                    ),
                    Param("parallel", "Equal parts side by side.", hard_min=1.0, whole=True),
                ),
                min_rows=1,
                max_rows=50,
            ),
            Param(
                "gas_load",
                "Gas from process, leaks and walls.",
                unit="Pa*m**3/s",
                symbol="Q_G",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "base_pressure",
                "Lowest pressure that the pump reaches.",
                unit="kPa",
                symbol="p_0",
                required=False,
                default=0.0,
                default_reason="far below the working pressure",
                hard_min=0.0,
            ),
            Param(
                "wanted_speed",
                "Speed wanted at the vessel.",
                unit="m**3/h",
                symbol="S_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("effective_speed", "Pumping speed at the vessel.", "m**3/h", "S_e"),
            Output("line_conductance", "Conductance of the whole line.", "m**3/h", "C_L"),
            Output("speed_share", "Share of the pump speed that reaches the vessel.", "1", "y_S"),
            Output("vessel_pressure", "Pressure at the vessel.", "Pa", "p_v"),
            Output("pump_pressure", "Pressure at the pump.", "Pa", "p_p"),
            Output("needed_conductance", "Line conductance for the wanted speed.", "m**3/h", "C_n"),
        ),
        formulas=(
            "1/C_L = Σ 1/(n_i·C_i)",
            "1/S_e = 1/(n·S) + 1/C_L, y_S = S_e/(n·S)",
            "p_p = p_0 + Q_G/(n·S), p_v = p_0 + Q_G/S_e",
            "C_n = S_w·n·S/(n·S − S_w)",
        ),
        assumptions=("Conductances and pump speed belong to the same gas, temperature and pressure range.",),
        limitations=(
            "In rough vacuum the conductance of a pipe grows with the pressure, so it must be taken at the working pressure.",
            "Short parts next to each other let more through than the sum of the reciprocals says.",
        ),
        sources=(VACUUM,),
        related=(),
        formula=_formula,
    )
)

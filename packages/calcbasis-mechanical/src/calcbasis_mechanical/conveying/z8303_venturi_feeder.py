"""mechanical/Z-8303 — venturi feeder of a pneumatic conveying line: throat and air pressure."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import VENTURI, scope_error

CALC_ID = "mechanical/Z-8303"


def _formula(v, ctx):
    flow, dense, pipe = v["air_flow"] / 3600.0, v["air_density"], v["pipe_diameter"] / 1000.0
    run = flow / (math.pi * pipe**2 / 4.0)
    loading = v["solids_flow"] / 3600.0 / (flow * dense)
    start = loading * dense * v["solids_speed_ratio"] * run**2  # Pa
    throat = math.sqrt(run**2 + 2.0 * (100.0 * v["back_pressure"] + start) / (dense * v["diffuser_efficiency"]))
    if throat > 150.0:
        raise scope_error(
            CALC_ID, f"the throat speed of {throat:.4g} m/s needs a gas dynamic design.", "Lower back_pressure."
        )
    supply = dense * throat**2 / (2.0 * v["nozzle_efficiency"])
    out = {
        "throat_speed": throat,
        "throat_diameter": 1000.0 * pipe * math.sqrt(run / throat),
        "supply_pressure": supply / 100.0,
        "pipe_speed": run,
        "start_pressure": start / 100.0,
        "loading": loading,
        "pressure_share": 100.0 * v["back_pressure"] / supply,
    }
    if v["blower_efficiency"] is not None:
        out["blower_power"] = flow * supply / 1000.0 / v["blower_efficiency"]
    if throat > 100.0:
        ctx.warn("fast_throat", "Above 100 m/s the density of the air changes: the result is a rough guide only.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Venturi feeder of a pneumatic conveying line: throat and air pressure",
        version="1.0.0",
        summary="Throat speed and diameter of a venturi that draws solids from an open hopper into a conveying line against a given back pressure, the air pressure it needs, and the blower power.",
        keywords=(
            "venturi feeder",
            "eductor",
            "injector feeder",
            "jet feeder",
            "back pressure",
            "throat",
            "文丘里加料器",
            "喷射加料",
            "引射器",
            "喉口",
            "背压",
            "气力输送",
        ),
        inputs=(
            Param(
                "air_flow",
                "Air flow at the state in the feeder.",
                unit="m**3/h",
                symbol="V_L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "air_density",
                "Air density in the feeder.",
                unit="kg/m**3",
                symbol="ρ_L",
                required=False,
                default=1.2,
                default_reason="air at 20 °C and 1 bar",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("solids_flow", "Mass flow of the solids.", unit="kg/h", symbol="M_S", hard_min=0.0),
            Param(
                "pipe_diameter",
                "Inner diameter of the conveying pipe.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "back_pressure",
                "Pressure at the start of the pipe above that in the hopper.",
                unit="mbar",
                symbol="p_2",
                hard_min=0.0,
            ),
            Param(
                "solids_speed_ratio",
                "Speed of the solids at the end of the diffuser over that of the air.",
                symbol="k_S",
                required=False,
                default=0.5,
                default_reason="assumed, the solids are still being sped up",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "diffuser_efficiency",
                "Share of the pressure that the diffuser recovers.",
                symbol="η_D",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "nozzle_efficiency",
                "Efficiency of the nozzle.",
                symbol="η_N",
                required=False,
                default=0.95,
                default_reason="assumed for a smooth nozzle",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "blower_efficiency",
                "Efficiency of the blower.",
                symbol="η_B",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("throat_speed", "Air speed in the throat.", "m/s", "v_t"),
            Output("throat_diameter", "Throat diameter.", "mm", "d_t"),
            Output("supply_pressure", "Total pressure in front of the nozzle above that in the hopper.", "mbar", "p_1"),
            Output("pipe_speed", "Air speed in the pipe.", "m/s", "v_2"),
            Output("start_pressure", "Pressure to start the solids.", "mbar", "p_S"),
            Output("loading", "Solids over air by mass.", "1", "μ_S"),
            Output("pressure_share", "Back pressure over supply pressure.", "1", "k_p"),
            Output("blower_power", "Power of the blower.", "kW", "P_B"),
        ),
        formulas=(
            "v_t = √(v_2² + 2·(100·p_2 + p_S)/(ρ_L·η_D))",
            "p_S = μ_S·ρ_L·v_2·k_S·v_2",
            "d_t = D·√(v_2/v_t), p_1 = ρ_L·v_t²/(200·η_N)",
            "P_B = V_L·p_1/(36000·η_B)",
        ),
        assumptions=(
            "The pressure in the throat is the pressure in the hopper, so that no air blows back and none is drawn in.",
            "Air of constant density. The solids enter without speed of their own.",
        ),
        limitations=(
            "The diffuser recovers less as the solids loading rises. Use a value from tests of the feeder.",
            "If the line blocks, the air escapes through the hopper. Real feeders need a reserve of pressure.",
        ),
        sources=(VENTURI,),
        related=(
            "mechanical/Z-8001",
            "mechanical/Z-8004",
            "mechanical/Z-7105",
            "mechanical/Q-8404",
        ),
        formula=_formula,
    )
)

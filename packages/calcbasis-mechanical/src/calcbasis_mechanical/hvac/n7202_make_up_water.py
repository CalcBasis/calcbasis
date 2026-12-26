"""mechanical/N-7202 — make-up water of closed systems."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_50736_WATER, GRAVITY, MEASURES_WATER, missing, scope_error

CALC_ID = "mechanical/N-7202"


def _formula(v, ctx):
    if (v["water_content"] is None) == (v["floor_area"] is None):
        if v["water_content"] is None:
            raise missing(CALC_ID, "the water content is missing.", "Give water_content or floor_area.")
        raise scope_error(CALC_ID, "content and floor area are both given.", "Give one of them.")
    content = v["water_content"]
    if content is None:
        content = v["specific_content"] * v["floor_area"] / 1000.0
    pump = v["pump_share"] * content
    point = GRAVITY * v["static_height"] + v["top_pressure"]
    pressure = point + v["pressure_margin"] + v["pipe_loss"] - GRAVITY * v["tank_level"]
    if pressure <= 0.0:
        raise scope_error(CALC_ID, "the tank alone gives the pressure.", "No pump is needed: this acts as a high tank.")
    return {
        "make_up_flow": 0.01 * content,
        "pump_flow": pump,
        "pump_pressure": pressure,
        "pump_head": pressure / GRAVITY,
        "point_pressure": point,
        "tank_volume": pump * v["tank_time"] / 60.0,
        "content": content,
        "filling_time": 1.0 / v["pump_share"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Make-up water and make-up pump of a closed water system (GB 50736)",
        version="1.0.0",
        summary=(
            "Water content of a chilled or heating water system, its make-up flow, the flow and pressure of the "
            "make-up pump and the volume of the make-up tank after clauses 8.5.15 to 8.5.18 of GB 50736-2012."
        ),
        keywords=(
            "make-up water",
            "make-up pump",
            "system water content",
            "pressurization point",
            "static height",
            "make-up tank",
            "补水量",
            "补水泵",
            "系统水容量",
            "定压点压力",
            "补水箱",
        ),
        inputs=(
            Param(
                "water_content",
                "Water content of the system; or give the floor area.",
                unit="m**3",
                symbol="V_c",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "floor_area",
                "Floor area that the system serves.",
                unit="m**2",
                symbol="A_f",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "specific_content",
                "Water content per floor area: 0.40 to 0.55 for all-air, 0.70 to 1.30 for water and air systems.",
                unit="L/m**2",
                symbol="v_c",
                hard_min=0.1,
                hard_max=5.0,
                default=1.3,
                default_reason="upper value of the code for water and air systems",
            ),
            Param(
                "pump_share",
                "Hourly flow of the make-up pumps over the water content.",
                symbol="k_p",
                hard_min=0.01,
                hard_max=0.3,
                soft_min=0.05,
                soft_max=0.1,
                range_reason="clause 8.5.16 of GB 50736",
                default=0.05,
                default_reason="lower value of clause 8.5.16 of GB 50736",
            ),
            Param(
                "static_height",
                "Height of the highest point of the system above the make-up point.",
                unit="m",
                symbol="h_s",
                hard_min=0.0,
            ),
            Param(
                "top_pressure",
                "Gauge pressure to keep at the highest point.",
                unit="kPa",
                symbol="p_a",
                hard_min=0.0,
                default=5.0,
                default_reason="clause 8.5.18 of GB 50736; the measures take 10 kPa above 60 °C",
            ),
            Param(
                "pressure_margin",
                "Pressure of the make-up water above that at the make-up point.",
                unit="kPa",
                symbol="Δp_m",
                hard_min=0.0,
                hard_max=200.0,
                soft_min=30.0,
                soft_max=50.0,
                range_reason="clause 8.5.16 of GB 50736",
                default=50.0,
                default_reason="upper value of clause 8.5.16 of GB 50736",
            ),
            Param(
                "pipe_loss",
                "Pressure loss of the pipe from the tank to the make-up point.",
                unit="kPa",
                symbol="Δp_l",
                hard_min=0.0,
                default=0.0,
                default_reason="short pipe",
            ),
            Param(
                "tank_level",
                "Height of the water in the tank above the make-up point.",
                unit="m",
                symbol="h_t",
                hard_min=0.0,
                default=0.0,
                default_reason="tank beside the pump",
            ),
            Param(
                "tank_time",
                "Flow time of the pump that the tank holds.",
                unit="min",
                symbol="τ",
                hard_min=1.0,
                hard_max=600.0,
                soft_min=30.0,
                soft_max=60.0,
                range_reason="explanation of clause 8.5.17 of GB 50736",
                default=60.0,
                default_reason="longer time for small systems, clause 8.5.17 of GB 50736",
            ),
        ),
        outputs=(
            Output("make_up_flow", "Make-up water.", "m**3/h", "G_m"),
            Output("pump_flow", "Flow of the make-up pumps together.", "m**3/h", "G_p"),
            Output("pump_pressure", "Pressure of the make-up pump.", "kPa", "p_p"),
            Output("pump_head", "Head of the make-up pump.", "m", "H"),
            Output("point_pressure", "Gauge pressure to keep at the make-up point.", "kPa", "p_0"),
            Output("tank_volume", "Volume of the make-up tank.", "m**3", "V_t"),
            Output("content", "Water content of the system.", "m**3", "V_s"),
            Output("filling_time", "Time in which the pumps fill the system.", "h", "τ_f"),
        ),
        formulas=(
            "V_s = V_c, or v_c·A_f/1000",
            "G_m = 0.01·V_s",
            "G_p = k_p·V_s",
            "p_0 = ρ·g·h_s/1000 + p_a, ρ = 1000 kg/m³",
            "p_p = p_0 + Δp_m + Δp_l − ρ·g·h_t/1000",
            "H = 1000·p_p/(ρ·g)",
            "V_t = G_p·τ/60",
            "τ_f = V_s/G_p",
        ),
        assumptions=(
            "The make-up point lies at the suction side of the circulating pump, where the pressure is kept.",
            "Cold water density. The pump is at the level of the make-up point.",
        ),
        limitations=(
            "Take the larger water content when there are long pipes outside the building.",
            "The code advises two pumps. Give the flow of both together.",
            (
                "Expansion tanks: mechanical/S-7002 (membrane) and mechanical/S-7003 (open); pressure tanks of pumps: "
                "mechanical/Q-5203."
            ),
            ("For heating water above 60 °C use a top pressure of 10 kPa, and above 95 °C the vapour pressure rules."),
        ),
        sources=(
            GB_50736_WATER,
            MEASURES_WATER,
        ),
        related=(
            "mechanical/N-7204",
            "mechanical/S-7002",
            "mechanical/S-7003",
        ),
        formula=_formula,
    )
)

"""mechanical/F-9409 — air booster with a tank behind it."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._oil import ATMOSPHERE, positive
from ._pneumatic import AIR_BORE

SMC_VBA = Source(
    title="Booster regulator series VBA, catalog ES11-116 (sizing example)",
    publisher="SMC Corporation",
    license_status="method_cited",
    section="Selection by flow, tank volume and charge time",
    url="https://smcpneumatics.com/assets/images/es11-116-VBA-X3239_OCR.pdf",
    note="Read for the method (mean and largest flow of the cylinder, tank for two strokes of a double-acting cylinder) "
    "and its worked example of a 50 mm cylinder. The air a booster takes in for each litre it gives differs from model "
    "to model and is an input.",
)

CALC_ID = "mechanical/F-9409"


def _formula(v, ctx):
    patm = v["atmospheric_pressure"]
    work, tank = v["working_pressure"], v["tank_pressure"]
    if tank <= work:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the pressure in the tank must be above that at the cylinder. No result is returned.",
            hint="The difference between the two is the store the tank works with.",
        )
    filled = (work + patm) / patm
    count = v["cylinder_count"]
    cylinder = math.pi * v["bore_diameter"] ** 2 * v["stroke"] / 4.0e6 * filled * count
    tube = math.pi * v["tube_bore"] ** 2 * v["tube_length"] / 4.0e6 * filled * count
    stroke_air = cylinder + tube
    mean = stroke_air * v["strokes_per_minute"]
    peak = 60.0 * stroke_air / v["stroke_time"]
    volume = v["strokes_from_tank"] * stroke_air * patm / (tank - work)
    out = {
        "air_per_stroke": stroke_air,
        "mean_flow": mean,
        "largest_flow": peak,
        "tank_volume": volume,
    }
    factor = v["intake_factor"]
    if factor is not None:
        out["supply_flow"] = factor * mean
    flow = v["booster_flow"]
    if flow is not None:
        out["booster_use"] = mean / flow
        out["refill_time"] = 60.0 * v["strokes_from_tank"] * stroke_air / flow
        out["time_for_strokes"] = 60.0 * v["strokes_from_tank"] / v["strokes_per_minute"]
        if mean > flow * (1.0 + 1e-9):
            ctx.warn("booster_too_small", "The booster gives less than the cylinder uses on average.")
        elif peak > flow * (1.0 + 1e-9):
            ctx.warn("tank_needed", "The booster covers the mean flow but not a single stroke: a tank is needed.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Air pressure booster: flow, tank volume and air supply",
        version="1.0.0",
        summary=(
            "Mean and largest air flow of a cylinder fed by a pneumatic pressure booster, the tank that bridges "
            "its strokes, the time to fill it again and the air the booster draws from the network."
        ),
        keywords=(
            "air pressure booster sizing",
            "booster regulator tank volume",
            "pneumatic pressure amplifier flow",
            "air booster consumption",
            "booster tank charge time",
            "气动增压阀 选型",
            "增压阀 储气罐 容积",
            "气压增压器 流量",
            "增压阀 耗气量",
            "局部增压 气缸",
        ),
        inputs=(
            AIR_BORE,
            positive("stroke", "Stroke of the cylinder.", "mm", "s"),
            Param(
                "cylinder_count",
                "Number of cylinders that move together.",
                symbol="z",
                required=False,
                default=1,
                default_reason="one cylinder",
                hard_min=1.0,
                whole=True,
            ),
            positive("stroke_time", "Time of one stroke.", "s", "t_c"),
            positive("strokes_per_minute", "Strokes in a minute, both directions counted.", "1/min", "n_s"),
            positive(
                "working_pressure",
                "Gauge pressure needed at the cylinder.",
                "bar",
                "p_3",
                soft_max=20.0,
                range_reason="air boosters give up to about 20 bar; check the unit",
            ),
            positive(
                "tank_pressure",
                "Gauge pressure the booster is set to, in the tank.",
                "bar",
                "p_2",
                soft_max=20.0,
                range_reason="air boosters give up to about 20 bar; check the unit",
            ),
            Param(
                "tube_bore",
                "Inside diameter of the tube from the valve to each cylinder.",
                unit="mm",
                symbol="d_t",
                required=False,
                default=0.0,
                default_reason="tube left out",
                hard_min=0.0,
            ),
            Param(
                "tube_length",
                "Length of that tube.",
                unit="mm",
                symbol="l_t",
                required=False,
                default=0.0,
                default_reason="tube left out",
                hard_min=0.0,
            ),
            positive(
                "strokes_from_tank",
                "Strokes the tank must feed alone.",
                "1",
                "k",
                required=False,
                default=2.0,
                default_reason="out and back of a double-acting cylinder, as SMC does; 1 for a single-acting one",
            ),
            positive(
                "booster_flow",
                "Flow of the booster at these pressures, as free air, from its curve.",
                "L/min",
                "Q_b",
                required=False,
            ),
            positive(
                "intake_factor",
                "Free air the booster takes in for each litre it gives, from the maker.",
                "1",
                "k_e",
                required=False,
            ),
            ATMOSPHERE,
        ),
        outputs=(
            Output("tank_volume", "Volume of the tank.", "L", "V_T"),
            Output("air_per_stroke", "Free air for one stroke of all cylinders with their tubes.", "L", "V_1"),
            Output("mean_flow", "Mean flow of free air.", "L/min", "Q_m"),
            Output("largest_flow", "Flow of free air during a stroke.", "L/min", "Q_max"),
            Output("booster_use", "Mean flow over the flow of the booster.", "1", "x_b"),
            Output("refill_time", "Time the booster needs to make up for the strokes from the tank.", "s", "t_f"),
            Output("time_for_strokes", "Time in which the cylinder makes these strokes.", "s", "t_z"),
            Output("supply_flow", "Free air the booster draws from the network on average.", "L/min", "Q_e"),
        ),
        formulas=(
            "V_1 = z·(π/4)·(D²·s + d_t²·l_t)·(p_3 + p_atm)/p_atm",
            "Q_m = V_1·n_s, Q_max = V_1/t_c",
            "V_T = k·V_1·p_atm/(p_2 − p_3)",
            "x_b = Q_m/Q_b",
            "t_f = k·V_1/Q_b, t_z = k/n_s",
            "Q_e = k_e·Q_m",
        ),
        assumptions=(
            ("The rod is left out, on the safe side, and the temperature stays the same."),
            (
                "The tank alone feeds the strokes, although the booster delivers meanwhile: the volume is on the "
                "safe side."
            ),
        ),
        limitations=(
            ("The tank is a pressure vessel and falls under the rules for them."),
            (
                "The flow of a booster falls quickly when the outlet pressure nears twice the inlet pressure: "
                "read it at the working point."
            ),
        ),
        sources=(SMC_VBA,),
        related=(
            "mechanical/F-9103",
            "mechanical/F-9210",
            "mechanical/F-3013",
        ),
        formula=_formula,
    )
)

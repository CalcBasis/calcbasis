"""mechanical/Q-8005 — indicator diagram of a piston compressor."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import CLEARANCE_CYCLE, KINEMATICS, bisect, circle, cycle_volumes, ordered, path_work, scope_error

CALC_ID = "mechanical/Q-8005"


def _formula(v, ctx):
    ordered(CALC_ID, v["suction_pressure"], v["discharge_pressure"])
    low, high = v["suction_pressure"] - v["suction_loss"], v["discharge_pressure"] + v["discharge_loss"]
    if low <= 0.0:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the valve loss exceeds the suction pressure.", hint="Check suction_loss."
        )
    if high / low > 200.0:
        raise scope_error(CALC_ID, "the pressure ratio exceeds 200.", "Compress in stages.")
    clearance, n = v["clearance"], v["compression_exponent"]
    m = v["expansion_exponent"] if v["expansion_exponent"] is not None else n
    slope = 0.0
    if v["rod_length"] is not None:
        slope = v["stroke"] / (2.0 * v["rod_length"])
        if slope >= 0.5:
            raise scope_error(
                CALC_ID, "the connecting rod is shorter than the stroke.", "Give the length between centres."
            )

    def way(angle):  # from the dead centre at the cylinder head, over the stroke
        bend = (1.0 - math.sqrt(1.0 - (slope * math.sin(angle)) ** 2)) / slope if slope > 0.0 else 0.0
        return 0.5 * (1.0 - math.cos(angle) + bend)

    def cycle(a, b):
        small, wide = cycle_volumes(clearance, b / a, n, m)
        if wide >= 1.0 + clearance:
            raise scope_error(
                CALC_ID,
                "the gas in the clearance expands over the whole stroke, so nothing is drawn in.",
                "Lower the ratio or the clearance.",
            )
        work = path_work(a, 1.0 + clearance, small, n) + b * (small - clearance)
        return small, wide, work - path_work(a, wide, clearance, m) - a * (1.0 + clearance - wide)

    small, wide, mean = cycle(low, high)
    ideal = cycle(v["suction_pressure"], v["discharge_pressure"])[2]
    swept = circle(v["bore"]) * v["stroke"] / 1000.0  # m³
    out = {
        "volumetric_efficiency": 1.0 + clearance - wide,
        "work": mean * swept,
        "ideal_work": ideal * swept,
        "loss_share": mean / ideal - 1.0,
        "mean_pressure": mean,
        "cylinder_low": low,
        "cylinder_high": high,
        "discharge_opens": 180.0 - math.degrees(bisect(lambda t: way(t) - (small - clearance), 0.0, math.pi)),
        "suction_opens": math.degrees(bisect(lambda t: way(t) - (wide - clearance), 0.0, math.pi)),
        "swept_volume": 1000.0 * swept,
        "compressed_volume": small,
        "expanded_volume": wide,
    }
    if v["speed"] is not None:
        out["power"] = mean * swept * v["speed"] / 60.0
    if out["volumetric_efficiency"] < 0.4:
        ctx.warn("small_capacity", "Less than 40 % of the stroke draws gas in: use stages or a smaller clearance.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Indicator diagram of a piston compressor",
        version="1.0.0",
        summary="Corner points of the pressure volume diagram of a piston compressor with clearance and valve losses, the crank angles at which the valves open, the indicated work and power, the mean effective pressure and the share that the valve losses cost.",
        keywords=(
            "indicator diagram",
            "p-V diagram",
            "indicated power",
            "valve opening angle",
            "clearance expansion",
            "示功图",
            "指示功",
            "p-V图",
            "阀门开启角",
            "余隙膨胀",
        ),
        inputs=(
            Param("bore", "Diameter of the cylinder.", unit="mm", symbol="D", hard_min=0.0, hard_min_exclusive=True),
            Param("stroke", "Stroke of the piston.", unit="mm", symbol="s", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "rod_length",
                "Length of the connecting rod between centres. Without it the piston moves as a sine.",
                unit="mm",
                symbol="l",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "clearance",
                "Clearance volume over the swept volume.",
                symbol="ε",
                hard_min=0.0,
                hard_max=1.0,
                hard_min_exclusive=True,
            ),
            Param(
                "suction_pressure",
                "Absolute pressure in the suction line.",
                unit="kPa",
                symbol="p_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "discharge_pressure",
                "Absolute pressure in the discharge line.",
                unit="kPa",
                symbol="p_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "suction_loss",
                "Mean pressure loss of the suction valve.",
                unit="kPa",
                symbol="Δp_1",
                required=False,
                default=0.0,
                default_reason="no loss",
                hard_min=0.0,
            ),
            Param(
                "discharge_loss",
                "Mean pressure loss of the discharge valve.",
                unit="kPa",
                symbol="Δp_2",
                required=False,
                default=0.0,
                default_reason="no loss",
                hard_min=0.0,
            ),
            Param("compression_exponent", "Exponent of the compression line.", symbol="n", hard_min=1.0, hard_max=2.0),
            Param(
                "expansion_exponent",
                "Exponent of the expansion line. Without it that of the compression is used.",
                symbol="m",
                required=False,
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param("speed", "Speed.", unit="rpm", symbol="N", required=False, hard_min=0.0, hard_min_exclusive=True),
        ),
        outputs=(
            Output("volumetric_efficiency", "Share of the stroke in which gas is drawn in.", "1", "λ_V"),
            Output("work", "Indicated work per turn of this cylinder end.", "kJ", "W"),
            Output("ideal_work", "The same without valve losses.", "kJ", "W_0"),
            Output("loss_share", "Extra work by the valve losses.", "1", "e_v"),
            Output("mean_pressure", "Mean effective pressure.", "kPa", "p_m"),
            Output("power", "Indicated power of this cylinder end.", "kW", "P_i"),
            Output("cylinder_low", "Pressure in the cylinder during suction.", "kPa", "p_a"),
            Output("cylinder_high", "Pressure in the cylinder during discharge.", "kPa", "p_b"),
            Output(
                "discharge_opens",
                "Crank angle after the start of the compression at which the discharge valve opens.",
                "deg",
                "θ_d",
            ),
            Output(
                "suction_opens",
                "Crank angle after the start of the expansion at which the suction valve opens.",
                "deg",
                "θ_s",
            ),
            Output("swept_volume", "Swept volume.", "L", "V_h"),
            Output(
                "compressed_volume", "Volume at which the discharge valve opens, over the swept volume.", "1", "v_2"
            ),
            Output("expanded_volume", "Volume at which the suction valve opens, over the swept volume.", "1", "v_4"),
        ),
        formulas=(
            "p_a = p_1 − Δp_1, p_b = p_2 + Δp_2",
            "v_2 = (1 + ε)·(p_a/p_b)^(1/n), v_4 = ε·(p_b/p_a)^(1/m)",
            "λ_V = 1 + ε − v_4, W = ∮ V dp, p_m = W/V_h",
            "x/s = {1 − cos θ + (l/r)·[1 − √(1 − (r/l)²·sin²θ)]}/2",
        ),
        assumptions=(
            "Suction and discharge run at constant cylinder pressure.",
            "The valves open and close without delay, and the piston rings are tight.",
            "The diagram belongs to the cylinder end at the head; for the crank end take the free piston area as bore and swap the dead centres.",
        ),
        limitations=(
            "Pulsation in the pipes and sticking valves change the real diagram, which only an indicator shows.",
            "Real gases need exponents that fit their state.",
        ),
        sources=(
            CLEARANCE_CYCLE,
            KINEMATICS,
        ),
        related=(
            "mechanical/Q-8002",
            "mechanical/Q-8101",
            "mechanical/Q-8010",
            "mechanical/Q-8006",
            "mechanical/Q-8008",
        ),
        formula=_formula,
    )
)

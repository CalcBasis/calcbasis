"""mechanical/Q-8103 — built-in volume ratio of a screw compressor."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import SCREW, ordered

CALC_ID = "mechanical/Q-8103"


def _formula(v, ctx):
    low, high = v["suction_pressure"], v["discharge_pressure"]
    ordered(CALC_ID, low, high)
    ratio, vi, n = high / low, v["volume_ratio"], v["exponent"]
    inside = vi**n
    work = (vi ** (n - 1.0) - 1.0) / (n - 1.0) + ratio / vi - 1.0
    best = n / (n - 1.0) * (ratio ** ((n - 1.0) / n) - 1.0)
    out = {
        "internal_pressure": low * inside,
        "adiabatic_share": best / work,
        "matching_ratio": ratio ** (1.0 / n),
        "mismatch": inside / ratio,
        "work_factor": work,
        "matching_work_factor": best,
    }
    if inside > 1.1 * ratio:
        ctx.warn(
            "over_compression", "The gas is compressed above the pressure of the line and falls back at the outlet."
        )
    elif inside < 0.9 * ratio:
        ctx.warn("under_compression", "Gas from the line flows back into the chamber when the outlet opens.")
    if v["suction_flow"] is not None:
        out["power"] = low * v["suction_flow"] * work / 3600.0
        out["lost_power"] = out["power"] * (1.0 - best / work)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Built-in volume ratio of a screw compressor",
        version="1.0.0",
        summary="Pressure inside a screw, scroll or vane compressor at the end of its built-in compression, the work lost when it does not match the line, and the volume ratio that would match.",
        keywords=(
            "built-in volume ratio",
            "internal compression ratio",
            "under-compression",
            "over-compression",
            "screw compressor efficiency",
            "内容积比",
            "内压比",
            "欠压缩",
            "过压缩",
            "螺杆压缩机",
        ),
        inputs=(
            Param(
                "suction_pressure",
                "Absolute pressure at the suction side.",
                unit="kPa",
                symbol="p_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "discharge_pressure",
                "Absolute pressure at the discharge side.",
                unit="kPa",
                symbol="p_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "volume_ratio",
                "Volume of a chamber at the end of the suction over that at the opening of the outlet.",
                symbol="V_i",
                hard_min=1.0,
                hard_max=20.0,
            ),
            Param(
                "exponent",
                "Exponent of the compression in the chamber; the ratio of specific heats without cooling.",
                symbol="n",
                hard_min=1.01,
                hard_max=1.7,
            ),
            Param(
                "suction_flow",
                "Volume flow at the suction side, for the power.",
                unit="m**3/h",
                symbol="Q_1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("internal_pressure", "Pressure in the chamber just before the outlet opens.", "kPa", "p_i"),
            Output("adiabatic_share", "Work with a matching ratio over the work with this one.", "1", "η_i"),
            Output("matching_ratio", "Volume ratio that matches the pressures.", "1", "V_m"),
            Output("mismatch", "Pressure in the chamber over that in the line.", "1", "r_i"),
            Output("work_factor", "Work over suction pressure and suction volume.", "1", "w"),
            Output("matching_work_factor", "The same with a matching ratio.", "1", "w_m"),
            Output("power", "Indicated power without leakage and friction.", "kW", "P_i"),
            Output("lost_power", "Part of it lost by the mismatch.", "kW", "P_l"),
        ),
        formulas=(
            "p_i = p_1·V_i^n, V_m = (p_2/p_1)^(1/n)",
            "w = (V_i^(n − 1) − 1)/(n − 1) + p_2/(p_1·V_i) − 1",
            "w_m = [n/(n − 1)]·[(p_2/p_1)^((n − 1)/n) − 1]",
            "η_i = w_m/w, r_i = p_i/p_2",
            "P_i = p_1·Q_1·w/3600, P_l = P_i·(1 − η_i)",
        ),
        assumptions=(
            "The chamber is tight and its gas follows one exponent.",
            "When the outlet opens, the pressures equalize at once and the gas is then pushed out at the pressure of the line.",
        ),
        limitations=(
            "Leakage, friction, oil and the throttling at the ports are left out, so this is not the efficiency of the machine.",
            "Makers sometimes state the internal pressure ratio instead of the volume ratio.",
        ),
        sources=(SCREW,),
        related=(
            "mechanical/Q-8101",
            "mechanical/Q-8104",
            "mechanical/Q-7001",
        ),
        formula=_formula,
    )
)

"""mechanical/N-8006 — volumetric efficiency of refrigeration compressors."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import NPTEL_COMPRESSOR, NPTEL_COMPRESSOR_ACTUAL, ZERO, missing, scope_error

CALC_ID = "mechanical/N-8006"


def _formula(v, ctx):
    ratio, clearance, gamma = v["discharge_pressure"] / v["suction_pressure"], v["clearance"], v["exponent"]
    if ratio <= 1.0:
        raise scope_error(CALC_ID, "there is nothing to compress.", "discharge_pressure must exceed suction_pressure.")
    if (v["suction_temperature"] is None) != (v["cylinder_temperature"] is None):
        raise missing(
            CALC_ID, "the two temperatures belong together.", "Give suction_temperature and cylinder_temperature."
        )
    ideal = 1.0 - clearance * (ratio ** (1.0 / gamma) - 1.0)
    heating = 1.0
    if v["suction_temperature"] is not None:
        heating = (v["suction_temperature"] + ZERO) / (v["cylinder_temperature"] + ZERO)
        if heating > 1.0:
            raise scope_error(
                CALC_ID, "the vapour cools down in the compressor.", "cylinder_temperature is the higher one."
            )
    actual = ideal * heating - v["leakage"]
    if actual <= 0.0:
        raise scope_error(
            CALC_ID, f"at a pressure ratio of {ratio:.4g} the compressor delivers nothing.", "Compress in two stages."
        )
    if actual < 0.5:
        ctx.warn("low_efficiency", "Less than half of the displacement is used. Consider two stages.")
    out = {"clearance_efficiency": ideal, "efficiency": actual, "pressure_ratio": ratio}
    if clearance > 0.0:
        out["limiting_ratio"] = (1.0 + 1.0 / clearance) ** gamma
    sizes = v["bore"], v["stroke"], v["speed"]
    if None not in sizes:
        swept = math.pi / 4.0 * (sizes[0] / 1000.0) ** 2 * sizes[1] / 1000.0 * v["cylinders"] * sizes[2] / 60.0
        out["displacement"] = swept
        out["suction_flow"] = actual * swept
    if v["wanted_flow"] is not None:
        needed = v["wanted_flow"] / actual
        out["needed_displacement"] = needed
        if v["speed"] is not None:
            shape = 1.0 if None in sizes[:2] else sizes[1] / sizes[0]
            out["needed_bore"] = 1000.0 * (240.0 * needed / (math.pi * shape * v["cylinders"] * v["speed"])) ** (
                1.0 / 3.0
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Reciprocating refrigeration compressor: clearance and actual volumetric efficiency, displacement",
        version="1.0.0",
        summary=(
            "Volumetric efficiency of a reciprocating refrigeration compressor from its clearance, with the "
            "losses by superheat in the cylinder and leakage, the highest pressure ratio, and the displacement or "
            "the flow that belongs to it."
        ),
        keywords=(
            "clearance volumetric efficiency",
            "reciprocating refrigeration compressor",
            "swept volume",
            "piston displacement",
            "limiting pressure ratio",
            "clearance ratio",
            "容积效率",
            "余隙容积",
            "活塞式制冷压缩机",
            "输气系数",
            "极限压力比",
            "理论输气量",
        ),
        inputs=(
            Param(
                "suction_pressure",
                "Pressure in the cylinder during suction, absolute.",
                unit="kPa",
                symbol="p_e",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "discharge_pressure",
                "Pressure in the cylinder during discharge, absolute.",
                unit="kPa",
                symbol="p_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "clearance", "Clearance volume as a share of the swept volume.", symbol="ε", hard_min=0.0, hard_max=0.3
            ),
            Param(
                "exponent",
                "Exponent of the expansion of the gas left in the clearance.",
                symbol="γ",
                hard_min=1.0,
                hard_max=1.7,
            ),
            Param(
                "suction_temperature",
                "Temperature of the vapour at the suction flange.",
                unit="degC",
                symbol="t_s",
                hard_min=-100.0,
                hard_max=100.0,
                required=False,
            ),
            Param(
                "cylinder_temperature",
                "Temperature of the vapour in the cylinder at the start of compression.",
                unit="degC",
                symbol="t_sc",
                hard_min=-100.0,
                hard_max=200.0,
                required=False,
            ),
            Param(
                "leakage",
                "Share of the displacement lost by leakage.",
                symbol="ξ_L",
                hard_min=0.0,
                hard_max=0.5,
                default=0.0,
                default_reason="no leakage",
            ),
            Param(
                "bore",
                "Diameter of the cylinders.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "stroke",
                "Stroke of the pistons.",
                unit="mm",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "cylinders",
                "Number of cylinders.",
                symbol="n",
                hard_min=1.0,
                hard_max=32.0,
                whole=True,
                default=1,
                default_reason="one cylinder",
            ),
            Param(
                "speed",
                "Speed of the shaft.",
                unit="rpm",
                symbol="N",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "wanted_flow",
                "Volume flow at the suction flange that the compressor must draw in.",
                unit="m**3/s",
                symbol="V_w",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output("clearance_efficiency", "Volumetric efficiency with clearance only.", "1", "η_cl"),
            Output("efficiency", "Actual volumetric efficiency.", "1", "η_v"),
            Output("pressure_ratio", "Pressure ratio.", "1", "r_p"),
            Output("limiting_ratio", "Pressure ratio at which nothing is delivered any more.", "1", "r_max"),
            Output("displacement", "Displacement of the compressor.", "m**3/s", "V_sw"),
            Output("suction_flow", "Volume flow drawn in at the suction flange.", "m**3/s", "V_e"),
            Output("needed_displacement", "Displacement needed for the wanted flow.", "m**3/s", "V_sn"),
            Output(
                "needed_bore",
                "Bore for the wanted flow with this ratio of stroke to bore, or with equal bore and stroke.",
                "mm",
                "D_n",
            ),
        ),
        formulas=(
            "r_p = p_c/p_e",
            "η_cl = 1 − ε·(r_p^(1/γ) − 1)",
            "η_v = η_cl·(t_s + 273.15)/(t_sc + 273.15) − ξ_L",
            "r_max = (1 + 1/ε)^γ",
            "V_sw = π·D²/4·L·n·N/60",
            "V_e = η_v·V_sw",
            "V_sn = V_w/η_v",
            "D_n = [4·60·V_sn/(π·θ·n·N)]^(1/3), θ = L/D or 1",
        ),
        assumptions=(
            ("The gas left in the clearance expands along p·v^γ. Compression and expansion have the same exponent."),
            "The valves open without pressure loss, unless you give the pressures inside the cylinder.",
        ),
        limitations=(
            "For scroll, screw and centrifugal compressors use data of the maker.",
            (
                "Real compressors draw in less than the clearance alone allows: superheat, leakage and valves lower "
                "the flow. Give them, or use data of the maker."
            ),
            ("For air and process gases use the calculations of reciprocating compressors, such as mechanical/Q-8002."),
        ),
        sources=(
            NPTEL_COMPRESSOR,
            NPTEL_COMPRESSOR_ACTUAL,
        ),
        related=(
            "mechanical/N-8001",
            "mechanical/Q-7111",
        ),
        formula=_formula,
    )
)

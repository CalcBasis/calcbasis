"""mechanical/Z-6107 — thermal growth of a hot screw conveyor."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import EXPANSION, scope_error

CALC_ID = "mechanical/Z-6107"


def _formula(v, ctx):
    length = v["length"]
    screw = 1000.0 * v["screw_expansion"] * length * (v["screw_temperature"] - v["start_temperature"])
    trough = 1000.0 * v["trough_expansion"] * length * (v["trough_temperature"] - v["start_temperature"])
    out = {"screw_growth": screw, "trough_growth": trough, "bearing_travel": screw - trough}
    if (v["trough_difference"] is None) != (v["trough_depth"] is None):
        raise CalcError(
            "missing_input", f"{CALC_ID}: the bow needs trough_difference and trough_depth.", hint="Give both."
        )
    if v["trough_depth"] is not None:
        curvature = v["trough_expansion"] * v["trough_difference"] / (v["trough_depth"] / 1000.0)
        if abs(curvature * length) > 0.2:
            raise scope_error(CALC_ID, "the bow is too large for this small-angle relation.", "Check the units.")
        out["trough_bow"] = 1000.0 * curvature * length**2 / 8.0
        out["end_slope"] = math.degrees(curvature * length / 2.0)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Thermal growth of a hot screw conveyor",
        version="1.0.0",
        summary="Growth of screw and trough when they warm up, the difference that the expansion bearing must take, and the bow of a trough that is hotter below than above.",
        keywords=(
            "screw conveyor thermal expansion",
            "hot material",
            "expansion bearing",
            "trough bow",
            "螺旋输送机热伸长",
            "热膨胀",
            "高温物料",
            "膨胀轴承",
            "端板转角",
        ),
        inputs=(
            Param(
                "length",
                "Length between the end bearings.",
                unit="m",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "start_temperature",
                "Temperature at assembly.",
                unit="degC",
                symbol="T_0",
                required=False,
                default=20.0,
                default_reason="usual workshop",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "screw_temperature",
                "Temperature of the screw in service.",
                unit="degC",
                symbol="T_s",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "trough_temperature",
                "Mean temperature of the trough in service.",
                unit="degC",
                symbol="T_t",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "screw_expansion",
                "Expansion coefficient of the screw.",
                unit="1/K",
                symbol="α_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "trough_expansion",
                "Expansion coefficient of the trough.",
                unit="1/K",
                symbol="α_t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "trough_difference",
                "Temperature of the trough bottom above that of its top flange.",
                unit="K",
                symbol="ΔT",
                required=False,
            ),
            Param(
                "trough_depth",
                "Depth of the trough between bottom and flange.",
                unit="mm",
                symbol="h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("screw_growth", "Growth of the screw.", "mm", "u_s"),
            Output("trough_growth", "Growth of the trough.", "mm", "u_t"),
            Output("bearing_travel", "Movement of the screw against the trough at the free bearing.", "mm", "s"),
            Output("trough_bow", "Bow in the middle of a trough that is free to bend; positive downward.", "mm", "f"),
            Output("end_slope", "Slope of the end plates of this trough.", "deg", "θ"),
        ),
        formulas=(
            "u_s = α_s·L·(T_s − T_0), u_t = α_t·L·(T_t − T_0)",
            "s = u_s − u_t",
            "f = α_t·ΔT·L²/(8·h), θ = α_t·ΔT·L/(2·h)",
        ),
        assumptions=(
            "Screw and trough are fixed to each other at one end and free at the other.",
            "The temperature changes evenly from the bottom to the top of the trough, and nothing holds the trough straight.",
        ),
        limitations=(
            "While the machine warms up the screw is hotter than the trough: check this case too, not only steady running.",
            "The expansion coefficients are inputs, as they depend on the steel and the temperature.",
        ),
        sources=(EXPANSION,),
        related=(
            "mechanical/Z-6001",
            "mechanical/Z-6105",
        ),
        formula=_formula,
    )
)

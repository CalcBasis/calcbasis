"""mechanical/J-2201 — hoop tension in the wall of a round masonry tank (GB 50003)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import SCOPE, gb50003

CALC_ID = "mechanical/J-2201"


def _formula(v, ctx):
    unit = v["load_factor"] * v["liquid_weight"]
    pressure = unit * v["depth"]
    tension, resistance = pressure * v["diameter"] / 2.0, v["strength"] * v["thickness"]
    if tension > resistance * (1.0 + 1e-9):
        ctx.warn("overloaded", "The tension is larger than the masonry carries.")
    return {
        "utilization": tension / resistance,
        "tension": tension,
        "resistance": resistance,
        "needed_thickness": tension / v["strength"],
        "permitted_depth": 2.0 * resistance / (unit * v["diameter"]),
        "pressure": pressure,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Hoop tension in the wall of a round masonry tank (GB 50003)",
        version="1.0.0",
        summary="Tension around a round brick tank from the water in it, checked with the tensile strength of the masonry.",
        keywords=(
            "hoop tension",
            "axial tension",
            "round tank",
            "brick water tank",
            "cistern",
            "轴心受拉",
            "环向拉力",
            "圆形水池",
            "砖砌水池",
            "池壁",
            "masonry",
            "GB 50003",
            "砌体结构",
        ),
        inputs=(
            Param(
                "depth",
                "Depth of the water above the level that is checked, for the foot of the wall the full depth.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "diameter",
                "Diameter of the tank to the middle of the wall.",
                unit="m",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("thickness", "Thickness of the wall.", unit="mm", symbol="h", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "strength",
                "Design tensile strength of the masonry (mechanical/J-1005).",
                unit="MPa",
                symbol="f_t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "liquid_weight",
                "Weight of the liquid.",
                unit="kN/m**3",
                symbol="γ_w",
                required=False,
                default=10.0,
                default_reason="water",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "load_factor",
                "Partial factor of the water pressure.",
                symbol="γ_Q",
                required=False,
                default=1.5,
                default_reason="GB 55001 for variable loads",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "u"),
            Output("tension", "Design tension around the tank, for one metre of height.", "kN/m", "N_t"),
            Output("resistance", "Tension that the wall carries, for one metre of height.", "kN/m", "N_R"),
            Output("needed_thickness", "Least thickness of the wall.", "mm", "h_min"),
            Output("permitted_depth", "Depth of water that the wall can hold.", "m", "H_max"),
            Output("pressure", "Design pressure of the water.", "kPa", "p"),
        ),
        formulas=(
            "p = γ_Q·γ_w·H",
            "N_t = p·D/2 ≤ N_R = f_t·h",
            "h_min = N_t/f_t, H_max = 2·f_t·h/(γ_Q·γ_w·D)",
        ),
        assumptions=(
            "The wall is free to widen at its foot, so that the ring carries all of the pressure. A foot that is held takes a part, but then the wall also bends (mechanical/J-2202).",
            "The perpends are filled and the units overlap, so that a crack must step around them.",
        ),
        limitations=(
            SCOPE,
            "The tank is thin compared with its diameter.",
            "Bars in the bed joints or concrete rings are not counted.",
            "Soil outside an empty tank presses the ring together and is another check.",
            "Not a check for cracks or leaks.",
        ),
        sources=(gb50003("3.2.2, 5.3.1", "Equation 5.3.1 and the strength in axial tension."),),
        related=(
            "mechanical/J-1005",
            "mechanical/J-2202",
        ),
        formula=_formula,
    )
)

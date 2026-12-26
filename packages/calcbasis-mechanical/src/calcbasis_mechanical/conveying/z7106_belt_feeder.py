"""mechanical/Z-7106 — flow and gate height of a belt feeder."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import FLOW

CALC_ID = "mechanical/Z-7106"


def _formula(v, ctx):
    names = ("flow", "gate_height", "speed")
    given = [n for n in names if v[n] is not None]
    if len(given) != 2:
        code = "missing_input" if len(given) < 2 else "invalid_value"
        raise CalcError(
            code, f"{CALC_ID}: give two of flow, gate_height and speed.", hint="The third follows from them."
        )
    # t/h per mm of gate and m/s of belt
    unit = 3.6 * v["bulk_density"] * v["fill_factor"] * v["width"] / 1e6
    gate, speed = v["gate_height"], v["speed"]
    if gate is None:
        gate = v["flow"] / (unit * speed)
    if speed is None:
        speed = v["flow"] / (unit * gate)
    out = {
        "mass_flow": unit * gate * speed,
        "layer_height": gate,
        "belt_speed": speed,
        "line_load": unit * gate / 3.6,
    }
    if v["outlet_length"] is not None:
        rise = gate - v["rear_height"]
        if rise <= 0.0:
            raise CalcError(
                "invalid_value", f"{CALC_ID}: the opening must rise towards the gate.", hint="Reduce rear_height."
            )
        out["gate_slope"] = math.degrees(math.atan(rise / 1000.0 / v["outlet_length"]))
        out["draw_speed"] = v["fill_factor"] * speed * rise / v["outlet_length"]
    if v["lump_size"] is not None:
        out["lump_ratio"] = gate / v["lump_size"]
        if gate <= v["lump_size"]:
            ctx.warn("lumps_jam", "The gate is lower than the largest lump.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Flow and gate height of a belt feeder",
        version="1.0.0",
        summary="Flow of a belt or apron feeder below a bin from gate height, width and speed, or the gate height or speed for a wanted flow, with the rise of the gate that draws evenly along the outlet.",
        keywords=(
            "belt feeder",
            "gate opening",
            "feeder capacity",
            "shear gate",
            "bin outlet feeder",
            "带式给料机",
            "闸口高度",
            "闸门开度",
            "给料量",
            "仓下给料",
        ),
        inputs=(
            Param(
                "width",
                "Width of the layer between the skirts.",
                unit="mm",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("bulk_density", "Bulk density.", unit="kg/m**3", symbol="ρ", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "fill_factor",
                "Real flow over that of a full layer at belt speed, for slip and voids.",
                symbol="η",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "flow",
                "Flow. Give two of flow, gate height and speed.",
                unit="t/h",
                symbol="Q",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "gate_height",
                "Height of the layer below the gate.",
                unit="mm",
                symbol="h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "speed",
                "Speed of the belt.",
                unit="m/s",
                symbol="v",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "outlet_length",
                "Length of the bin outlet along the belt, for even draw.",
                unit="m",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "rear_height",
                "Height of the opening at the rear end of the outlet.",
                unit="mm",
                symbol="h_0",
                required=False,
                default=0.0,
                default_reason="opening starts at the belt",
                hard_min=0.0,
            ),
            Param(
                "lump_size",
                "Largest lump, for a check.",
                unit="mm",
                symbol="a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("mass_flow", "Mass flow.", "t/h", "Q_m"),
            Output("layer_height", "Gate height.", "mm", "h_g"),
            Output("belt_speed", "Speed of the belt.", "m/s", "v_b"),
            Output("line_load", "Material per metre of belt.", "kg/m", "m_G"),
            Output("gate_slope", "Rise of the opening towards the gate for even draw.", "deg", "ε"),
            Output("draw_speed", "Speed at which the material sinks in the outlet at even draw.", "mm/s", "v_s"),
            Output("lump_ratio", "Gate height over the largest lump.", "1", "i"),
        ),
        formulas=(
            "Q_m = 3.6·ρ·η·b·h_g·v_b, m_G = ρ·η·b·h_g",
            "tan ε = (h_g − h_0)/L",
            "v_s = η·v_b·(h_g − h_0)/L",
        ),
        assumptions=(
            "The layer is a rectangle between the skirts and moves with the belt, less the factor.",
            "For even draw every part of the outlet adds the same flow.",
        ),
        limitations=(
            "If the opening does not rise towards the gate, material is drawn only from the rear of the bin and the rest stays dead.",
            "The pull of the feeder below a full bin is far higher than for the layer alone and is not part of this page.",
        ),
        sources=(FLOW,),
        related=(
            "mechanical/Z-7105",
            "mechanical/Z-6401",
            "mechanical/Z-9003",
        ),
        formula=_formula,
    )
)

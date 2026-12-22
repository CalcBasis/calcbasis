"""mechanical/L-9205 — force of flowing water and debris on a pier, EN 1991-1-6 4.9."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._en_accidental import en1991_1_6

CALC_ID = "mechanical/L-9205"

SHAPE_FACTOR = {"rectangular": 1.44, "circular": 0.70}


def _formula(v, ctx):
    k = SHAPE_FACTOR[v["shape"]]
    pressure = k * v["water_density"] * v["water_speed"] ** 2 / 1000.0
    force = 0.5 * pressure * v["water_depth"] * v["width"]
    arm = 2.0 * v["water_depth"] / 3.0
    out = {
        "current_force": force,
        "surface_pressure": pressure,
        "force_height": arm,
        "current_moment": force * arm,
        "shape_factor": k,
    }
    if v["debris_area"] is not None:
        out["debris_force"] = v["debris_parameter"] * v["debris_area"] * v["water_speed"] ** 2 / 1000.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Force of flowing water on a pier or cofferdam (EN 1991-1-6)",
        version="1.0.0",
        summary="Horizontal force of a current on an immersed pier, pile or cofferdam, F = ½ k ρ h b v², and of debris caught on it, by EN 1991-1-6 4.9.",
        keywords=(
            "EN 1991-1-6",
            "water current force",
            "flowing water",
            "bridge pier",
            "cofferdam",
            "debris force",
            "drag force of water",
            "水流力",
            "水流拖曳力",
            "桥墩水流压力",
            "漂浮物",
            "围堰",
        ),
        inputs=(
            Param("shape", "Horizontal cross-section of the object.", kind="choice", choices=tuple(SHAPE_FACTOR)),
            Param("water_speed", "Mean speed of the water over the depth.", unit="m/s", symbol="v_wa", hard_min=0.0),
            Param(
                "water_depth",
                "Depth of the water with general scour, without local scour.",
                unit="m",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "width",
                "Width of the object across the flow.",
                unit="m",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "water_density",
                "Density of water.",
                unit="kg/m^3",
                symbol="ρ_wa",
                default=1000.0,
                default_reason="Fresh water.",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "debris_area",
                "Area of the debris and falsework that block the flow.",
                unit="m^2",
                symbol="A_deb",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "debris_parameter",
                "Debris density parameter.",
                unit="kg/m^3",
                symbol="k_deb",
                default=666.0,
                default_reason="Recommended value.",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("current_force", "Horizontal force of the current.", "kN", "F_wa"),
            Output("surface_pressure", "Pressure at the water surface.", "kN/m^2", "p"),
            Output("force_height", "Height of the force above the bed.", "m", "z_F"),
            Output("current_moment", "Moment of the force about the bed.", "kN*m", "M_wa"),
            Output("debris_force", "Force of the debris.", "kN", "F_deb"),
            Output("shape_factor", "Shape factor.", "1", "k"),
        ),
        formulas=(
            "p = k ρ_wa v_wa², k = 1.44 square or rectangular, 0.70 circular",
            "F_wa = ½ k ρ_wa h b v_wa²",
            "z_F = 2 h/3, M_wa = F_wa z_F",
            "F_deb = k_deb A_deb v_wa²",
        ),
        assumptions=(
            "The pressure falls linearly from the surface to zero at the bed, as in Figure 4.1, so the force acts at two thirds of the depth.",
        ),
        limitations=("Waves, ice, moving floating objects and the still water pressure are not included.",),
        sources=(
            en1991_1_6(
                "4.9(4) and (5), expressions (4.1) and (4.2), Figure 4.1",
                "Shape factors 1.44 and 0.70; k_deb = 666 kg/m³.",
            ),
        ),
        related=(
            "mechanical/L-1303",
            "mechanical/L-9201",
        ),
        formula=_formula,
    )
)

"""mechanical/G-6307 — shear lug (shear key) under a column base plate: concrete bearing, plate and weld."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g5201_aisc_flange_local_bending import available

CALC_ID = "mechanical/G-6307"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

A360 = Source(
    title="ANSI/AISC 360-22, Specification for Structural Steel Buildings",
    publisher="American Institute of Steel Construction",
    license_status="method_cited",
    section="F11.1 (F11-1); J4.2 (J4-3); J2.4 (J2-4) with k_ds = 1.0, Table J2.5",
    note="Checked against the text of ANSI/AISC 360-22 (August 1, 2022, as revised in January 2025) on "
    "2026-12-25. Method cited; text not reproduced. AISC Design Guide 1 and ACI 318 were not read and "
    "are not used.",
)
STATICS = Source(
    title="Statics of a plate that cantilevers from the base plate into the concrete",
    publisher="CalcBasis",
    license_status="own_derivation",
    note="Uniform bearing on the depth below the grout. M = V·(g + h/2). The two fillet welds take the shear and a couple "
    "M/(t + w).",
)


def _formula(v, ctx):
    basis, grout, depth = v["design_basis"], v["grout_thickness"], v["lug_depth"]
    if depth <= grout:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the lug ends inside the grout. No result is returned.",
            hint="lug_depth is measured from the underside of the base plate and must be larger than the grout.",
        )
    force = v["shear_force"] - v["friction_resistance"]
    if force <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: friction carries the whole shear, so no lug is needed. No result is returned.",
            hint="Check friction_resistance, or leave it at zero.",
        )
    force *= 1e3
    b, t, w, fy = v["lug_width"], v["lug_thickness"], v["weld_leg"], v["yield_strength"]
    embed, fb = depth - grout, v["bearing_strength"]
    pressure = force / (b * embed)
    moment = force * (grout + embed / 2.0)
    uses = {
        1: pressure / fb,
        2: moment / available(fy * b * t**2 / 4.0, basis, 0.90, 1.67),
        3: force / available(0.60 * fy * b * t, basis, 1.00, 1.50),
    }
    pull, slide = moment / (t + w) / b, force / (2.0 * b)
    flow = math.hypot(pull, slide)
    strength = available(0.60 * v["electrode_strength"] / math.sqrt(2.0), basis, 0.75, 2.00)
    uses[4] = flow / (strength * w)
    worst = max(uses, key=uses.get)
    if uses[worst] > 1.0 + 1e-9:
        ctx.warn("strength_exceeded", f"The shear lug is used to {uses[worst]:.2f} of its strength.")
    if v["base_plate_thickness"] is not None and v["base_plate_thickness"] < t:
        ctx.warn("thin_base_plate", "The base plate is thinner than the lug and must take the same moment in bending.")
    return {
        "utilization": uses[worst],
        "governing_check": float(worst),
        "bearing_utilization": uses[1],
        "bending_utilization": uses[2],
        "shear_utilization": uses[3],
        "weld_utilization": uses[4],
        "depth_needed": grout + force / (b * fb),
        "thickness_needed": math.sqrt(4.0 * moment / (b * available(fy, basis, 0.90, 1.67))),
        "lug_force": force / 1e3,
        "bearing_pressure": pressure,
        "lug_moment": moment / 1e6,
        "weld_flow": flow,
    }


def _mm(name, text, symbol, **extra):
    return Param(name, text, unit="mm", symbol=symbol, **_POS, **extra)


register(
    Calculation(
        id=CALC_ID,
        name="Shear lug under a column base plate",
        version="1.1.0",
        summary=(
            "Shear key plate welded under a base plate: bearing on the concrete, bending and shear of the plate and the "
            "fillet welds, with the depth and thickness needed, LRFD or ASD."
        ),
        keywords=(
            "shear lug",
            "shear key base plate",
            "column base shear key",
            "shear lug bearing concrete",
            "shear lug weld",
            "抗剪键",
            "剪力键 柱脚",
            "抗剪键 混凝土承压",
        ),
        inputs=(
            Param(
                "design_basis",
                "LRFD for factored loads, ASD for service loads. No default: it must match the shear and the bearing "
                "strength.",
                kind="choice",
                choices=("LRFD", "ASD"),
            ),
            Param("shear_force", "Horizontal shear at the base.", unit="kN", symbol="V", **_POS),
            Param(
                "friction_resistance",
                "Part of the shear carried by friction, if you count it.",
                unit="kN",
                symbol="V_f",
                default=0.0,
                default_reason="Friction is not counted.",
                hard_min=0.0,
            ),
            _mm("lug_width", "Width of the lug, square to the shear.", "b"),
            _mm("lug_depth", "Depth of the lug below the base plate, with the grout.", "h_l"),
            _mm("lug_thickness", "Thickness of the lug.", "t"),
            Param(
                "grout_thickness", "Thickness of the grout, which carries nothing.", unit="mm", symbol="g", hard_min=0.0
            ),
            Param(
                "bearing_strength",
                "Available bearing stress of the concrete by your concrete code, on the same basis as the shear.",
                unit="MPa",
                symbol="f_b",
                **_POS,
            ),
            Param("yield_strength", "Yield stress of the lug.", unit="MPa", symbol="F_y", **_POS),
            _mm("weld_leg", "Leg of the fillet welds on both faces of the lug.", "w"),
            Param(
                "electrode_strength",
                "Classification strength of the filler metal.",
                unit="MPa",
                symbol="F_EXX",
                default=482.0,
                default_reason="70 ksi filler metal (E70).",
                **_POS,
            ),
            _mm("base_plate_thickness", "Thickness of the base plate, for a warning.", "t_p", required=False),
        ),
        outputs=(
            Output("utilization", "Largest utilization.", "1", "U"),
            Output("governing_check", "1 concrete bearing, 2 bending of the lug, 3 shear of the lug, 4 weld.", "1"),
            Output("bearing_utilization", "Bearing on the concrete.", "1", "U_b"),
            Output("bending_utilization", "Bending of the lug at the base plate.", "1", "U_m"),
            Output("shear_utilization", "Shear of the lug.", "1", "U_v"),
            Output("weld_utilization", "Fillet welds.", "1", "U_w"),
            Output("depth_needed", "Least depth of the lug for bearing.", "mm", "h_r"),
            Output("thickness_needed", "Least thickness for bending with the given depth.", "mm", "t_r"),
            Output("lug_force", "Shear on the lug.", "kN", "V_l", intermediate=True),
            Output("bearing_pressure", "Pressure on the concrete.", "MPa", "p", intermediate=True),
            Output("lug_moment", "Moment at the underside of the base plate.", "kN*m", "M", intermediate=True),
            Output("weld_flow", "Force per length of each weld.", "N/mm", "q", intermediate=True),
        ),
        formulas=(
            "V_l = V − V_f",
            "p = V_l/(b·(h_l − g))",
            "M = V_l·(g + (h_l − g)/2)",
            "t_r = √(4·M/(φ·F_y·b))",
            "q = √((M/((t + w)·b))² + (V_l/(2·b))²)",
        ),
        assumptions=(
            "The pressure on the concrete is even over the depth below the grout.",
            "The lug is a flat plate that bends about its weak axis.",
        ),
        limitations=(
            "Breakout of the concrete towards an edge is not checked and often governs near the edge of a pier. Check it by "
            "your concrete code.",
            "Bending of the base plate above the lug is not checked.",
            "Shear in one direction only.",
        ),
        sources=(A360, STATICS),
        related=("mechanical/G-6306", "mechanical/G-6308", "mechanical/G-6314"),
        formula=_formula,
    )
)

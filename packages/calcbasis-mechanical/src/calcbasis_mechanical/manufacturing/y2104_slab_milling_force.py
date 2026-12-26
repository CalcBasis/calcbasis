"""mechanical/Y-2104 — slab milling: average tangential force, torque and power."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GRAVITY, NPTEL_DRILL, scope_error

CALC_ID = "mechanical/Y-2104"


def _formula(v, ctx):
    d, width, feed, depth, z = v["diameter"], v["width"], v["feed_per_tooth"], v["depth"], v["teeth"]
    if depth > d / 2.0:
        raise scope_error(CALC_ID, "the depth is more than the radius of the cutter.", "Take off less in one pass.")
    force = v["force_constant"] / math.pi * width * feed ** v["feed_exponent"] * depth ** v["depth_exponent"]
    force *= z / d ** v["diameter_exponent"] * (GRAVITY if v["constant_gives"] == "kilogram_force" else 1.0)
    power = force * v["cutting_speed"] / 60000.0
    out = {
        "tangential_force": force,
        "torque": force * d / 2000.0,
        "power": power,
        "specific_force": force * math.pi * d / (width * depth * feed * z),
    }
    if v["efficiency"] is not None:
        out["motor_power"] = power / v["efficiency"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Slab milling: average tangential force, torque and power",
        version="1.0.0",
        summary="Average tangential force of a plain milling cutter from the power law of width, feed per tooth, depth, number of teeth and cutter diameter, with torque and power.",
        keywords=(
            "slab milling",
            "plain milling",
            "tangential force",
            "milling torque",
            "圆柱铣刀",
            "铣削力",
            "周铣",
            "平均切向力",
        ),
        inputs=(
            Param(
                "force_constant",
                "Constant of the material in the power law, for lengths in mm.",
                symbol="C_p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "constant_gives",
                "Unit of force that the constant gives.",
                kind="choice",
                choices=("newton", "kilogram_force"),
            ),
            Param("feed_exponent", "Exponent of the feed per tooth.", symbol="x", hard_max=2.0, hard_min=0.0),
            Param("depth_exponent", "Exponent of the depth of cut.", symbol="y", hard_max=2.0, hard_min=0.0),
            Param("diameter_exponent", "Exponent of the cutter diameter.", symbol="q", hard_max=2.0, hard_min=0.0),
            Param(
                "width", "Width of the surface milled.", unit="mm", symbol="B", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("feed_per_tooth", "Feed per tooth.", unit="mm", symbol="f_z", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "depth",
                "Depth of the layer, square to the surface.",
                unit="mm",
                symbol="a_e",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("teeth", "Number of teeth of the cutter.", symbol="z", hard_min=1.0, whole=True, hard_max=1000.0),
            Param("diameter", "Diameter of the cutter.", unit="mm", symbol="D", hard_min=0.0, hard_min_exclusive=True),
            Param("cutting_speed", "Cutting speed.", unit="m/min", symbol="v_c", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "efficiency",
                "Efficiency from motor to spindle.",
                symbol="η",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("tangential_force", "Tangential force, averaged over a turn.", "N", "F_t"),
            Output("torque", "Average torque at the arbor.", "N*m", "M"),
            Output("power", "Average cutting power.", "kW", "P"),
            Output("motor_power", "Power of the motor.", "kW", "P_m"),
            Output("specific_force", "Cutting power over the removal rate.", "MPa", "k_c"),
        ),
        formulas=(
            "F_t = C_p·B·f_z^x·a_e^y·z/(π·D^q)",
            "M = F_t·D/2000, P = F_t·v_c/60000",
            "P_m = P/η",
            "k_c = F_t·π·D/(B·a_e·f_z·z)",
        ),
        assumptions=(
            "The force is the average over a turn; the number of teeth in the cut and the helix angle do not change it.",
        ),
        limitations=(
            "The constant and the exponents belong together and to one tool material; take them from the same table.",
            "The peak force of a cutter with straight teeth is several times the average.",
            "The specific force in the results should lie near that of the material; if it does not, the constant has the wrong unit.",
        ),
        sources=(NPTEL_DRILL,),
        related=(
            "mechanical/Y-2103",
            "mechanical/Y-2101",
            "mechanical/Y-1201",
        ),
        formula=_formula,
    )
)

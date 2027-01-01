"""mechanical/B-202 — permissible assembly preload and tightening torque of a standard hexagon bolt (VDI 2230 table, generated)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import H_OVER_P, HALF_FLANK_ANGLE, ISO_68_1, VDI_2230, pitch_diameter, torque_lever_arms
from ._tightening import BOSSARD_TIGHTENING
from .b11_standard_parts import ISO_FASTENER_DIMENSIONS, lookup
from .b11_standard_parts import TABLE as PARTS
from .b56_iso898_properties import ISO_898_1_DATA
from .b56_iso898_properties import row as class_row

CALC_ID = "mechanical/B-202"
CLASSES = ("8.8", "10.9", "12.9")


def _formula(v, ctx):
    d = v["nominal_diameter"]
    parts = lookup(d)
    if parts is None:
        sizes = ", ".join(f"M{size:g}" for size in PARTS)
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: nominal diameter {d:g} mm is not one of the tabulated sizes ({sizes}).",
            hint="For other sizes or fine threads use mechanical/B-16 for the preload and mechanical/B-02-long "
            "for the torque.",
        )
    if d > 30.0:
        ctx.warn("hole_not_confirmed", "The M36 medium clearance hole was not confirmed from a public source.")
    pitch, face, hole = parts[0], parts[3], parts[6]
    mu = v["friction"]
    d2 = pitch_diameter(d, pitch)
    d3 = d - 1.25 * H_OVER_P * pitch - H_OVER_P * pitch / 6.0
    ds = (d2 + d3) / 2.0
    area = math.pi / 4.0 * ds**2
    yield_min = class_row(v["property_class"], d)[3]
    thread_arm = pitch / (2.0 * math.pi) + mu * d2 / (2.0 * math.cos(HALF_FLANK_ANGLE))
    combined = math.sqrt(1.0 + 3.0 * (3.0 * thread_arm / ds) ** 2)
    preload = v["utilization"] * yield_min * area / combined  # N
    d_km = (face + hole) / 2.0
    arm = sum(torque_lever_arms(d2, pitch, mu, mu, d_km))  # mm
    return {
        "permissible_preload": preload / 1000.0,
        "tightening_torque": preload * arm / 1000.0,
        "stress_area": area,
        "yield_strength": yield_min,
        "bearing_mean_diameter": d_km,
        "pitch": pitch,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Assembly preload and tightening torque of a standard hexagon bolt (VDI 2230 table values)",
        version="1.0.0",
        summary=(
            "Generates one row of the VDI 2230 assembly preload table for a standard ISO metric coarse hexagon "
            "bolt M3 to M36 of class 8.8, 10.9 or 12.9: the preload F_M,zul that brings the equivalent stress "
            "during torque tightening to 90 % of the minimum yield strength, and the torque M_A that produces it, "
            "with the same friction coefficient in the thread and under the head (bearing diameter of ISO 4014 "
            "and the medium ISO 273 clearance hole)."
        ),
        keywords=(
            "tightening torque table",
            "assembly preload",
            "F_M zul",
            "M_A",
            "拧紧力矩表",
            "装配预紧力",
            "VDI 2230",
            "8.8",
            "10.9",
            "12.9",
        ),
        inputs=(
            Param(
                "nominal_diameter",
                "Nominal diameter d of a first-choice coarse thread size (M3 to M36).",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
                metric_thread=True,
            ),
            Param("property_class", "ISO 898-1 property class.", kind="choice", choices=CLASSES),
            Param(
                "friction",
                "Friction coefficient μ, used for both the thread (μG) and the bearing face (μK). No default: see "
                "mechanical/B-201 for the friction classes; use the lowest expected value for the preload limit.",
                symbol="μ",
                hard_min=0.04,
                hard_max=0.30,
            ),
            Param(
                "utilization",
                "Share ν of the minimum yield strength allowed for the equivalent stress during tightening.",
                symbol="ν",
                default=0.9,
                default_reason="The VDI 2230 table and supplier tables are drawn up for 90 %.",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("permissible_preload", "Permissible assembly preload F_M,zul.", "kN", "F_{M,zul}"),
            Output("tightening_torque", "Tightening torque M_A for that preload.", "N*m", "M_A"),
            Output("stress_area", "Stress area A_s = π d_s²/4.", "mm**2", "A_s", intermediate=True),
            Output(
                "yield_strength", "Minimum yield strength R_p0.2 of the class.", "MPa", "R_{p0.2}", intermediate=True
            ),
            Output(
                "bearing_mean_diameter", "Mean bearing diameter D_km = (d_w + d_h)/2.", "mm", "D_km", intermediate=True
            ),
            Output("pitch", "Coarse pitch P.", "mm", "P", intermediate=True),
        ),
        formulas=(
            "F_M,zul = ν R_p0.2 A_s / √(1 + 3 [ (3/d_s) (P/(2π) + μ d_2 /(2 cos 30°)) ]²)",
            "M_A = F_M,zul (P/(2π) + μ d_2/(2 cos 30°) + μ D_km/2)",
        ),
        assumptions=(
            "Torque-controlled tightening of a shank bolt with a full-size stress area; d_w is the minimum bearing "
            "diameter of a product grade A hexagon head and d_h the medium clearance hole.",
            "Exact lever arms P/(2π) and 1/(2 cos 30°) are used; the guideline rounds them to 0.16 P and 0.58, which "
            "changes the torque by less than 1 %.",
        ),
        limitations=(
            "Gives the largest preload for the class, not the preload the joint needs; check the joint with the "
            "tightening factor (mechanical/B-200) and the working load.",
            "Socket head cap screws have a larger bearing face, so their torque for the same preload is a few "
            "per cent higher.",
            "Not for reduced-shank bolts, fine threads or tensioning methods without torque.",
        ),
        sources=(VDI_2230, BOSSARD_TIGHTENING, ISO_FASTENER_DIMENSIONS, ISO_898_1_DATA, ISO_68_1),
        related=("mechanical/B-16", "mechanical/B-02-long", "mechanical/B-200", "mechanical/B-201", "mechanical/B-11"),
        formula=_formula,
    )
)

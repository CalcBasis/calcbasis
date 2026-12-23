"""mechanical/M-1203 — stress concentration at a cross hole through a round shaft."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._notch_factors import LECTURE
from ._strength import optional

CALC_ID = "mechanical/M-1203"
SECTION = Source(
    title="Net section of a round bar with a cross hole",
    license_status="own_derivation",
    note="The hole takes a strip of the width d_h out of the circle: A = π·d²/4 − d_h·d and I = π·d⁴/64 − d_h·d³/12. The bending "
    "formula is the one printed in the lecture; the torsion formula treats the polar moment in the same way.",
)
# constants of K_t = A + B·x + C·√x with x = d_h/d
CURVES = {"tension": (3.0, -1.0, 0.0), "bending": (3.0, 1.4, -2.8), "torsion": (2.023, 0.0, -1.125)}


def factor(load: str, ratio: float) -> float:
    a, b, c = CURVES[load]
    return a + b * ratio + c * math.sqrt(ratio)


def _formula(v, ctx):
    d, hole = v["shaft_diameter"], v["hole_diameter"]
    x = hole / d
    if x > 0.3 * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the hole takes {x * 100:.3g} % of the shaft diameter; the curves are used up to 30 %.",
            hint="Use a finite element model for a larger hole.",
        )
    out = {f"{load}_factor": factor(load, x) for load in CURVES}
    full = {"tension": math.pi * d**2 / 4.0, "bending": math.pi * d**3 / 32.0, "torsion": math.pi * d**3 / 16.0}
    cut = {"tension": hole * d, "bending": hole * d**2 / 6.0, "torsion": hole * d**2 / 6.0}
    given = {"tension": "axial_force", "bending": "bending_moment", "torsion": "torque"}
    peaks = []
    for load, name in given.items():
        net = full[load] - cut[load]
        out[f"{load}_gross_factor"] = out[f"{load}_factor"] * full[load] / net
        if v[name] is None:
            continue
        nominal = abs(v[name]) * 1e3 / net
        out[f"{load}_nominal"] = nominal
        out[f"{load}_peak"] = out[f"{load}_factor"] * nominal
        peaks.append(nominal)
    if v["yield_strength"] is not None and any(peaks):
        # the peaks of tension and bending meet at the mouth of the hole; that of torsion lies beside them
        total = math.hypot(
            out.get("tension_peak", 0.0) + out.get("bending_peak", 0.0), math.sqrt(3.0) * out.get("torsion_peak", 0.0)
        )
        out["yield_safety"] = v["yield_strength"] / total
        if total > v["yield_strength"]:
            ctx.warn(
                "yields_at_hole",
                "The edge of the hole yields. A tough steel evens this out under steady load; under changing load it starts cracks.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Shaft with a cross hole: stress concentration",
        version="1.0.0",
        summary="Stress concentration factors of a cross hole, oil hole or pin hole through a solid shaft in tension, bending and "
        "torsion, on the net and on the full section, with the peak stresses from the loads.",
        keywords=(
            "transverse hole in shaft",
            "cross hole stress concentration",
            "radial hole Kt",
            "oil hole in shaft",
            "pin hole in shaft",
            "cross pin hole",
            "Kt shaft hole torsion",
            "轴上横孔",
            "径向孔应力集中",
            "销孔应力集中",
            "油孔应力集中",
            "横孔 Kt",
        ),
        inputs=(
            positive("shaft_diameter", "Diameter of the solid shaft.", "mm", "d"),
            positive("hole_diameter", "Diameter of the hole through the shaft; at most 0.3 of the shaft.", "mm", "d_h"),
            Param("axial_force", "Force along the shaft.", unit="kN", symbol="F", required=False),
            Param(
                "bending_moment",
                "Bending moment, with the mouths of the hole at the stressed fibres.",
                unit="N*m",
                symbol="M_b",
                required=False,
            ),
            Param("torque", "Torque.", unit="N*m", symbol="T", required=False),
            optional("yield_strength", "Yield strength.", "MPa", "R_e"),
        ),
        outputs=(
            Output("tension_factor", "Factor in tension, on the net section.", "1", "K_z"),
            Output("bending_factor", "Factor in bending, on the net section.", "1", "K_b"),
            Output("torsion_factor", "Factor in torsion, shear stress on the net section.", "1", "K_t"),
            Output("tension_gross_factor", "Factor in tension on the full section.", "1", "K_zg"),
            Output("bending_gross_factor", "Factor in bending on the full section.", "1", "K_bg"),
            Output("torsion_gross_factor", "Factor in torsion on the full section.", "1", "K_tg"),
            Output("tension_nominal", "Nominal stress from the force.", "MPa", "σ_z"),
            Output("bending_nominal", "Nominal stress from the bending moment.", "MPa", "σ_b"),
            Output("torsion_nominal", "Nominal shear stress from the torque.", "MPa", "τ_t"),
            Output("tension_peak", "Peak stress from the force.", "MPa", "σ_zmax"),
            Output("bending_peak", "Peak stress from the bending moment.", "MPa", "σ_bmax"),
            Output("torsion_peak", "Peak shear stress from the torque.", "MPa", "τ_max"),
            Output("yield_safety", "Yield strength over the equivalent peak stress.", "1", "S_F"),
        ),
        formulas=(
            "x = d_h/d, K_z = 3 − x, K_b = 3 + 1.4·x − 2.8·√x, K_t = 2.023 − 1.125·√x",
            "σ_z = F/(π·d²/4 − d_h·d)",
            "σ_b = M_b/(π·d³/32 − d_h·d²/6)",
            "τ_t = T/(π·d³/16 − d_h·d²/6)",
            "σ_zmax = K_z·σ_z, σ_bmax = K_b·σ_b, τ_max = K_t·τ_t",
            "S_F = R_e/√[(σ_zmax + σ_bmax)² + 3·τ_max²]",
        ),
        assumptions=(
            "Solid round shaft, elastic; the hole runs through the axis at right angles.",
            "The peaks of all loads are added as if they met at one point, which is on the safe side.",
        ),
        limitations=(
            "Holes up to 0.3 of the shaft diameter.",
            "Hollow shafts, blind holes and slanted oil holes are not covered.",
            "Under torsion the highest normal stress at the edge is about twice K_t·τ_t.",
            "For a fatigue check use the hosted calculation mechanical/M-2012, which takes this factor as the fatigue notch factor.",
        ),
        sources=(LECTURE, SECTION),
        related=("mechanical/M-1204", "mechanical/M-1201", "mechanical/M-1208"),
        formula=_formula,
    )
)

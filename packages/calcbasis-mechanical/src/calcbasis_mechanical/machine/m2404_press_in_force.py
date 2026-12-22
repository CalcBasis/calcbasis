"""mechanical/M-2404 — force and work to press an interference fit together and apart."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._press_fit import GEOMETRY, INTERFERENCE_LOSS, LAME, MATERIAL, effective, friction, joint_pressure, ratios

CALC_ID = "mechanical/M-2404"

FORCE = Source(
    title="Friction force of a pressed joint",
    license_status="own_derivation",
    note="The force grows in proportion to the length already joined, up to μ·p·π·d·l, so the work is half the final "
    "force times the length.",
)


def _formula(v, ctx):
    big, small = ratios(CALC_ID, v)
    pressure = joint_pressure(v, big, small, effective(CALC_ID, v, "interference"))
    normal = pressure * math.pi * v["joint_diameter"] * v["joint_length"] / 1e3  # kN
    force = v["friction_pressing_in"] * normal
    out = {
        "joint_pressure": pressure,
        "press_in_force": force,
        "press_in_work": force * v["joint_length"] / 2.0,
        "shaft_stress": force * 1e3 / (math.pi / 4.0 * (v["joint_diameter"] ** 2 - v["shaft_bore"] ** 2)),
    }
    if v["friction_pressing_out"] is not None:
        out["press_out_force"] = v["friction_pressing_out"] * normal
    if v["press_force"] is not None:
        needed = max(force, out.get("press_out_force", 0.0))
        out["press_reserve"] = v["press_force"] / needed
        if v["press_force"] < needed:
            ctx.warn(
                "press_too_small",
                f"The press gives {v['press_force']:g} kN, but {needed:.4g} kN are needed.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Interference fit: force to press in and press out",
        version="1.0.0",
        summary=(
            "Largest force and work needed to press a shaft into a hub with a cylindrical interference fit, the "
            "force to press it out again, the compressive stress this puts in the shaft and the reserve of a given "
            "press."
        ),
        keywords=(
            "press-in force",
            "press fit force",
            "assembly force",
            "press-out force",
            "arbor press",
            "interference fit",
            "压入力",
            "压出力",
            "压装力",
            "压力机吨位",
            "过盈配合",
        ),
        inputs=(
            *GEOMETRY,
            Param(
                "interference",
                "Interference on the diameter; take the largest of the fit.",
                unit="um",
                symbol="U",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            INTERFERENCE_LOSS,
            friction("friction_pressing_in", "Friction coefficient while pressing in.", "μ_in", True),
            friction("friction_pressing_out", "Friction coefficient when the joint breaks loose (optional).", "μ_out"),
            Param(
                "press_force",
                "Force of the press at hand (optional).",
                unit="kN",
                symbol="F_p",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            *MATERIAL,
        ),
        outputs=(
            Output("press_in_force", "Force at the end of the press stroke.", "kN", "F_in"),
            Output("press_out_force", "Force to break the joint loose.", "kN", "F_out"),
            Output("joint_pressure", "Joint pressure.", "MPa", "p"),
            Output("press_in_work", "Work of pressing in.", "J", "W"),
            Output("shaft_stress", "Compressive stress in the shaft from the press force.", "MPa", "σ_c"),
            Output("press_reserve", "Force of the press over the force needed.", "1", "F_p/F"),
        ),
        formulas=(
            "K = [(1 + Q²)/(1 − Q²) + ν_h]/E_h + [(1 + q²)/(1 − q²) − ν_s]/E_s, Q = d/D, q = d_i/d",
            "p = (U − G)/(d·K)",
            "F_in = μ_in·p·π·d·l",
            "F_out = μ_out·p·π·d·l",
            "W = F_in·l/2",
            "σ_c = 4·F_in/[π·(d² − d_i²)]",
        ),
        assumptions=(
            "Hub and shaft are elastic, round and equally long; the pressure is the same everywhere in the joint.",
            "The friction coefficient stays the same over the whole stroke.",
        ),
        limitations=(
            "Seizing, tilting and a missing lead-in chamfer raise the force; allow a reserve.",
            "The friction coefficients have to come from a standard or from tests; oil, coating and material pairing "
            "change them a lot.",
            "Buckling of a slender shaft in the press is not checked.",
        ),
        sources=(LAME, FORCE),
        related=("mechanical/M-2401", "mechanical/M-2405", "mechanical/M-1003"),
        formula=_formula,
    )
)

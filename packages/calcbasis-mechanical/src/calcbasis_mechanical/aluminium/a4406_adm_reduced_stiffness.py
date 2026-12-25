"""mechanical/A-4406 — reduced stiffness for the stability analysis of aluminium frames (Aluminum Design Manual 2020)."""

from __future__ import annotations

from math import pi

from calcbasis import Calculation, Output, register

from ._adm2020 import ADM_NOTE, lecture_basis, optional_load
from ._en1999 import EPS, positive

CALC_ID = "mechanical/A-4406"
SHARE = 0.8


def _formula(v, ctx):
    modulus = SHARE * v["modulus"]
    bending = modulus * v["inelastic_factor"] * v["inertia"]  # N·mm²
    out = {
        "reduced_modulus": modulus,
        "bending_stiffness": bending / 1.0e9,
        "stiffness_ratio": SHARE * v["inelastic_factor"],
    }
    if v["area"] is not None:
        out["axial_stiffness"] = modulus * v["area"] / 1.0e3
    if v["length"] is not None:
        critical = pi**2 * bending / v["length"] ** 2 / 1.0e3
        out["elastic_load"] = critical
        if v["axial_force"] is not None:
            share = v["axial_force"] / critical
            out["load_ratio"] = share
            if share < 1.0 - EPS:
                out["amplifier"] = 1.0 / (1.0 - share)
            else:
                ctx.warn("unstable", "The force reaches the elastic buckling load with reduced stiffness.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Reduced stiffness for the stability analysis of aluminium frames (US manual 2020)",
        version="1.0.0",
        summary=(
            "Bending and axial stiffness to enter in a second-order analysis of an aluminium frame, with 0.8·E and the factor "
            "tau_b on the second moment of area, by the Aluminum Design Manual 2020."
        ),
        keywords=(
            "aluminum frame second-order analysis 0.8E",
            "aluminum direct analysis stiffness reduction tau_b",
            "ADM 2020 C.2 analysis stiffness",
            "美标 铝框架 刚度折减 0.8E",
            "铝合金 框架 二阶分析 折减刚度 美标",
        ),
        inputs=(
            positive("inertia", "Second moment of area for the bending that is analysed.", "mm**4", "I"),
            positive(
                "inelastic_factor",
                "Factor tau_b on the second moment of area, from section C.2 of your copy of the specification.",
                "1",
                "τ_b",
                hard_max=1.0,
            ),
            positive("area", "Cross-section area.", "mm**2", "A", required=False),
            positive("length", "Buckling length of the member in this plane.", "mm", "L", required=False),
            optional_load(
                "axial_force", "Compression at the level of the strength check, factored if you use lrfd.", "kN", "P"
            ),
            positive(
                "modulus",
                "Modulus of elasticity.",
                "MPa",
                "E",
                default=68948.0,
                default_reason="10 000 ksi, the round value behind the 8000 ksi of the source.",
            ),
        ),
        outputs=(
            Output("reduced_modulus", "Modulus of elasticity to enter.", "MPa", "E_r"),
            Output("bending_stiffness", "Bending stiffness to enter.", "kN*m**2", "K_b"),
            Output("axial_stiffness", "Axial stiffness to enter.", "kN", "K_a"),
            Output("elastic_load", "Elastic buckling load with this stiffness.", "kN", "P_e"),
            Output("amplifier", "Growth of a moment inside the member through the axial force.", "1", "B"),
            Output("stiffness_ratio", "Reduced over full bending stiffness.", "1", "r", intermediate=True),
            Output("load_ratio", "Force over this buckling load.", "1", "n", intermediate=True),
        ),
        formulas=(
            "E_r = 0.8·E",
            "K_b = E_r·τ_b·I, r = 0.8·τ_b",
            "K_a = E_r·A",
            "P_e = π²·K_b/L²",
            "n = P/P_e, B = 1/(1 − n)",
        ),
        assumptions=(
            ADM_NOTE,
            "The reduced values are for the analysis that finds forces and moments for the strength check.",
            "The growth B is that of a pin-ended member with an even moment. It is ordinary beam-column theory.",
        ),
        limitations=(
            "The source names tau_b but not its formula, so you enter it yourself.",
            "The analysis must also count P-Δ and P-δ effects, shear and axial strain, and frames that stand out of plumb.",
            "For allowable stress design, read in your specification which load level the analysis needs.",
        ),
        sources=(lecture_basis("Slide 69", "What the analysis must account for."),),
        related=("mechanical/A-4401", "mechanical/A-4203", "mechanical/A-2302"),
        formula=_formula,
    )
)

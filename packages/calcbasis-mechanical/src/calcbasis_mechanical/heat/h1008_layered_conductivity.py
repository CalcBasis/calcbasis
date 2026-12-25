"""mechanical/H-1008 — effective conductivity of layered material."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import CONTACT, layer_table, own

CALC_ID = "mechanical/H-1008"


LAYERED = own(
    "Conduction in a stack of thin layers",
    "Derived from Fourier's law: resistances in series across the layers, conductances in parallel along them, and "
    "the rotation of the conductivity tensor; no empirical constant is used.",
)


def _formula(v, ctx):
    rows = v["layers"]
    d = sum(r["thickness"] for r in rows) / 1000.0
    contacts = sum(r["contact_resistance"] for r in rows)
    resistance = contacts + sum(r["thickness"] / 1000.0 / r["conductivity"] for r in rows)
    across = d / resistance
    along = sum(r["thickness"] / 1000.0 * r["conductivity"] for r in rows) / d
    c, s = math.cos(math.radians(v["angle"])), math.sin(math.radians(v["angle"]))
    plate = across * c * c + along * s * s
    return {
        "across": across,
        "along": along,
        "ratio": along / across,
        "plate_conductivity": plate,
        "rod_conductivity": 1.0 / (c * c / across + s * s / along),
        "drift_angle": math.degrees(math.atan2((along - across) * s * c, plate)),
        "unit_thickness": 1000.0 * d,
        "contact_share": contacts / resistance,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Effective conductivity of layered and orthotropic material",
        version="1.0.0",
        summary=(
            "Conductivity of a stack of thin layers along and across the layers, contact resistances included, "
            "and in a direction at an angle to them, with the angle by which the heat drifts sideways: laminates, "
            "printed boards, wound coils, wood, rolled graphite."
        ),
        keywords=(
            "effective thermal conductivity laminate",
            "orthotropic conductivity",
            "anisotropic conductivity at an angle",
            "PCB in-plane through-plane conductivity",
            "rule of mixtures conductivity",
            "层叠材料等效导热系数",
            "各向异性导热",
            "正交各向异性",
            "电路板导热系数",
            "叠片铁芯导热系数",
        ),
        inputs=(
            layer_table("Layers of one repeating unit.", CONTACT),
            Param(
                "angle",
                "Angle between the temperature gradient, or the axis of a cut piece, and the normal of the layers.",
                unit="deg",
                symbol="θ",
                hard_min=0.0,
                hard_max=90.0,
                default=0.0,
                default_reason="straight across the layers",
            ),
        ),
        outputs=(
            Output("across", "Conductivity across the layers.", "W/(m*K)", "k_n"),
            Output("along", "Conductivity along the layers.", "W/(m*K)", "k_p"),
            Output("ratio", "Conductivity along over that across.", "1", "x_k"),
            Output("plate_conductivity", "Conductivity through a wide plate cut at the angle.", "W/(m*K)", "k_θ"),
            Output("rod_conductivity", "Conductivity along a long thin rod cut at the angle.", "W/(m*K)", "k_r"),
            Output("drift_angle", "Angle between the heat flow in the wide plate and its normal.", "deg", "ψ"),
            Output("unit_thickness", "Thickness of the repeating unit.", "mm", "d"),
            Output("contact_share", "Share of the contacts in the resistance across the layers.", "1", "x_c"),
        ),
        formulas=(
            "d = Σ d_i, k_n = d/Σ(d_i/k_i + r_i), k_p = Σ(k_i·d_i)/d, x_k = k_p/k_n",
            "k_θ = k_n·cos²θ + k_p·sin²θ",
            "1/k_r = cos²θ/k_n + sin²θ/k_p",
            "tan ψ = (k_p − k_n)·sin θ·cos θ/k_θ",
            "x_c = Σ r_i/Σ(d_i/k_i + r_i)",
        ),
        assumptions=(
            "The layers are thin beside the body, so the stack acts as one material with two conductivities.",
            "Each layer conducts equally in all directions.",
        ),
        limitations=(
            (
                "Fibres, woven cloth and copper planes with holes need a model of their own; heat that enters at a "
                "spot smaller than a few layers does not see the mean values."
            ),
            "A real cut piece lies between the wide plate and the thin rod.",
        ),
        sources=(LAYERED,),
        related=(
            "mechanical/H-1001",
            "mechanical/H-1005",
            "mechanical/H-1301",
        ),
        formula=_formula,
    )
)

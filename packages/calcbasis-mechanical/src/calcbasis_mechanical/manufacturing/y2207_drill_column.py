"""mechanical/Y-2207 — buckling and torsion of a long drill."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import COLUMN

CALC_ID = "mechanical/Y-2207"


def _formula(v, ctx):
    size = v["section_share"] * v["drill_diameter"]
    second = math.pi * size**4 / 64.0
    load = math.pi**2 * 1000.0 * v["elastic_modulus"] * second / (v["length_factor"] * v["free_length"]) ** 2
    pressure = 4.0 * v["thrust"] / (math.pi * size**2)
    shear = 16000.0 * v["torque"] / (math.pi * size**3)
    safety = load / v["thrust"]
    if safety < v["wanted_safety"]:
        ctx.warn(
            "may_buckle", "The safety against buckling is below the value wanted: use a shorter drill or less feed."
        )
    if v["length_factor"] * v["free_length"] < 40.0 * size / 4.0:
        ctx.warn("short_drill", "The drill is short: its strength governs, not buckling by Euler's formula.")
    out = {
        "equivalent_diameter": size,
        "buckling_load": load,
        "safety": safety,
        "longest_length": v["free_length"] * math.sqrt(safety / v["wanted_safety"]),
        "compression": pressure,
        "shear_stress": shear,
        "equivalent_stress": math.sqrt(pressure**2 + 3.0 * shear**2),
    }
    if v["shear_modulus"] is not None:
        out["twist"] = math.degrees(v["torque"] * v["free_length"] / (v["shear_modulus"] * 2.0 * second))
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Buckling and torsion of a long drill",
        version="1.0.0",
        summary="Buckling load of a drill between chuck and point, safety and longest free length for a thrust, with shear, compression and twist from the torque, on an equivalent round section.",
        keywords=(
            "drill buckling",
            "long drill",
            "thrust",
            "torsion",
            "drill breakage",
            "麻花钻",
            "压杆稳定",
            "钻头折断",
            "扭转强度",
            "细长钻",
        ),
        inputs=(
            Param(
                "drill_diameter", "Diameter of the drill.", unit="mm", symbol="D", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "section_share",
                "Diameter of a round bar with the same least stiffness over the drill diameter; from the maker or a bending test.",
                symbol="k_s",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "free_length", "Length out of the chuck.", unit="mm", symbol="L", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity of the drill.",
                unit="GPa",
                symbol="E",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shear_modulus",
                "Shear modulus of the drill.",
                unit="GPa",
                symbol="G",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("thrust", "Thrust.", unit="N", symbol="F", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "torque",
                "Torque.",
                unit="N*m",
                symbol="M",
                required=False,
                default=0.0,
                default_reason="thrust only",
                hard_min=0.0,
            ),
            Param(
                "length_factor",
                "Buckling length over free length.",
                symbol="β",
                required=False,
                default=0.6991556596428411,
                default_reason="held in the chuck, point guided by the hole",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wanted_safety",
                "Safety against buckling wanted.",
                symbol="S_w",
                required=False,
                default=2.0,
                default_reason="an example; choose your own",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("equivalent_diameter", "Diameter of the equivalent round bar.", "mm", "d_e"),
            Output("buckling_load", "Buckling load.", "N", "F_k"),
            Output("safety", "Safety against buckling.", "1", "S"),
            Output("longest_length", "Longest free length for the safety wanted.", "mm", "L_x"),
            Output("compression", "Mean compression on the equivalent bar.", "MPa", "σ"),
            Output("shear_stress", "Shear stress of the equivalent bar.", "MPa", "τ"),
            Output("equivalent_stress", "Equivalent stress by von Mises.", "MPa", "σ_v"),
            Output("twist", "Twist over the free length.", "deg", "φ"),
        ),
        formulas=(
            "d_e = k_s·D, I = π·d_e⁴/64",
            "F_k = π²·E·I/(β·L)²",
            "L_x = L·√(F_k/(S_w·F))",
            "τ = 16·M/(π·d_e³), σ_v = √(σ² + 3·τ²)",
        ),
        assumptions=(
            "The flutes are replaced by a round bar over the whole free length.",
            "The point stays in place, as in a started hole.",
        ),
        limitations=(
            "Before the point has a hold the drill is free at its tip: use a length factor of 2.",
            "The torque lowers the buckling load a little; this is not included.",
        ),
        sources=(COLUMN,),
        related=(
            "mechanical/Y-2202",
            "mechanical/Y-2204",
            "mechanical/Y-2206",
        ),
        formula=_formula,
    )
)

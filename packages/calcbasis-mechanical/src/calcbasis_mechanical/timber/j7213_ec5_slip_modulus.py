"""mechanical/J-7213 — slip modulus and slip of a timber joint (Eurocode 5)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import EC5_SCOPE, en1995

CALC_ID = "mechanical/J-7213"


def _formula(v, ctx):
    density = v["density_1"]
    if v["density_2"] is not None:
        density = math.sqrt(density * v["density_2"])
    size, root = v["diameter"], density**1.5
    modulus = {
        "dowel": root * size / 23.0,
        "nail": root * size**0.8 / 30.0,
        "staple": root * size**0.8 / 80.0,
        "ring": density * size / 2.0,
        "toothed_c1": 1.5 * density * size / 4.0,
        "toothed_c10": density * size / 2.0,
    }[v["fastener"]]
    if v["stiff_member"] == "yes":
        modulus *= 2.0
    stiffness = v["planes"] * modulus / 1000.0
    elastic = v["force"] / stiffness
    return {
        "slip_modulus": modulus,
        "ultimate_modulus": 2.0 * modulus / 3.0,
        "joint_stiffness": stiffness,
        "slip": v["clearance"] + elastic,
        "final_slip": v["clearance"] + elastic * (1.0 + v["creep_factor"]),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Slip modulus and slip of a timber joint (Eurocode 5)",
        version="1.0.0",
        summary="Slip modulus of nails, staples, screws, bolts, dowels and timber connectors, and the slip of a joint at once and after creep.",
        keywords=(
            "slip modulus",
            "Kser",
            "joint stiffness",
            "creep",
            "split ring",
            "shear plate",
            "滑移模量",
            "连接刚度",
            "连接变形",
            "Eurocode 5",
            "EN 1995-1-1",
            "timber",
            "connection",
            "木结构",
            "连接",
        ),
        inputs=(
            Param(
                "fastener",
                "dowel: also bolts, screws and nails in predrilled holes. nail: without predrilled holes. staple. ring: split rings type A and shear plates type B. toothed_c1: toothed plates C1 to C9. toothed_c10: C10 and C11.",
                kind="choice",
                choices=("dowel", "nail", "staple", "ring", "toothed_c1", "toothed_c10"),
            ),
            Param(
                "diameter",
                "Diameter of the fastener, or of the connector.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
                metric_thread=True,
            ),
            Param(
                "density_1",
                "Mean density of member 1, for example 420 kg/m³ for C24.",
                unit="kg/m**3",
                symbol="ρ_m1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "density_2",
                "Mean density of member 2 if it differs.",
                unit="kg/m**3",
                symbol="ρ_m2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "stiff_member",
                "yes: the other member is steel or concrete.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="timber to timber",
            ),
            Param(
                "planes",
                "Fasteners times shear planes in the joint.",
                symbol="n",
                required=False,
                default=1.0,
                default_reason="one fastener with one plane",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "force",
                "Force on the joint in service.",
                unit="kN",
                symbol="F_J",
                required=False,
                default=0.0,
                default_reason="only the stiffness is wanted",
                hard_min=0.0,
            ),
            Param(
                "clearance",
                "Play of bolts in their holes, up to 1 mm.",
                unit="mm",
                symbol="c",
                required=False,
                default=0.0,
                default_reason="tight fasteners",
                hard_min=0.0,
            ),
            Param(
                "creep_factor",
                "Factor k_def for the joint: twice the value of the timber if both members creep alike.",
                symbol="k_def",
                required=False,
                default=0.0,
                default_reason="no creep",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("slip_modulus", "Slip modulus in service, per shear plane and fastener.", "N/mm", "K_ser"),
            Output("ultimate_modulus", "Slip modulus for strength checks.", "N/mm", "K_u"),
            Output("joint_stiffness", "Stiffness of the whole joint in service.", "kN/mm", "K_J"),
            Output("slip", "Slip at once, with the clearance.", "mm", "u_inst"),
            Output("final_slip", "Slip after creep.", "mm", "u_fin"),
        ),
        formulas=(
            "dowels, bolts, screws, predrilled nails: K_ser = ρ_m^1.5·d/23",
            "nails: ρ_m^1.5·d^0.8/30, staples: ρ_m^1.5·d^0.8/80",
            "rings, shear plates, C10, C11: ρ_m·d/2, C1 to C9: 1.5·ρ_m·d/4",
            "ρ_m = √(ρ_m1·ρ_m2), steel or concrete: 2·K_ser",
            "K_u = 2/3·K_ser, u_inst = c + F_J/(n·K_ser), u_fin = c + F_J·(1 + k_def)/(n·K_ser)",
        ),
        assumptions=(
            "All fasteners share the force evenly.",
            "The whole force counts as lasting in the final slip. For a mix of loads use the lasting part for the creep.",
        ),
        limitations=(
            EC5_SCOPE,
            "The density is the mean one here, not the characteristic one.",
            "For members that creep differently k_def of the joint is 2·√(k_def,1·k_def,2).",
        ),
        sources=(en1995("7.1, Table 7.1, 2.2.2, 2.2.3, 2.3.2.2", "Slip moduli, equations 2.1, 2.9 and 7.1."),),
        related=(
            "mechanical/J-7201",
            "mechanical/J-7202",
            "mechanical/J-5103",
        ),
        formula=_formula,
    )
)

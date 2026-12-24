"""mechanical/C-8111 — Springs and damping of a foundation on an elastic half-space."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import llnl_soil_structure, positive
from ._machine import SCOPE_FREE

CALC_ID = "mechanical/C-8111"


def _formula(v, ctx):
    g, nu, rho = v["shear_modulus"] * 1000.0, v["poisson_ratio"], v["soil_density"]
    b, length = v["base_width"], v["base_length"]
    if v["shape"] == "round":
        if length is not None:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: a round base has one diameter.",
                hint="Give the diameter as base_width and leave base_length out.",
            )
        flat = tilt = twist = b / 2.0
    else:
        if length is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a rectangular base needs base_length.",
                hint="Give both sides, or set shape to round.",
            )
        flat = math.sqrt(b * length / math.pi)
        tilt = (b**3 * length / (3.0 * math.pi)) ** 0.25
        twist = (b * length * (b**2 + length**2) / (6.0 * math.pi)) ** 0.25
    wave = math.sqrt(rho * g)
    kz = 4.0 * g * flat / (1.0 - nu)
    kx = 32.0 * (1.0 - nu) * g * flat / (7.0 - 8.0 * nu)
    kr = 8.0 * g * tilt**3 / (3.0 * (1.0 - nu))
    kt = 16.0 * g * twist**3 / 3.0
    result = {
        "vertical_stiffness": kz,
        "horizontal_stiffness": kx,
        "rocking_stiffness": kr,
        "torsional_stiffness": kt,
        "vertical_dashpot": 3.4 * flat**2 * wave / (1.0 - nu),
        "horizontal_dashpot": 18.4 * (1.0 - nu) * flat**2 * wave / (7.0 - 8.0 * nu),
        "translation_radius": flat,
        "rocking_radius": tilt,
        "torsion_radius": twist,
    }
    turn = 2.0 * math.pi
    if v["mass"] is not None:
        bz = (1.0 - nu) * v["mass"] / (4.0 * rho * flat**3)
        bx = (7.0 - 8.0 * nu) * v["mass"] / (32.0 * (1.0 - nu) * rho * flat**3)
        result.update(vertical_damping=0.425 / math.sqrt(bz), horizontal_damping=0.288 / math.sqrt(bx))
        result.update(
            vertical_frequency=math.sqrt(kz / v["mass"]) / turn, horizontal_frequency=math.sqrt(kx / v["mass"]) / turn
        )
    if v["rocking_inertia"] is not None:
        br = 3.0 * (1.0 - nu) * v["rocking_inertia"] / (8.0 * rho * tilt**5)
        result.update(
            rocking_dashpot=0.8 * tilt**4 * wave / ((1.0 - nu) * (1.0 + br)),
            rocking_damping=0.15 / ((1.0 + br) * math.sqrt(br)),
        )
        result["rocking_frequency"] = math.sqrt(kr / v["rocking_inertia"]) / turn
        if br > 1.0:
            ctx.warn(
                "little_rocking_damping",
                "The soil carries away little energy in rocking. The damping inside the soil then matters more.",
            )
    if v["torsional_inertia"] is not None:
        bt = v["torsional_inertia"] / (rho * twist**5)
        result.update(
            torsional_dashpot=math.sqrt(kt * v["torsional_inertia"]) / (1.0 + 2.0 * bt),
            torsional_damping=0.5 / (1.0 + 2.0 * bt),
        )
        result["torsional_frequency"] = math.sqrt(kt / v["torsional_inertia"]) / turn
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Springs and damping of a foundation on an elastic half-space",
        version="1.0.0",
        summary="Stiffness, damping and damping ratios of a rigid footing on an elastic half-space for vertical, sliding, rocking and twisting vibration, from the shear modulus of the soil and a circle of equal effect.",
        keywords=(
            "elastic half-space",
            "half-space analog",
            "lumped parameter",
            "radiation damping",
            "shear modulus",
            "machine foundation",
            "soil spring",
            "弹性半空间",
            "比拟法",
            "集总参数法",
            "辐射阻尼",
            "等效半径",
            "剪切模量",
            "动力机器基础",
            "基础阻尼",
        ),
        inputs=(
            positive("shear_modulus", "Dynamic shear modulus of the soil, ρ·v_s² for small strain.", "MPa", "G"),
            Param("poisson_ratio", "Poisson ratio of the soil.", unit="1", symbol="ν", hard_min=0.0, hard_max=0.5),
            positive("soil_density", "Density of the soil.", "t/m**3", "ρ"),
            Param(
                "shape",
                "Shape of the base.",
                kind="choice",
                choices=("rectangle", "round"),
                default="rectangle",
                default_reason="most blocks are rectangular",
            ),
            positive("base_width", "Side of the base across the axis of rocking, or the diameter.", "m", "B"),
            positive(
                "base_length",
                "Side of the base along the axis of rocking. Leave out for a round base.",
                "m",
                "L",
                False,
            ),
            positive(
                "mass", "Mass of the foundation with the machine, for damping ratios and frequencies.", "t", "m", False
            ),
            positive(
                "rocking_inertia",
                "Mass moment of inertia about the axis of rocking at the bottom of the base (C-8007).",
                "t*m**2",
                "I_ψ",
                False,
            ),
            positive(
                "torsional_inertia", "Mass moment of inertia about the vertical axis (C-8007).", "t*m**2", "I_t", False
            ),
        ),
        outputs=(
            Output("vertical_stiffness", "Vertical stiffness.", "kN/m", "K_v"),
            Output("horizontal_stiffness", "Stiffness against sliding.", "kN/m", "K_h"),
            Output("rocking_stiffness", "Stiffness against rocking.", "kN*m/rad", "K_r"),
            Output("torsional_stiffness", "Stiffness against twisting.", "kN*m/rad", "K_t"),
            Output("vertical_dashpot", "Vertical damping constant.", "kN*s/m", "C_v"),
            Output("horizontal_dashpot", "Damping constant of sliding.", "kN*s/m", "C_h"),
            Output("rocking_dashpot", "Damping constant of rocking.", "kN*m*s/rad", "C_r"),
            Output("torsional_dashpot", "Damping constant of twisting.", "kN*m*s/rad", "C_t"),
            Output("vertical_damping", "Damping ratio of the vertical vibration.", "1", "ζ_v"),
            Output("horizontal_damping", "Damping ratio of sliding.", "1", "ζ_h"),
            Output("rocking_damping", "Damping ratio of rocking.", "1", "ζ_r"),
            Output("torsional_damping", "Damping ratio of twisting.", "1", "ζ_t"),
            Output("vertical_frequency", "Natural frequency of the vertical vibration.", "Hz", "f_v"),
            Output("horizontal_frequency", "Natural frequency of sliding alone.", "Hz", "f_h"),
            Output("rocking_frequency", "Natural frequency of rocking alone, about the base.", "Hz", "f_r"),
            Output("torsional_frequency", "Natural frequency of twisting.", "Hz", "f_t"),
            Output("translation_radius", "Radius of the equal circle for vertical movement and sliding.", "m", "r_0"),
            Output("rocking_radius", "Radius of the equal circle for rocking.", "m", "r_r"),
            Output("torsion_radius", "Radius of the equal circle for twisting.", "m", "r_t"),
        ),
        formulas=(
            "r_0 = √(B·L/π), r_r = (B³·L/(3·π))^(1/4), r_t = (B·L·(B² + L²)/(6·π))^(1/4)",
            "K_v = 4·G·r_0/(1 − ν), K_h = 32·(1 − ν)·G·r_0/(7 − 8·ν)",
            "K_r = 8·G·r_r³/(3·(1 − ν)), K_t = 16·G·r_t³/3",
            "C_v = 3.4·r_0²·√(ρ·G)/(1 − ν), C_h = 18.4·(1 − ν)·r_0²·√(ρ·G)/(7 − 8·ν)",
            "B_v = (1 − ν)·m/(4·ρ·r_0³), B_h = (7 − 8·ν)·m/(32·(1 − ν)·ρ·r_0³)",
            "B_r = 3·(1 − ν)·I_ψ/(8·ρ·r_r⁵), B_t = I_t/(ρ·r_t⁵)",
            "C_r = 0.8·r_r⁴·√(ρ·G)/((1 − ν)·(1 + B_r)), C_t = √(K_t·I_t)/(1 + 2·B_t)",
            "ζ_v = 0.425/√B_v, ζ_h = 0.288/√B_h",
            "ζ_r = 0.15/((1 + B_r)·√B_r), ζ_t = 0.5/(1 + 2·B_t)",
        ),
        assumptions=(
            "The soil is uniform and elastic to a great depth, and the base lies on its surface.",
            "The constants do not change with the frequency.",
            "The damping is only that of waves that carry energy away. Damping inside the soil comes on top.",
        ),
        limitations=(
            SCOPE_FREE,
            "Layers and rock near the base send waves back. The damping is then much smaller than this theory says.",
            "Measured damping is often below these values, in vertical vibration most of all.",
            "The shear modulus falls with the strain. Use the value for the strain below the foundation.",
        ),
        sources=(
            llnl_soil_structure(
                "Tables 3.1 to 3.3",
                "Springs, dashpots, mass ratios, damping ratios and equal radii of the half-space analog.",
            ),
        ),
        related=(
            "mechanical/C-8002",
            "mechanical/C-8003",
            "mechanical/C-8101",
            "mechanical/C-8007",
        ),
        formula=_formula,
    )
)

"""mechanical/G-7103 — axially loaded cold-formed compression members, IS 801:1975."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._is801 import KSC, NOTE_LOADS, POS, SP_6_5, E, G, column_stress, is_801, refuse, yield_param

CALC_ID = "mechanical/G-7103"
TORSION = ("shear_centre_distance", "torsion_constant", "warping_constant", "torsional_effective_length")


def _formula(v, ctx):
    fy, q = v["yield_strength"] / KSC, v["form_factor"]
    rx, ry, area = v["radius_x"], v["radius_y"], v["area"]
    lx, ly = v["effective_length_x"] / rx, v["effective_length_y"] / ry
    slenderness = max(lx, ly)
    if slenderness > 300.0:
        raise refuse(
            CALC_ID,
            "out_of_scope",
            f"KL/r = {slenderness:.0f} is above 300, the limit during construction.",
            "Add bracing or use a larger section.",
        )
    if slenderness > 200.0:
        ctx.warn("slenderness_limit", "KL/r is above 200, which 6.6.3 allows only during construction.")
    flexural = column_stress(slenderness, fy, q, v["thickness"])
    allowed = flexural
    out = {"slenderness": slenderness, "flexural_stress": flexural * KSC}
    if v["shape"] == "singly_symmetric":
        missing = [name for name in TORSION if v[name] is None]
        if missing:
            raise refuse(
                CALC_ID,
                "missing_input",
                f"a singly symmetric open section needs {', '.join(missing)}.",
                "Enter the torsion properties, or choose no_torsion if the member is braced against twisting.",
            )
        x0 = v["shear_centre_distance"]
        r0 = math.sqrt(rx**2 + ry**2 + x0**2)
        beta = 1.0 - (x0 / r0) ** 2
        ex = math.pi**2 * E / lx**2
        length = v["torsional_effective_length"]
        et = (G * v["torsion_constant"] + math.pi**2 * E * v["warping_constant"] / length**2) / (area * r0**2)
        elastic = 2.0 * ex * et / (ex + et + math.sqrt((ex + et) ** 2 - 4.0 * beta * ex * et))
        reduced = q * fy
        if elastic > 0.5 * reduced:
            coupled = 0.522 * reduced - reduced**2 / (7.67 * elastic)
        else:
            coupled = 0.522 * elastic
        allowed = min(flexural, coupled)
        out |= {
            "torsional_flexural_stress": coupled * KSC,
            "elastic_torsional_flexural_stress": elastic * KSC,
            "elastic_torsional_stress": et * KSC,
        }
    if v["member"] == "secondary" and slenderness > 120.0:
        allowed /= 1.3 - min(slenderness, 200.0) / 400.0
    out |= {"allowable_stress": allowed * KSC, "allowable_load": allowed * KSC * area / 1e3}
    if v["axial_force"] is not None:
        out["utilization"] = v["axial_force"] / out["allowable_load"]
        if out["utilization"] > 1.0:
            ctx.warn("load_exceeded", "The axial force is above the allowable load.")
    return out


def _mm(name, text, symbol, **extra):
    return Param(name, text, unit="mm", symbol=symbol, **{**POS, **extra})


register(
    Calculation(
        id=CALC_ID,
        name="Cold-formed column, allowable axial load (IS 801)",
        version="1.0.0",
        summary=(
            "Allowable axial compression of a cold-formed steel member with flexural and torsional-flexural buckling and "
            "the form factor Q for local buckling, by the Indian standard IS 801:1975, which follows the 1968 AISI "
            "specification."
        ),
        keywords=(
            "IS 801 compression member",
            "cold-formed steel column allowable load",
            "torsional-flexural buckling channel column",
            "light gauge steel stud axial load",
            "form factor Q column",
            "lipped channel strut",
            "冷弯型钢 轴压 弯扭屈曲",
            "IS 801 轴心受压",
        ),
        inputs=(
            Param(
                "shape",
                "no_torsion: doubly symmetric or closed section, or braced against twisting. singly_symmetric: open "
                "section with one axis of symmetry, such as a channel, hat or T.",
                kind="choice",
                choices=("no_torsion", "singly_symmetric"),
            ),
            Param("area", "Full cross-section area.", unit="mm^2", symbol="A", **POS),
            _mm("thickness", "Base steel thickness.", "t"),
            _mm("radius_x", "Radius of gyration about the axis of symmetry x.", "r_x"),
            _mm("radius_y", "Radius of gyration about the other axis y.", "r_y"),
            _mm("effective_length_x", "Effective length KL for buckling about x.", "KL_x"),
            _mm("effective_length_y", "Effective length KL for buckling about y.", "KL_y"),
            yield_param(),
            Param(
                "form_factor",
                "Factor Q: effective over full area for stiffened elements at the basic stress, times F_c/F of the "
                "weakest unstiffened element. 1 if no element is reduced. Widths and F_c come from mechanical/G-7101.",
                symbol="Q",
                hard_max=1.0,
                **POS,
            ),
            _mm("shear_centre_distance", "Distance from shear centre to centroid.", "x_0", required=False),
            Param("torsion_constant", "St. Venant torsion constant.", unit="mm^4", symbol="J", required=False, **POS),
            Param(
                "warping_constant",
                "Warping constant.",
                unit="mm^6",
                symbol="C_w",
                required=False,
                hard_min=0.0,
            ),
            _mm("torsional_effective_length", "Effective length KL for twisting.", "KL_t", required=False),
            Param(
                "member",
                "secondary raises the stress above L/r = 120 (6.6.2). Enter its unbraced lengths with K = 1.",
                kind="choice",
                choices=("main", "secondary"),
                default="main",
                default_reason="No increase.",
            ),
            Param("axial_force", "Axial compression.", unit="kN", symbol="P", required=False, **POS),
        ),
        outputs=(
            Output("allowable_load", "Allowable axial load.", "kN", "P_a"),
            Output("allowable_stress", "Allowable average compressive stress.", "MPa", "F_a"),
            Output("utilization", "Axial force over allowable load.", "1", "U"),
            Output("flexural_stress", "Allowable stress for flexural buckling.", "MPa", "F_a1"),
            Output("torsional_flexural_stress", "Allowable stress for torsional-flexural buckling.", "MPa", "F_a2"),
            Output("slenderness", "Larger slenderness ratio.", "1", "KL/r", intermediate=True),
            Output(
                "elastic_torsional_flexural_stress",
                "Elastic torsional-flexural buckling stress.",
                "MPa",
                "σ_TFO",
                intermediate=True,
            ),
            Output("elastic_torsional_stress", "Elastic torsional buckling stress.", "MPa", "σ_t", intermediate=True),
        ),
        formulas=(
            "F_a1 = (12/23)·Q·F_y − 3·(Q·F_y·KL/r)²/(23·π²·E)",
            "F_a1 = 12·π²·E/[23·(KL/r)²]",
            "C_c = √(2·π²·E/F_y)",
            "F_a2 = 0.522·Q·F_y − (Q·F_y)²/(7.67·σ_TFO)",
            "σ_TFO = [(σ_ex + σ_t) − √((σ_ex + σ_t)² − 4·β·σ_ex·σ_t)]/(2·β)",
            "σ_t = [G·J + π²·E·C_w/(KL_t)²]/(A·r_0²)",
            "P_a = A·min(F_a1, F_a2)",
        ),
        assumptions=(
            "The second formula for F_a1 applies from KL/r = C_c/√Q.",
            "With Q = 1, t of at least 2.29 mm and KL/r below C_c, the larger stress of 6.6.1.1(b) is used.",
            "F_a2 is 0.522 σ_TFO where σ_TFO is at most half of Q F_y.",
            "For Q below 1, Q F_y replaces F_y in torsional-flexural buckling (6.6.1.3).",
            NOTE_LOADS,
        ),
        limitations=(
            "Sections without any symmetry and point-symmetric sections that twist are not covered.",
            "The load is concentric. For bending as well see mechanical/G-7112.",
            "This is the allowable stress method of 1975, not the current AISI S100.",
        ),
        sources=(is_801("6.6"), SP_6_5),
        related=("mechanical/G-7101", "mechanical/G-7112", "mechanical/G-7010"),
        formula=_formula,
    )
)

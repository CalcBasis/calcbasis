"""mechanical/A-3205 — yielding, rupture and local buckling of beams (Aluminum Design Manual 2020)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._adm2020 import (
    ADM_NOTE,
    COMPRESSIVE_YIELD,
    METHOD,
    TENSILE_ULTIMATE,
    TENSILE_YIELD,
    TENSION_FACTOR,
    available,
    errata_january,
    example,
    lecture,
    optional_load,
)
from ._en1999 import EPS, bad, choice, passes, positive

CALC_ID = "mechanical/A-3205"
STATES = ("yield", "rupture", "local")


def _formula(v, ctx):
    if v["tensile_ultimate"] < v["tensile_yield"] * (1.0 - EPS):
        raise bad("The tensile strength is below the yield strength.", "Check the two strengths.")
    compressed, stretched = v["modulus_compression"], v["modulus_tension"]
    plastic = v["plastic_modulus"]
    if plastic < min(compressed, stretched) * (1.0 - EPS):
        raise bad("The plastic section modulus is below the elastic one.", "Check the section moduli.")
    first = (compressed * v["compressive_yield"], stretched * v["tensile_yield"])
    if v["product"] == "wrought":
        full = min(plastic * v["compressive_yield"], 1.5 * first[0], 1.5 * first[1])
    else:
        full = min(first)
    rupture = plastic * v["tensile_ultimate"] / v["tension_factor"]
    nominal = {"yield": full, "rupture": rupture}
    out = {"yield_moment": full / 1.0e6, "rupture_moment": rupture / 1.0e6, "shape_factor": plastic / compressed}
    if v["elements"]:
        local = sum(row["element_stress"] * row["element_inertia"] / row["element_distance"] for row in v["elements"])
        nominal["local"] = local
        out["local_moment"] = local / 1.0e6
    else:
        ctx.warn("local_buckling_open", "Local buckling is not checked: no plates were entered.")
    usable = {
        state: available(moment, "buckling" if state == "local" else state, v["method"])
        for state, moment in nominal.items()
    }
    governing = min(usable, key=usable.get)
    out["available_moment"] = usable[governing] / 1.0e6
    out["governing"] = 1 + STATES.index(governing)
    if v["moment"] is not None:
        out["utilization"] = v["moment"] / out["available_moment"]
        passes(ctx, out["utilization"], "The beam")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Aluminium beams: yielding, rupture and local buckling (US manual 2020)",
        version="1.0.0",
        summary=(
            "Moment that an aluminium section may carry without lateral buckling: yielding with the plastic modulus, rupture "
            "and the weighted average for local buckling, by the Aluminum Design Manual 2020."
        ),
        keywords=(
            "aluminum beam flexural strength ADM 2020 chapter F",
            "aluminum plastic modulus Z Fcy 1.5 S yield moment",
            "weighted average bending strength aluminum F.3.1",
            "铝合金 梁 美标 2020 抗弯承载力",
            "铝合金 塑性截面模量 屈服弯矩 断裂弯矩",
        ),
        inputs=(
            choice(
                "product",
                "Product: wrought (extrusions, sheet, plate) or cast.",
                "wrought",
                "cast",
                default="wrought",
                default_reason="Extruded profiles.",
            ),
            positive("plastic_modulus", "Plastic section modulus.", "mm**3", "Z"),
            positive("modulus_compression", "Elastic section modulus, compressed side.", "mm**3", "S_c"),
            positive("modulus_tension", "Elastic section modulus, tension side.", "mm**3", "S_t"),
            COMPRESSIVE_YIELD,
            TENSILE_YIELD,
            TENSILE_ULTIMATE,
            TENSION_FACTOR,
            Param(
                "elements",
                "Plates for the local buckling check, with the nominal strength from A-1609.",
                kind="table",
                symbol="i",
                required=False,
                min_rows=1,
                max_rows=30,
                fields=(
                    positive("element_stress", "Nominal strength of the plate.", "MPa", "F_i"),
                    positive(
                        "element_inertia",
                        "Second moment of area about the neutral axis of the section: both flanges together, or the web.",
                        "mm**4",
                        "I_i",
                    ),
                    positive(
                        "element_distance",
                        "Distance from the neutral axis: to the middle of the compressed flange, or to the compressed edge "
                        "of the web.",
                        "mm",
                        "c_i",
                    ),
                ),
            ),
            METHOD,
            optional_load("moment", "Bending moment.", "kN*m", "M_r"),
        ),
        outputs=(
            Output("available_moment", "Moment that the section may carry.", "kN*m", "M_a"),
            Output("yield_moment", "Nominal moment for yielding, also needed in A-3206.", "kN*m", "M_np"),
            Output("rupture_moment", "Nominal moment for rupture.", "kN*m", "M_nu"),
            Output("local_moment", "Nominal moment for local buckling.", "kN*m", "M_nLB"),
            Output("governing", "What governs: 1 yielding, 2 rupture, 3 local buckling.", "1", "n"),
            Output("utilization", "Moment over strength.", "1", "U"),
            Output("shape_factor", "Plastic over elastic section modulus.", "1", "s", intermediate=True),
        ),
        formulas=(
            "M_np = min(Z·F_cy, 1.5·S_t·F_ty, 1.5·S_c·F_cy) (wrought), min(S_t·F_ty, S_c·F_cy) (cast)",
            "M_nu = Z·F_tu/k_t",
            "M_nLB = Σ F_i·I_i/c_i",
            "M_a = min(M_np/1.65, M_nu/1.95, M_nLB/1.65) (asd)",
            "M_a = min(0.90·M_np, 0.75·M_nu, 0.90·M_nLB) (lrfd)",
            "U = M_r/M_a, s = Z/S_c",
        ),
        assumptions=(ADM_NOTE, "Bending about one principal axis, in metal without welds."),
        limitations=(
            "Lateral-torsional buckling is a separate check, in A-3206.",
            "Holes in the tension flange are not taken off. Use the section moduli of the net section for rupture if there are any.",
            "Single angles have their own rules, in A-3207.",
        ),
        sources=(
            lecture("Slides 57 to 74 and 93", "Yielding, rupture, weighted average and a worked beam."),
            errata_january("Commentary F.2, F.3", "Plastic modulus and the methods for local buckling."),
            example("F.2, F.3.1", "Worked example."),
        ),
        related=("mechanical/A-1609", "mechanical/A-3206", "mechanical/A-3405", "mechanical/A-4203"),
        formula=_formula,
    )
)

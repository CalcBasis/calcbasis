"""mechanical/G-8508 — lateral bracing of beams in special moment frames, AISC 341."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-8508"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
NIST_16 = Source(
    title="NIST GCR 16-917-41, Seismic Design of Steel Special Moment Frames: A Guide for Practicing Engineers, "
    "second edition (NEHRP Seismic Design Technical Brief No. 2)",
    publisher="National Institute of Standards and Technology",
    year=2016,
    url="https://nvlpubs.nist.gov/nistpubs/gcr/2016/NIST.GCR.16-917-41.pdf",
    license_status="method_cited",
    section="5.2.2",
    note="Read as extracted text on 2026-12-22. Gives the spacing and the brace strength of AISC 341-16. AISC 341 itself "
    "was not read, so R_y is an input. Method cited; text not reproduced.",
)
NIST_09 = Source(
    title="NIST GCR 9-917-3, Seismic Design of Steel Special Moment Frames (NEHRP Seismic Design Technical Brief No. 2)",
    publisher="National Institute of Standards and Technology",
    year=2009,
    url="https://nehrp.gov/pdf/nistgcr9-917-3.pdf",
    license_status="method_cited",
    section="5.2.2",
    note="Read as extracted text on 2026-12-22 for the spacing of AISC 341-05. Method cited; text not reproduced.",
)


def _formula(v, ctx):
    ry, fy, e = v["ry"], v["yield_strength"], v["elastic_modulus"]
    if v["edition"] == "AISC_341_16":
        limit = 0.095 * v["radius_of_gyration_y"] * e / (ry * fy)
    else:
        limit = 0.086 * v["radius_of_gyration_y"] * e / fy
    out = {"greatest_spacing": limit}
    if v["beam_length"] is not None:
        spaces = max(1, math.ceil(v["beam_length"] / limit - 1e-9))
        out |= {"spaces": float(spaces), "spacing": v["beam_length"] / spaces}
    if v["plastic_modulus"] is not None and v["flange_centre_distance"] is not None:
        flange = ry * fy * v["plastic_modulus"] / v["flange_centre_distance"] / 1e3
        out |= {"expected_flange_force": flange, "hinge_brace_force": 0.06 * flange}
    if v["unbraced_length"] is not None:
        out["utilization"] = v["unbraced_length"] / limit
        if out["utilization"] > 1.0:
            ctx.warn("spacing_exceeded", "The unbraced length is above the greatest spacing. Add braces.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Lateral bracing of special moment frame beams: spacing and brace force (AISC 341)",
        version="1.0.0",
        summary=(
            "Greatest distance between lateral braces of a beam in a special moment frame by AISC 341-16 or 341-05, the "
            "number of spaces in the beam, and the force of a brace next to a plastic hinge."
        ),
        keywords=(
            "special moment frame beam bracing",
            "maximum lateral brace spacing seismic",
            "0.095 ry E / Ry Fy",
            "0.086 ry E / Fy",
            "SMF highly ductile beam bracing",
            "AISC 341 stability bracing of beams",
            "美标 抗弯框架 梁 侧向支撑 间距",
            "AISC 341 高延性 梁 支撑",
        ),
        inputs=(
            Param(
                "edition",
                "Edition of AISC 341 that your building code names.",
                kind="choice",
                choices=("AISC_341_16", "AISC_341_05"),
            ),
            Param("radius_of_gyration_y", "Weak-axis radius of gyration of the beam.", unit="mm", symbol="r_y", **_POS),
            Param(
                "yield_strength",
                "Specified minimum yield stress of the beam.",
                unit="MPa",
                symbol="F_y",
                hard_min=150.0,
                hard_max=500.0,
            ),
            Param(
                "ry",
                "Expected over specified minimum yield stress, from the table of AISC 341 for the material.",
                symbol="R_y",
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                default=199947.96,
                default_reason="29,000 ksi, the value of AISC.",
                hard_min=150000.0,
                hard_max=250000.0,
            ),
            Param("beam_length", "Clear beam length to divide.", unit="mm", symbol="L", required=False, **_POS),
            Param("unbraced_length", "Unbraced length to check.", unit="mm", symbol="L_b", required=False, **_POS),
            Param(
                "plastic_modulus",
                "Plastic modulus, for the brace force. Enter it with flange_centre_distance.",
                unit="mm^3",
                symbol="Z_x",
                required=False,
                **_POS,
            ),
            Param(
                "flange_centre_distance",
                "Distance between the flange centroids.",
                unit="mm",
                symbol="h_o",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("greatest_spacing", "Greatest distance between braces.", "mm", "L_b,max"),
            Output("spaces", "Least number of equal spaces in the beam.", "1", "N"),
            Output("spacing", "Length of one of these spaces.", "mm", "s"),
            Output("hinge_brace_force", "Strength of a brace next to a plastic hinge.", "kN", "P_rb"),
            Output("utilization", "Unbraced length over the greatest spacing.", "1", "U"),
            Output("expected_flange_force", "Expected flange force at the hinge.", "kN", "P_f", intermediate=True),
        ),
        formulas=(
            "341-16: L_b,max = 0.095·r_y·E/(R_y·F_y)",
            "341-05: L_b,max = 0.086·r_y·E/F_y",
            "N = ⌈L/L_b,max⌉, s = L/N",
            "P_f = R_y·F_y·Z_x/h_o",
            "P_rb = 0.06·P_f",
        ),
        assumptions=(
            "The expected flange force is taken as the expected plastic moment over the flange distance. That is not "
            "less than the yield force of the flange alone.",
            "Braces hold both flanges, or a brace restrains twist.",
        ),
        limitations=(
            "Extra braces are needed at concentrated loads, changes of section and plastic hinges.",
            "Brace stiffness and the force of the other braces are in mechanical/G-4402 and G-4403.",
            "The limit for moderately ductile beams was not in the sources and is not given.",
        ),
        sources=(NIST_16, NIST_09),
        related=("mechanical/G-4402", "mechanical/G-4403", "mechanical/G-8503", "mechanical/G-3014"),
        formula=_formula,
    )
)

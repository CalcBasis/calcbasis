"""mechanical/R-7110 — Transfer length and anchorage length of pretensioned tendons (GB/T 50010)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._beam import CONCRETE_GRADE
from ._beam import cube as cube_of
from ._prestress import (
    CONCRETE,
    SCOPE,
    gb50010,
    gb50666,
    release_strength,
)

CALC_ID = "mechanical/R-7110"
# factor α of Table 8.3.1
SHAPE = {"plain_wire": 0.16, "ribbed_wire": 0.13, "three_wire_strand": 0.16, "seven_wire_strand": 0.17}


def _formula(v, ctx):
    factor, d = SHAPE[v["tendon"]], v["diameter"]
    tension = release_strength(v["release_cube_strength"], CALC_ID)[1]
    transfer = factor * v["effective_stress"] / tension * d
    sudden = v["release"] == "sudden"
    lost = transfer / 4.0 if sudden and v["tendon"] == "plain_wire" else 0.0
    if v["release_cube_strength"] < 30.0 * (1.0 - 1e-9):
        ctx.warn(
            "concrete_too_young",
            "Strands and stress-relieved wires need at least 30 MPa of cube strength at release (GB 50666, 6.4.3).",
        )
    design = CONCRETE[v["concrete"]][1] if cube_of(v["concrete"]) <= 60.0 else CONCRETE["C60"][1]
    basic = factor * v["design_strength"] / design * d
    length = max(v["anchorage_factor"] * basic, 0.6 * basic, 200.0)
    result = {
        "transfer_length": transfer,
        "transfer_end": lost + transfer,
        "release_tension": tension,
        "basic_length": basic,
        "anchorage_length": length,
        "anchorage_end": lost + length,
    }
    place = v["distance"]
    if place is not None:
        inside = max(place - lost, 0.0)
        result["stress_here"] = v["effective_stress"] * min(inside / transfer, 1.0)
        result["strength_here"] = v["design_strength"] * min(inside / length, 1.0)
        if place < lost + length * (1.0 - 1e-9):
            ctx.warn(
                "inside_the_anchorage",
                "The section lies within the anchorage length, so only strength_here counts there.",
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Transfer length and anchorage length of pretensioned tendons (GB/T 50010)",
        version="1.0.0",
        summary="Length over which a pretensioned wire or strand hands its force to the concrete, and the length it needs for its full strength, to GB/T 50010, 10.1.9, 10.1.10 and 8.3.1.",
        keywords=(
            "transfer length",
            "transmission length",
            "development length",
            "pretensioned strand",
            "anchorage length",
            "GB/T 50010",
            "预应力传递长度",
            "锚固长度",
            "先张法",
            "钢绞线",
        ),
        inputs=(
            Param(
                "tendon",
                "plain_wire: smooth wire. ribbed_wire: wire with spiral ribs. three_wire_strand, seven_wire_strand: strands.",
                kind="choice",
                choices=("plain_wire", "ribbed_wire", "three_wire_strand", "seven_wire_strand"),
            ),
            positive("diameter", "Nominal diameter of the wire or strand.", "mm", "d"),
            positive(
                "effective_stress", "Effective stress of the tendon at release (mechanical/R-7201).", "MPa", "σ_pe"
            ),
            positive(
                "release_cube_strength", "Cube strength of the concrete at release, 20 to 80 MPa.", "MPa", "f_cur"
            ),
            CONCRETE_GRADE,
            positive(
                "design_strength",
                "Design strength of the tendon. 1320 MPa for strands and wires of 1860 MPa (Table 4.2.3-2).",
                "MPa",
                "f_py",
            ),
            Param(
                "release",
                "slow: the force is let go bit by bit. sudden: the tendons are cut at once.",
                kind="choice",
                choices=("slow", "sudden"),
                default="slow",
                default_reason="the usual way with jacks",
            ),
            Param(
                "anchorage_factor",
                "Factor ζ_a of 8.3.2 for the anchorage length, for example for thick cover.",
                unit="1",
                symbol="ζ_a",
                default=1.0,
                default_reason="no correction",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            not_negative("distance", "Distance of a section from the end of the member.", "mm", "x", False),
        ),
        outputs=(
            Output("transfer_length", "Transfer length.", "mm", "l_tr"),
            Output("transfer_end", "Distance from the end to the point where the whole prestress is in.", "mm", "x_tr"),
            Output("anchorage_length", "Anchorage length.", "mm", "l_a"),
            Output(
                "anchorage_end",
                "Distance from the end to the point where the full design strength counts.",
                "mm",
                "x_a",
            ),
            Output("basic_length", "Basic anchorage length.", "mm", "l_ab"),
            Output("release_tension", "Tensile strength of the concrete at release.", "MPa", "f_tkr"),
            Output("stress_here", "Prestress at the section.", "MPa", "σ_px"),
            Output("strength_here", "Design strength that counts at the section.", "MPa", "f_px"),
        ),
        formulas=(
            "l_tr = α·σ_pe/f_tkr·d",
            "f_tkr belongs to f_cur, by straight lines between the grades of Table 4.1.3-2",
            "l_ab = α·f_py/f_t·d, f_t of at most C60",
            "l_a = max(ζ_a·l_ab, 0.6·l_ab, 200 mm)",
            "α = 0.16, 0.13, 0.16, 0.17 for plain wire, ribbed wire, three-wire and seven-wire strands",
            "Plain wire with sudden release: both lengths start at x_0 = l_tr/4, else x_0 = 0",
            "x_tr = x_0 + l_tr, x_a = x_0 + l_a",
            "σ_px = σ_pe·min((x − x_0)/l_tr, 1), f_px = f_py·min((x − x_0)/l_a, 1)",
        ),
        assumptions=("Prestress and strength grow in a straight line from the end.",),
        limitations=(
            SCOPE,
            "Smooth wires take the factor of smooth bars. The standard has no factor for indented wires, which were dropped in 2010.",
            "For shear and cracks near the end use the prestress at the section, not the full one (7.1.9).",
            "If release may be sudden, use the longer length for strength and the shorter one for stresses at the end.",
        ),
        sources=(
            gb50010("10.1.9", "Transfer length."),
            gb50010("10.1.10", "Strength within the anchorage length."),
            gb50010("8.3.1", "Anchorage length and factors of the shape."),
            gb50666("6.4.3", "Smallest cube strength at release."),
        ),
        related=(
            "mechanical/R-7201",
            "mechanical/R-7007",
            "mechanical/R-6403",
        ),
        formula=_formula,
    )
)

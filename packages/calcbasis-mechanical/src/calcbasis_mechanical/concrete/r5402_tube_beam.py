"""mechanical/R-5402 — Beams of tubes and their diagonal struts (JGJ 3)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    BARS,
    CONCRETE,
    CONCRETE_GRADE,
    STEEL,
    crushing,
    jgj3,
)
from ._wall import GAMMA, SCOPE_WALL, coupling_limit

CALC_ID = "mechanical/R-5402"


def _formula(v, ctx):
    b, h, h0 = v["width"], v["height"], v["effective_depth"]
    if h0 >= h:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_depth must be below height.",
            hint="Take off the cover, the stirrup and half a bar.",
        )
    slender = v["clear_span"] / h
    quake = v["earthquake"] == "yes"
    gamma = GAMMA if quake else 1.0
    share = coupling_limit(slender, quake)
    limit = share * crushing(v["concrete"]) * CONCRETE[v["concrete"]][0] * b * h0 / gamma
    shear = v["shear"] * 1000.0
    result = {
        "section_limit": limit / 1000.0,
        "utilization": 100.0 * shear / limit,
        "limit_factor": share,
        "span_ratio": slender,
        "stirrup_spacing": (200.0 if v["struts"] == "yes" else 100.0) if quake else 150.0,
        "stirrup_diameter": 10.0 if quake else 8.0,
    }
    if shear > limit * (1.0 + 1e-9):
        ctx.warn(
            "section_too_small", "The shear force is above the limit of the section. Struts do not lift this limit."
        )
    if slender <= 1.0 and v["struts"] == "no":
        ctx.warn(
            "struts_wanted", "Up to a span of once the height the beam should have crossed diagonal struts (9.3.8)."
        )
    elif slender <= 2.0 and v["struts"] == "no":
        ctx.warn("diagonals_wanted", "Up to a span of twice the height the beam should have diagonal bars too (9.3.8).")
    if v["struts"] == "yes":
        if v["angle"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: struts needs angle.",
                hint="Angle between a strut and the beam, about arctan of the height between the ends of the struts over the span.",
            )
        need = gamma * shear / (2.0 * STEEL[v["steel"]][1] * math.sin(math.radians(v["angle"])))
        least = 4.0 * math.pi * 14.0**2 / 4.0
        result.update({"strut_steel": max(need, least), "strength_steel": need})
        if v["bar_diameter"] is not None:
            result["bar_count"] = float(
                max(math.ceil(max(need, least) / (math.pi * v["bar_diameter"] ** 2 / 4.0) * (1.0 - 1e-9)), 4)
            )
            if v["bar_diameter"] < 14.0:
                ctx.warn("bars_too_thin", "The bars of a strut need a diameter of 14 mm or more.")
        if b < 400.0 * (1.0 - 1e-9):
            ctx.warn("too_narrow", "A beam with struts should be at least 400 mm wide.")
        if v["anchorage_length"] is not None:
            result["strut_anchorage"] = (1.15 if quake else 1.0) * v["anchorage_length"]
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Beams of tubes and their diagonal struts (JGJ 3)",
        version="1.0.0",
        summary="Section limit of the beams of framed tubes and cores, with or without an earthquake, and the bars of crossed diagonal struts, to JGJ 3, 9.3.6 to 9.3.8.",
        keywords=(
            "framed tube",
            "spandrel beam",
            "coupling beam",
            "diagonal struts",
            "tall building",
            "JGJ 3",
            "外框筒梁",
            "内筒连梁",
            "交叉暗撑",
            "剪压比",
            "筒体",
        ),
        inputs=(
            positive("shear", "Design shear force, for an earthquake with its seismic factor.", "kN", "V_b"),
            Param("earthquake", "yes: a load combination with an earthquake.", kind="choice", choices=("yes", "no")),
            positive("clear_span", "Clear span of the beam.", "mm", "l_n"),
            positive("width", "Width of the beam.", "mm", "b_b"),
            positive("height", "Height of the beam.", "mm", "h_b"),
            positive(
                "effective_depth", "Distance from the compressed edge to the centre of the tension bars.", "mm", "h_b0"
            ),
            CONCRETE_GRADE,
            Param(
                "struts",
                "Does the beam have crossed diagonal struts?",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="stirrups alone",
            ),
            Param(
                "angle",
                "Angle between a strut and the beam.",
                unit="deg",
                symbol="α",
                hard_min=10.0,
                hard_max=80.0,
                required=False,
            ),
            BARS,
            positive("bar_diameter", "Diameter of the bars of a strut.", "mm", "d", False),
            positive(
                "anchorage_length", "Anchorage length l_a of these bars without an earthquake.", "mm", "l_a", False
            ),
        ),
        outputs=(
            Output("section_limit", "Largest shear force of the section.", "kN", "V_max"),
            Output("utilization", "Shear force over this limit.", "percent", "η"),
            Output("limit_factor", "Factor of the limit.", "1", "k"),
            Output("strut_steel", "Bars of one strut.", "mm**2", "A_s"),
            Output("strength_steel", "Bars of one strut by strength alone.", "mm**2", "A_V"),
            Output("bar_count", "Number of bars in one strut.", "1", "n"),
            Output("strut_anchorage", "Length of the bars into the wall or column.", "mm", "l_a1"),
            Output("stirrup_spacing", "Largest spacing of the stirrups.", "mm", "s_max"),
            Output("stirrup_diameter", "Least diameter of the stirrups.", "mm", "d_min"),
            Output("span_ratio", "Clear span over the height.", "1", "r_l"),
        ),
        formulas=(
            "V_max = k·β_c·f_c·b_b·h_b0/γ_RE, r_l = l_n/h_b, η = V_b/V_max",
            "no earthquake: k = 0.25, γ_RE = 1",
            "earthquake: k = 0.20 for r_l > 2.5, else 0.15, γ_RE = 0.85",
            "A_V = γ_RE·V_b/(2·f_y·sin(α))",
            "A_s = max(A_V, 616 mm²), 616 mm² = 4 bars of 14 mm",
            "n = A_s/(π·d²/4), rounded up, at least 4",
            "l_a1 = 1.15·l_a with an earthquake, else l_a",
            "s_max = 100 mm with an earthquake, 200 mm with struts, 150 mm without an earthquake",
            "d_min = 10 mm with an earthquake, else 8 mm",
        ),
        assumptions=("The struts of both directions carry the whole shear force.",),
        limitations=(
            SCOPE_WALL,
            "The spacing and diameter of the stirrups are those of 9.3.7. Part of this clause moved to GB 55008.",
            "Diagonal bars without ties follow R-5205.",
        ),
        sources=(
            jgj3("9.3.6", "Section limit."),
            jgj3("9.3.7", "Stirrups."),
            jgj3("9.3.8", "Crossed diagonal struts."),
        ),
        related=(
            "mechanical/R-5202",
            "mechanical/R-5205",
            "mechanical/R-5401",
        ),
        formula=_formula,
    )
)

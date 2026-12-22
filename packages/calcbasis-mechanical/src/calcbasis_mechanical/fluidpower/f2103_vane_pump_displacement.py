"""mechanical/F-2103 — displacement of a vane pump from its ring and vanes."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._oil import positive

MUCCHI_VANE = Source(
    title="Preprint on the design of the cam ring of balanced vane pumps",
    publisher="E. Mucchi and co-authors, University of Ferrara",
    license_status="method_cited",
    section="Equation 34",
    url="https://iris.unife.it/retrieve/e309ade3-810e-3969-e053-3a05fe0a2c94/11392_2408484_PREPRINT_Mucchi.pdf",
    note="Read for the displacement of a balanced pump per unit of width without the vanes, 2·π·(R² - r²).",
)
VANE_CHAMBERS = Source(
    title="CalcBasis derivation: oil carried between two vanes on either side of the rotor",
    license_status="own_derivation",
    note="Each chamber takes its largest area to the outlet and its smallest one back. For the round ring both areas are "
    "integrated exactly; thin vanes are assumed.",
)

CALC_ID = "mechanical/F-2103"


def _formula(v, ctx):
    z, width, thickness = v["vanes"], v["width"], v["vane_thickness"]
    feeds = v["under_vane"] == "pumping"
    if v["design"] == "unbalanced":
        if v["ring_bore"] is None or v["eccentricity"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the unbalanced pump needs ring_bore and eccentricity.",
                hint="For example ring_bore 60 mm and eccentricity 3 mm.",
            )
        radius, e = v["ring_bore"] / 2.0, v["eccentricity"]
        if e >= radius:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the eccentricity must be smaller than the radius of the ring. No result is returned.",
                hint="The eccentricity of a vane pump is a few millimetres.",
            )
        half = e * math.sin(math.pi / z)
        chamber = 2.0 * (half * math.sqrt(radius**2 - half**2) + radius**2 * math.asin(half / radius))
        vane = 0.0 if feeds else 2.0 * thickness * e * math.cos(math.pi / z)
        area = z * (chamber - vane)
        simple = 2.0 * e * (2.0 * math.pi * radius - (0.0 if feeds else z * thickness))
        stroke = 2.0 * e
    else:
        if v["large_radius"] is None or v["small_radius"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the balanced pump needs large_radius and small_radius of its ring.",
                hint="For example large_radius 32 mm and small_radius 28 mm.",
            )
        stroke = v["large_radius"] - v["small_radius"]
        if stroke <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the large radius must exceed the small one. No result is returned.",
                hint="Check that the two radii were not swapped.",
            )
        area = 2.0 * math.pi * (v["large_radius"] ** 2 - v["small_radius"] ** 2)
        simple = area = area - (0.0 if feeds else 2.0 * z * thickness * stroke)
    if area <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the vanes fill the whole chamber. No result is returned.",
            hint="Check the thickness and the number of the vanes.",
        )
    volume = area * width / 1000.0
    out = {"displacement": volume, "simple_displacement": simple * width / 1000.0, "vane_stroke": stroke}
    if v["speed"] is not None:
        out["theoretical_flow"] = volume * v["speed"] / 1000.0
        out["flow"] = out["theoretical_flow"] * v["volumetric_efficiency"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Vane pump displacement, single and double acting",
        version="1.0.0",
        summary=(
            "Displacement per turn of a vane pump from the size of its ring: with a round ring set off centre "
            "(variable pumps) or with an oval ring that delivers twice per turn (balanced pumps), with the volume "
            "taken by the vanes, and the flow at a speed."
        ),
        keywords=(
            "vane pump displacement",
            "vane pump eccentricity displacement",
            "balanced vane pump cam ring displacement",
            "sliding vane pump flow",
            "vane motor displacement geometry",
            "叶片泵 排量",
            "双作用叶片泵 排量",
            "单作用叶片泵 偏心距",
            "变量叶片泵 流量",
            "定子 叶片 厚度",
        ),
        inputs=(
            Param(
                "design",
                "Round ring off centre (unbalanced) or oval ring with two strokes per turn (balanced).",
                kind="choice",
                choices=("unbalanced", "balanced"),
            ),
            Param(
                "vanes",
                "Number of vanes.",
                symbol="z",
                whole=True,
                hard_min=5,
                soft_max=20,
                range_reason="usual pumps have 9 to 13 vanes",
            ),
            positive("width", "Width of the rotor.", "mm", "b"),
            Param("vane_thickness", "Thickness of a vane.", unit="mm", symbol="s", hard_min=0.0),
            Param(
                "under_vane",
                "Whether the spaces under the vanes pump as well, being joined to the same ports, or are held "
                "at a constant pressure.",
                kind="choice",
                choices=("pumping", "constant"),
                required=False,
                default="constant",
                default_reason="the vanes take away part of the volume",
            ),
            positive("ring_bore", "Unbalanced: bore of the round ring.", "mm", "D", required=False),
            positive(
                "eccentricity", "Unbalanced: distance between the axes of ring and rotor.", "mm", "e", required=False
            ),
            positive("large_radius", "Balanced: large radius of the ring.", "mm", "R", required=False),
            positive("small_radius", "Balanced: small radius of the ring.", "mm", "r", required=False),
            positive("speed", "Speed.", "1/min", "n", required=False),
            Param(
                "volumetric_efficiency",
                "Volumetric efficiency.",
                symbol="η_v",
                required=False,
                default=1.0,
                default_reason="no leakage",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("displacement", "Displacement per turn.", "cm3/rev", "V_g"),
            Output("simple_displacement", "The same with the simple textbook formula.", "cm3/rev", "V_0"),
            Output("vane_stroke", "Stroke of the vanes in the rotor.", "mm", "h"),
            Output("theoretical_flow", "Flow without leakage.", "L/min", "Q_t"),
            Output("flow", "Flow with the volumetric efficiency.", "L/min", "Q"),
        ),
        formulas=(
            "unbalanced: V_g = z·b·{2·[u·√(D²/4 − u²) + (D²/4)·asin(2·u/D)] − 2·s·e·cos(π/z)}, u = e·sin(π/z)",
            "unbalanced, simple: V_0 = 2·b·e·(π·D − z·s)",
            "balanced: V_g = V_0 = 2·b·[π·(R² − r²) − z·s·(R − r)]",
            "h = 2·e or h = R − r",
            "Q_t = V_g·n, Q = η_v·Q_t",
        ),
        assumptions=(
            (
                "The vanes stand radially and touch the ring on their middle line. Between the ports the ring "
                "seals over one pitch of the vanes."
            ),
            (
                "With under_vane = pumping the terms with s fall away: the spaces under the vanes make up for the "
                "volume of the vanes."
            ),
        ),
        limitations=(
            (
                "The textbook formula for the round ring treats the chambers as endless in number: with 9 vanes "
                "it gives 2 % too much, with 5 vanes 7 %."
            ),
            ("Slanted or intra-vane designs move a little less or more; the displacement on the name plate counts."),
        ),
        sources=(
            VANE_CHAMBERS,
            MUCCHI_VANE,
        ),
        related=(
            "mechanical/F-2101",
            "mechanical/F-2104",
            "mechanical/F-2010",
            "mechanical/F-2001",
        ),
        formula=_formula,
    )
)

"""mechanical/M-1204 — stress concentration at a hole in a plate: ellipse in a wide plate, round hole in a strip."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import need, optional

CALC_ID = "mechanical/M-1204"
INGLIS = Source(
    title="Elliptical hole in a wide elastic plate (Inglis; theory of elasticity)",
    license_status="public_domain",
    note="With the axis 2a across the stress σ and 2b along it, the edge stress at the ends of 2a is σ·(1 + 2a/b) and at the ends "
    "of 2b −σ. A second stress along the plate is added in the same way.",
)
STRIP = Source(
    title="Round hole in the middle of a strip in tension",
    license_status="own_derivation",
    note="Plane elasticity solution with a series of stress functions that keep the hole free of load; the straight edges and "
    "the ends are met by least squares, with a remaining error below 0.6 % of the stress. A polynomial through 35 widths "
    "with 0.02 ≤ d/w ≤ 0.7 meets the solution within 0.06 %.",
)
SERIES = (3.0, -3.0008, 3.5974, -4.0878, 8.9564, -11.1325, 4.7364)


def net_factor(ratio: float) -> float:
    """Largest stress over the mean stress in the net section for a round hole with d/w = ratio."""
    return sum(c * ratio**k for k, c in enumerate(SERIES))


def _formula(v, ctx):
    across, cross = v["hole_across"], v["cross_stress"]
    along, tip = v["hole_along"], v["tip_radius"]
    if along is not None and tip is not None:
        raise CalcError(
            "conflicting_inputs",
            f"{CALC_ID}: both hole_along and tip_radius are given.",
            hint="Give the hole size along the stress, or the radius at the ends of a slot, not both.",
        )
    if tip is not None:
        along = 2.0 * math.sqrt(tip * across / 2.0)
    elif along is None:
        along = across
    slender = across / along
    width, thick = v["plate_width"], v["thickness"]
    if v["stress"] is not None and v["force"] is not None:
        raise CalcError(
            "conflicting_inputs",
            f"{CALC_ID}: both stress and force are given.",
            hint="Give the stress far from the hole, or the force with plate_width and thickness.",
        )
    if v["force"] is not None:
        need(CALC_ID, v, "the stress from the force", "plate_width", "thickness")
        stress = v["force"] * 1e3 / (width * thick)
    else:
        stress = v["stress"]
    out = {"end_radius": along**2 / (2.0 * across)}
    round_hole = abs(slender - 1.0) < 1e-9
    if width is not None:
        ratio = across / width
        if ratio >= 1.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the hole is as wide as the plate.",
                hint="plate_width is measured across the stress and has to be larger than hole_across.",
            )
    if width is not None and round_hole:
        if cross != 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: a stress across a strip with free edges is not possible.",
                hint="Leave out plate_width for a wide plate under stress in both directions.",
            )
        if ratio > 0.7:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the hole takes {ratio * 100:.3g} % of the width; the solution covers up to 70 %.",
                hint="Calculate the two narrow bars beside the hole as curved beams, or use a finite element model.",
            )
        net = net_factor(ratio)
        gross = net / (1.0 - ratio)
        out.update(net_factor=net, width_ratio=ratio)
    else:
        gross = 1.0 + 2.0 * slender - cross
        out["side_factor"] = cross * (1.0 + 2.0 / slender) - 1.0
        if width is not None:
            out["width_ratio"] = ratio
            if ratio > 0.1 + 1e-9:
                raise CalcError(
                    "out_of_scope",
                    f"{CALC_ID}: the elliptical hole takes {ratio * 100:.3g} % of the width.",
                    hint="The solution for an ellipse holds for a wide plate, up to about 10 %. Only round holes are covered in "
                    "narrow strips.",
                )
    out["gross_factor"] = gross
    if stress is not None:
        out.update(nominal_stress=stress, edge_stress=gross * stress)
        if "net_factor" in out:
            out["net_stress"] = stress / (1.0 - ratio)
        if "side_factor" in out:
            out["side_stress"] = out["side_factor"] * stress
        if v["yield_strength"] is not None:
            top = max(abs(out["edge_stress"]), abs(out.get("side_stress", 0.0)))
            out["yield_safety"] = v["yield_strength"] / top
            if out["yield_safety"] < 1.0:
                ctx.warn(
                    "yields_at_hole",
                    "The edge of the hole yields. A tough material evens this out under steady load; under changing load it "
                    "starts cracks.",
                )
    if along > 0 and slender > 10.0:
        ctx.warn("sharp_slot", "The hole is as sharp as a crack. Check it with fracture mechanics too.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Stress concentration at a hole in a plate",
        version="1.0.0",
        summary="Stress concentration factor and edge stress at a round hole in a strip of any width and at an elliptical hole or "
        "slot in a wide plate, under stress in one or two directions.",
        keywords=(
            "stress concentration factor hole",
            "Kt plate with hole",
            "circular hole in plate",
            "elliptical hole",
            "finite width plate hole",
            "Inglis",
            "孔边应力集中",
            "带孔平板",
            "应力集中系数",
            "椭圆孔",
            "圆孔平板 Kt",
        ),
        inputs=(
            positive("hole_across", "Size of the hole across the stress; the diameter of a round hole.", "mm", "d"),
            optional("hole_along", "Size of the hole along the stress. Leave out for a round hole.", "mm", "l"),
            optional("tip_radius", "Radius at the ends of a slot, instead of hole_along.", "mm", "r"),
            optional(
                "plate_width", "Width of the strip, with the hole in the middle. Leave out for a wide plate.", "mm", "w"
            ),
            Param(
                "cross_stress",
                "Second stress in the plate, at right angles to the first, over the first.",
                symbol="λ",
                default=0.0,
                default_reason="stress in one direction",
                hard_min=-1.0,
                hard_max=1.0,
                range_reason="the first stress is the larger one",
            ),
            Param("stress", "Stress in the plate far from the hole.", unit="MPa", symbol="σ", required=False),
            Param("force", "Pull on the strip, instead of the stress.", unit="kN", symbol="F", required=False),
            optional("thickness", "Thickness of the plate.", "mm", "t"),
            optional("yield_strength", "Yield strength.", "MPa", "R_e"),
        ),
        outputs=(
            Output("gross_factor", "Largest edge stress over the stress far from the hole.", "1", "K_tg"),
            Output("net_factor", "Largest edge stress over the mean stress beside the hole.", "1", "K_tn"),
            Output("side_factor", "Stress at the other two ends of the hole over the stress far away.", "1", "K_s"),
            Output("width_ratio", "Hole over width of the strip.", "1", "d/w"),
            Output("end_radius", "Radius of the ellipse at the end where the stress is highest.", "mm", "r_e"),
            Output("nominal_stress", "Stress far from the hole.", "MPa", "σ_g"),
            Output("net_stress", "Mean stress beside the hole.", "MPa", "σ_n"),
            Output("edge_stress", "Largest stress at the edge of the hole.", "MPa", "σ_max"),
            Output("side_stress", "Stress at the other two ends of the hole.", "MPa", "σ_s"),
            Output("yield_safety", "Yield strength over largest edge stress.", "1", "S_F"),
        ),
        formulas=(
            "wide plate: K_tg = 1 + 2·d/l − λ, K_s = λ·(1 + 2·l/d) − 1",
            "slot with end radius r: l = √(2·r·d), r_e = l²/(2·d)",
            "strip, x = d/w: K_tn = 3 − 3.0008·x + 3.5974·x² − 4.0878·x³ + K_4",
            "K_4 = 8.9564·x⁴ − 11.1325·x⁵ + 4.7364·x⁶",
            "K_tg = K_tn/(1 − x), σ_n = σ_g/(1 − x), σ_g = F/(w·t)",
            "σ_max = K_tg·σ_g, σ_s = K_s·σ_g, S_F = R_e/max(|σ_max|, |σ_s|)",
        ),
        assumptions=(
            "Elastic material, thin plate, hole far from other holes and from the ends.",
            "The hole sits in the middle of the strip and is not loaded by a pin.",
            "A slot with round ends is treated as the ellipse with the same length and end radius.",
        ),
        limitations=(
            "Strips are covered up to d/w = 0.7 for round holes; ellipses only in plates at least ten times wider.",
            "In thick plates the stress in the middle of the thickness is up to 7 % higher (NASA TP-3192: 3.22 instead of 3).",
            "Under changing load use the fatigue notch factor, mechanical/M-1208.",
        ),
        sources=(
            INGLIS,
            STRIP,
            Source(
                title="Shivakumar, K. N.; Newman, J. C.: Stress Concentrations for Straight-Shank and Countersunk Holes in Plates "
                "Subjected to Tension, Bending, and Pin Loading (NASA TP-3192)",
                publisher="NASA, 1992",
                license_status="public_domain",
                section="Straight-shank hole, tension",
                url="https://ntrs.nasa.gov/api/citations/19920016754/downloads/19920016754.pdf",
                note="Read for the change of the factor over the thickness: up to 3.22 in the middle of a plate whose thickness equals the hole diameter.",
            ),
        ),
        related=("mechanical/M-1208", "mechanical/M-1212", "mechanical/M-1213"),
        formula=_formula,
    )
)

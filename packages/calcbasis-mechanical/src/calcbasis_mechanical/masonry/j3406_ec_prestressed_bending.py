"""mechanical/J-3406 — prestressed masonry wall or beam in bending (EN 1996-1-1)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._common import EC_DESIGN_STRENGTH, EC_SCOPE, en1996, missing, scope_error

CALC_ID = "mechanical/J-3406"


def _tendon_stress(v, unit: float, force: float) -> float:
    """Stress of the tendons at failure in MPa; unit is the force of the masonry for 1 mm of depth, in N."""
    if v["bonded"] == "no":
        return v["prestress"]
    if v["tendon_modulus"] is None:
        raise missing(CALC_ID, "bonded tendons need their elastic modulus.", "Give tendon_modulus.")
    # unit * x = force + A * (prestress - gain) + A * gain * d / x
    gain = 1000.0 * v["tendon_modulus"] * (0.0035 if v["unit_group"] == "group_1" else 0.002)
    middle = force + v["tendon_area"] * (v["prestress"] - gain)
    last = v["tendon_area"] * gain * v["tendon_depth"]
    x = (middle + math.sqrt(middle**2 + 4.0 * unit * last)) / (2.0 * unit)
    return min(v["prestress"] + gain * (v["tendon_depth"] - x) / x, v["tendon_strength"])


def _formula(v, ctx):
    width, height, depth = v["width"], v["height"], v["tendon_depth"]
    if depth >= height:
        raise scope_error(CALC_ID, "the tendons lie outside the section.", "Check tendon_depth and height.")
    if v["prestress"] > v["tendon_strength"]:
        raise scope_error(CALC_ID, "the prestress is above the strength of the tendons.", "Use a lower prestress.")
    force, unit, off = 1000.0 * v["axial_force"], v["strength"] * width, depth - height / 2.0
    stress = _tendon_stress(v, unit, force)
    pull = v["tendon_area"] * stress
    x = (pull + force) / unit
    if x >= height:
        raise scope_error(
            CALC_ID,
            "the masonry crushes under the axial force and the prestress.",
            "Use less prestress or a larger section.",
        )
    resistance = (pull * off + unit * x * (height - x) / 2.0) / 1e6
    if resistance <= 0.0:
        raise scope_error(
            CALC_ID, "the tendons lie on the wrong side.", "Measure tendon_depth from the compressed face."
        )
    start = v["tendon_area"] * v["prestress"]
    mean, bend = (start + force) / (width * height), 6.0 * start * off / (width * height**2)
    if mean - abs(bend) < -1e-9:
        ctx.warn("tension", "Without the moment one face is in tension, which plain masonry must not carry.")
    if v["moment"] > resistance * (1.0 + 1e-9):
        ctx.warn("overloaded", "The moment is above what the section carries.")
    return {
        "utilization": v["moment"] / resistance,
        "moment_resistance": resistance,
        "decompression_moment": ((start + force) * height / 6.0 + start * off) / 1e6,
        "tendon_stress": stress,
        "compressed_depth": x,
        "prestress_force": start / 1000.0,
        "largest_prestress": mean + abs(bend),
        "smallest_prestress": mean - abs(bend),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Prestressed masonry wall or beam in bending (EN 1996-1-1)",
        version="1.0.0",
        summary="Moment that a masonry section with bonded or unbonded tendons carries, and the moment at which its tension face opens.",
        keywords=(
            "prestressed masonry",
            "post-tensioned wall",
            "tendon",
            "unbonded tendon",
            "decompression moment",
            "预应力砌体",
            "后张墙",
            "预应力筋",
            "无粘结",
            "消压弯矩",
            "Eurocode 6",
            "EN 1996",
            "欧标砌体",
            "masonry",
            "砌体结构",
        ),
        inputs=(
            Param("moment", "Design moment on the width of the section.", unit="kN*m", symbol="M_Ed", hard_min=0.0),
            Param("width", "Width of the section.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "height",
                "Full depth of the section in the direction of bending.",
                unit="mm",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tendon_depth",
                "Distance of the tendons from the compressed face.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tendon_area",
                "Area of the tendons on this width.",
                unit="mm**2",
                symbol="A_p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "prestress",
                "Stress in the tendons after all losses.",
                unit="MPa",
                symbol="σ_p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tendon_strength",
                "Design strength of the tendons.",
                unit="MPa",
                symbol="f_pd",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            EC_DESIGN_STRENGTH,
            Param(
                "unit_group",
                "group_1: units of Group 1, crushing strain 0.0035. other: Groups 2 to 4, 0.002.",
                kind="choice",
                choices=("group_1", "other"),
            ),
            Param(
                "bonded",
                "yes: the tendons are grouted and strain with the masonry. no: they slide in a duct.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="no gain of stress, on the safe side",
            ),
            Param(
                "tendon_modulus",
                "Elastic modulus of the tendons, for bonded ones.",
                unit="GPa",
                symbol="E_p",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "axial_force",
                "Design axial force on the same width at the centre, without the prestress.",
                unit="kN",
                symbol="N_Ed",
                required=False,
                default=0.0,
                default_reason="prestress alone",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "u"),
            Output("moment_resistance", "Moment that the section carries.", "kN*m", "M_Rd"),
            Output("decompression_moment", "Moment at which the tension face loses its pressure.", "kN*m", "M_0"),
            Output("tendon_stress", "Stress in the tendons at failure.", "MPa", "σ_u"),
            Output("compressed_depth", "Depth of the compression zone at failure.", "mm", "x"),
            Output("prestress_force", "Force of the tendons after losses.", "kN", "P"),
            Output("largest_prestress", "Largest compression without the moment.", "MPa", "f_max"),
            Output(
                "smallest_prestress",
                "Stress at the other face without the moment; negative is tension.",
                "MPa",
                "f_min",
            ),
        ),
        formulas=(
            "f_d·b·x = A_p·σ_u + N_Ed",
            "M_Rd = A_p·σ_u·(d − h/2) + f_d·b·x·(h − x)/2",
            "bonded: σ_u = σ_p + E_p·ε_mu·(d − x)/x ≤ f_pd",
            "unbonded: σ_u = σ_p",
            "M_0 = (P + N_Ed)·h/6 + P·(d − h/2)",
        ),
        assumptions=(
            "Plane sections. The compression zone has the even stress f_d over its full depth, as the code allows.",
            "Bonded tendons strain with the masonry from the moment of grouting; their first shortening with the masonry is left out.",
            "Unbonded tendons keep their stress after losses, on the safe side.",
        ),
        limitations=(
            EC_SCOPE,
            "Solid rectangular sections. Losses, anchorages and shear need their own checks.",
            "Slender walls also need the moment from their deflection: add it to the moment.",
            "The partial factor of the prestress comes from EN 1992-1-1: use the low value here and the high one for the compression.",
        ),
        sources=(
            en1996("6.8.1, 6.8.2", "Assumptions for prestressed members in bending."),
            Source(
                title="Structural mechanics, derived here",
                publisher="CalcBasis",
                license_status="own_derivation",
                section="Balance of forces and moments",
                note="Equations solved for the assumptions of 6.8.2, with the decompression moment.",
            ),
        ),
        related=(
            "mechanical/J-3401",
            "mechanical/J-2401",
            "mechanical/J-4406",
        ),
        formula=_formula,
    )
)

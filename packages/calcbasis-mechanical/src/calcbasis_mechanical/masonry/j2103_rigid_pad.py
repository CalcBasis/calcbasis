"""mechanical/J-2103 — rigid concrete pad below a beam on masonry (GB 50003)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import BEARING_MASONRY, SCOPE, STRENGTH, buckling, gb50003, missing, scope_error, spread_factor, wrong

CALC_ID = "mechanical/J-2103"


_LENGTH = (5.4, 5.7, 6.0, 6.9, 7.8)  # at 0, 0.2, 0.4, 0.6 and 0.8 of f, Table 5.2.5


def _formula(v, ctx):
    deep, wide, thick, strength = v["pad_depth"], v["pad_width"], v["pad_thickness"], v["strength"]
    if thick < 180.0:
        raise scope_error(CALC_ID, "a pad thinner than 180 mm does not count as rigid.", "Make it thicker.")
    if wide < v["beam_width"]:
        raise wrong(CALC_ID, "the pad is narrower than the beam.", "Check pad_width.")
    if (wide - v["beam_width"]) / 2.0 > thick * (1.0 + 1e-9):
        raise scope_error(
            CALC_ID, "the pad stands out from the beam by more than its thickness.", "Make it thicker or narrower."
        )
    if v["bearing_length"] > deep:
        raise wrong(CALC_ID, "the beam reaches beyond the pad.", "bearing_length is at most pad_depth.")
    if v["place"] == "wall":
        h = v["wall_thickness"]
        if h is None:
            raise missing(CALC_ID, "a pad in a wall needs the thickness of the wall.", "Give wall_thickness.")
        if deep > h:
            raise wrong(CALC_ID, "the pad is deeper than the wall.", "pad_depth is at most wall_thickness.")
        reach = wide + 2.0 * h
        if v["pier_width"] is not None:
            if v["pier_width"] < wide:
                raise wrong(CALC_ID, "the pier is narrower than the pad.", "Check pier_width.")
            reach = min(reach, v["pier_width"])
        around = reach * h
    else:
        if v["pilaster_width"] is None or v["pilaster_depth"] is None:
            raise missing(
                CALC_ID, "a pad on a pilaster needs both sides of it.", "Give pilaster_width and pilaster_depth."
            )
        if wide > v["pilaster_width"] or deep > v["pilaster_depth"]:
            raise wrong(CALC_ID, "the pad is larger than the pilaster.", "Check the sides of the pad.")
        around = v["pilaster_width"] * v["pilaster_depth"]
    level = v["stress_above"] / strength
    if level > 0.8:
        raise scope_error(CALC_ID, "the load from above takes more than 0.8 of the strength.", "Use stronger masonry.")
    step = min(int(level / 0.2), 3)
    slope = _LENGTH[step] + (level / 0.2 - step) * (_LENGTH[step + 1] - _LENGTH[step])
    length = min(slope * math.sqrt(v["beam_height"] / strength), v["bearing_length"])
    pad = deep * wide
    above = v["stress_above"] * pad / 1000.0
    demand = above + v["beam_reaction"]
    offset = v["beam_reaction"] * (deep / 2.0 - 0.4 * length) / demand
    factor, _ = buckling(0.0, offset / deep, 0.0)
    outside = max(0.8 * spread_factor(around / pad, 2.0, v["masonry"]), 1.0)
    capacity = factor * outside * strength * pad / 1000.0
    used = demand / capacity
    if used > 1.0:
        ctx.warn("overloaded", "The masonry below the pad is overloaded. Use a larger pad or stronger masonry.")
    return {
        "capacity": capacity,
        "demand": demand,
        "utilization": used,
        "factor": factor,
        "outside_factor": outside,
        "eccentricity": offset,
        "effective_length": length,
        "length_factor": slope,
        "load_above": above,
        "influence_area": around,
        "pad_area": pad,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Rigid concrete pad below a beam on masonry (GB 50003)",
        version="1.0.0",
        summary="Check of the masonry below a rigid concrete pad that carries the end of a beam, in a wall or on a pilaster: place of the reaction, eccentricity, help of the masonry around, and the size rules of the pad.",
        keywords=(
            "bearing pad",
            "concrete pad",
            "padstone",
            "beam bearing",
            "masonry",
            "rigid pad",
            "刚性垫块",
            "预制垫块",
            "垫块",
            "局部受压",
            "梁垫",
            "壁柱",
            "砌体结构",
            "GB 50003",
        ),
        inputs=(
            Param(
                "beam_reaction",
                "Design reaction of the beam.",
                unit="kN",
                symbol="N_l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("beam_width", "Width of the beam.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True),
            Param("beam_height", "Height of the beam.", unit="mm", symbol="h_c", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "bearing_length",
                "Real length by which the beam reaches onto the pad.",
                unit="mm",
                symbol="a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pad_depth",
                "Side of the pad across the wall.",
                unit="mm",
                symbol="a_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pad_width",
                "Side of the pad along the wall.",
                unit="mm",
                symbol="b_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pad_thickness", "Thickness of the pad.", unit="mm", symbol="t_b", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "place",
                "wall: pad in a plain wall. pilaster: pad on a pilaster.",
                kind="choice",
                choices=("wall", "pilaster"),
            ),
            Param(
                "wall_thickness",
                "Thickness of the wall, for a pad in a wall.",
                unit="mm",
                symbol="h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pier_width",
                "Width of the masonry between two openings. It limits the area that helps.",
                unit="mm",
                symbol="b_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pilaster_width",
                "Width of the pilaster.",
                unit="mm",
                symbol="b_p",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pilaster_depth",
                "Depth of the pilaster together with the wall.",
                unit="mm",
                symbol="h_p",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "stress_above",
                "Mean design stress in the masonry from the load above.",
                unit="MPa",
                symbol="σ_0",
                required=False,
                default=0.0,
                default_reason="no load above",
                hard_min=0.0,
            ),
            STRENGTH,
            BEARING_MASONRY,
        ),
        outputs=(
            Output("capacity", "Load that the masonry below the pad carries.", "kN", "N_u"),
            Output("demand", "Beam reaction and load from above on the pad.", "kN", "N_d"),
            Output("utilization", "Demand over capacity.", "1", "u"),
            Output("factor", "Factor for the eccentricity on the pad.", "1", "φ"),
            Output("outside_factor", "Help of the masonry around the pad.", "1", "γ_1"),
            Output("eccentricity", "Eccentricity of the total load on the pad.", "mm", "e"),
            Output("effective_length", "Effective bearing length of the beam on the pad.", "mm", "a_0"),
            Output("length_factor", "Factor for this length.", "1", "δ_1"),
            Output("load_above", "Load from above on the pad.", "kN", "N_0"),
            Output("influence_area", "Area of masonry that helps.", "mm**2", "A_0"),
            Output("pad_area", "Area of the pad.", "mm**2", "A_b"),
        ),
        formulas=(
            "N_0 + N_l ≤ φ·γ_1·f·A_b, N_0 = σ_0·A_b, A_b = a_b·b_b",
            "φ = 1/[1 + 12·(e/a_b)²]",
            "e = N_l·(a_b/2 − 0.4·a_0)/(N_0 + N_l)",
            "a_0 = δ_1·√(h_c/f) ≤ a",
            "δ_1 = 5.4, 5.7, 6.0, 6.9, 7.8 for σ_0/f = 0, 0.2, 0.4, 0.6, 0.8, with straight lines between",
            "γ_1 = 0.8·γ ≥ 1, γ = 1 + 0.35·√(A_0/A_b − 1) ≤ 2.0",
            "A_0 = (b_b + 2·h)·h in a wall, b_p·h_p on a pilaster",
        ),
        assumptions=(
            "The pad lies flush with the inner face, and the reaction acts at 0.4·a_0 from this face.",
            "The factor γ is limited to 2.0, as for a load at the face of a wall.",
            "On a pilaster the flange of the wall does not count.",
        ),
        limitations=(
            SCOPE,
            "On a pilaster the pad has to reach at least 120 mm into the wall behind it. This is not checked.",
            "The bending of the pad itself and its bars are not calculated.",
            "Pads cast together with the beam may be checked in the same way.",
        ),
        sources=(
            gb50003(
                "5.2.5, 5.2.2, D.0.1",
                "Eq. 5.2.5-1 to 5.2.5-4, Table 5.2.5, the size rules of the pad, and φ for a slenderness of up to 3.",
            ),
        ),
        related=(
            "mechanical/J-1304",
            "mechanical/J-2101",
            "mechanical/J-2102",
            "mechanical/J-2104",
        ),
        formula=_formula,
    )
)

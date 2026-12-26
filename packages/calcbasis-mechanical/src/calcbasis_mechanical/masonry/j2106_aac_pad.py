"""mechanical/J-2106 — beam on a pad on an aerated concrete block wall (JGJ/T 17)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import buckling, jgj17, overloaded, scope_error, wrong

CALC_ID = "mechanical/J-2106"


def _formula(v, ctx):
    deep = v["pad_depth"]
    if v["load_distance"] > deep:
        raise wrong(CALC_ID, "the reaction lies outside the pad.", "load_distance is at most pad_depth.")
    pad = deep * v["pad_width"]
    above = v["stress_above"] * pad / 1000.0
    force = above + v["beam_reaction"]
    offset = v["beam_reaction"] * abs(deep / 2.0 - v["load_distance"]) / force
    if offset > 0.25 * deep * (1.0 + 1e-9):
        raise scope_error(
            CALC_ID,
            f"the eccentricity of {offset:.4g} mm is above a quarter of the pad.",
            "Use a pad that is less deep, or move the reaction inward.",
        )
    factor = buckling(0.0, offset / deep, 0.0)[0]
    capacity = factor * v["strength"] * pad / 1000.0
    out = {
        "capacity": capacity,
        "force": force,
        "above": above,
        "eccentricity": offset,
        "factor": factor,
        "reduced_capacity": 0.75 * capacity,
    }
    out["utilization"] = overloaded({"force": force}, ctx, capacity)
    if 0.75 * capacity < force <= capacity:
        ctx.warn("thin_margin", "The load is above the value with the factor 0.75 that the code uses for whole walls.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Beam on a pad on an aerated concrete block wall (JGJ/T 17)",
        version="1.0.0",
        summary="Check of the masonry of aerated concrete blocks below a rigid concrete pad that carries the end of a beam and the wall above.",
        keywords=(
            "autoclaved aerated concrete",
            "AAC block wall",
            "bearing pad",
            "beam end",
            "local bearing",
            "加气混凝土砌块",
            "梁端垫块",
            "刚性垫块",
            "局部受压",
            "masonry",
            "砌体结构",
            "JGJ/T 17",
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
            Param(
                "stress_above",
                "Design stress from the wall above.",
                unit="MPa",
                symbol="σ_0",
                required=False,
                default=0.0,
                default_reason="no wall above",
                hard_min=0.0,
            ),
            Param(
                "pad_depth",
                "Length of the pad into the wall.",
                unit="mm",
                symbol="a_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pad_width",
                "Width of the pad along the wall.",
                unit="mm",
                symbol="b_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "load_distance",
                "Distance of the beam reaction from the inner face of the wall, for example 0.4 of the effective bearing length.",
                unit="mm",
                symbol="d_l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "strength",
                "Design compressive strength of the masonry, from mechanical/J-1009.",
                unit="MPa",
                symbol="f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "u"),
            Output("capacity", "Load that the masonry below the pad carries.", "kN", "N_u"),
            Output("force", "Reaction and load from above together.", "kN", "N"),
            Output("above", "Load from above on the pad.", "kN", "N_0"),
            Output("eccentricity", "Eccentricity of the two loads on the pad.", "mm", "e"),
            Output("factor", "Factor φ for the eccentricity.", "1", "φ"),
            Output(
                "reduced_capacity", "The same with the factor 0.75 that the code uses for whole walls.", "kN", "N_75"
            ),
        ),
        formulas=(
            "N_0 + N_l ≤ φ·f·A_l, A_l = a_b·b_b",
            "φ = 1/(1 + 12·(e/a_b)²), e = N_l·(a_b/2 - d_l)/(N_0 + N_l)",
        ),
        assumptions=(
            "Rigid pad: at least 180 mm thick, and standing out from the beam by no more than its thickness, as in GB 50003.",
            "The masonry around the pad gives no extra strength: the code has no factor for it.",
        ),
        limitations=(
            "Follows JGJ/T 17-2020. GB 55007-2021 goes first where the two differ.",
            "The code does not say where the reaction acts on the pad. Take 0.4 of the effective bearing length as GB 50003 does.",
            "Check the wall as a whole with mechanical/J-2007.",
        ),
        sources=(
            jgj17(
                "5.3.7 to 5.3.9", "Equation 5.3.9 for the pad, with the factor 0.75 of equation 5.3.7-1 for comparison."
            ),
        ),
        related=(
            "mechanical/J-2007",
            "mechanical/J-2103",
            "mechanical/J-1009",
        ),
        formula=_formula,
    )
)

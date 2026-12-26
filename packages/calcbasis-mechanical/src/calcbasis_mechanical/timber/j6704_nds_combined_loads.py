"""mechanical/J-6704 — wood member in bending and axial load (NDS)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import NDS_SCOPE, missing, nds2024, scope_error

CALC_ID = "mechanical/J-6704"


def _compression(v, axial: float, edge: float, flat: float) -> tuple[float, float, float, float]:
    """Both sums of 15.4.1, which are those of 3.9.2 for a central load, and the growth of both moments."""
    if v["modulus_min"] is None or v["length_strong"] is None:
        raise missing(CALC_ID, "compression needs modulus_min and length_strong.", "Give both.")
    deep, thin = v["depth"], v["width"]
    weak_modulus = v["modulus_min_weak"] or v["modulus_min"]
    euler_1 = 0.822 * v["modulus_min"] / (1000.0 * v["length_strong"] / deep) ** 2
    share_1 = axial / euler_1
    share_2 = tipping = 0.0
    if v["length_weak"] is not None:
        share_2 = axial * (1000.0 * v["length_weak"] / thin) ** 2 / (0.822 * weak_modulus)
    shift_1 = axial * 6.0 * v["eccentricity_edge"] / deep
    shift_2 = axial * 6.0 * v["eccentricity_flat"] / thin
    if v["beam_effective_length"] is not None:
        limit = 1.2 * weak_modulus * thin**2 / (1000.0 * v["beam_effective_length"] * deep)
        tipping = ((edge + shift_1) / limit) ** 2
    if share_1 >= 1.0 or share_2 + tipping >= 1.0:
        raise scope_error(CALC_ID, "the member buckles: a stress is above its critical value.", "Use a larger section.")
    grow_1, grow_2 = 1.0 / (1.0 - share_1), 1.0 / (1.0 - share_2 - tipping)
    total = (axial / v["axial_strength"]) ** 2
    total += (edge + shift_1 * (1.0 + 0.234 * share_1)) * grow_1 / v["bending_strength_edge"]
    side = flat + shift_2 * (1.0 + 0.234 * share_2 + 0.234 * tipping)
    if side > 0.0:
        if v["bending_strength_flat"] is None:
            raise missing(CALC_ID, "bending about the weak axis needs bending_strength_flat.", "Give F_b2'.")
        total += side * grow_2 / v["bending_strength_flat"]
    return total, share_2 + tipping, grow_1, grow_2


def _formula(v, ctx):
    deep, thin = v["depth"], v["width"]
    if thin > deep:
        raise scope_error(CALC_ID, "width is above depth.", "Give the wide face as depth.")
    axial = 1000.0 * v["force"] / (deep * thin)
    edge = 6e6 * v["moment_edge"] / (thin * deep**2)
    flat = 6e6 * v["moment_flat"] / (deep * thin**2)
    if axial + edge + flat == 0.0:
        raise missing(CALC_ID, "there is no load.", "Give a force or a moment.")
    if v["action"] == "compression":
        first, second, grow_1, grow_2 = _compression(v, axial, edge, flat)
    else:
        if flat > 0.0 or v["eccentricity_edge"] > 0.0 or v["eccentricity_flat"] > 0.0:
            raise scope_error(CALC_ID, "3.9.1 covers tension with bending about one axis.", "Use moment_edge alone.")
        if v["bending_strength_tension"] is None:
            raise missing(CALC_ID, "tension needs bending_strength_tension.", "Give F_b* without C_L.")
        first = axial / v["axial_strength"] + edge / v["bending_strength_tension"]
        second = max(edge - axial, 0.0) / v["bending_strength_edge"]
        grow_1 = grow_2 = 1.0
    use = max(first, second)
    if use > 1.0 + 1e-9:
        ctx.warn("overloaded", "The combined loads are too high.")
    return {
        "utilization": use,
        "interaction": first,
        "second_check": second,
        "axial_stress": axial,
        "bending_stress_edge": edge,
        "bending_stress_flat": flat,
        "amplification_edge": grow_1,
        "amplification_flat": grow_2,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Wood member in bending and axial load (NDS)",
        version="1.0.0",
        summary="Interaction check of a rectangular wood member under compression or tension with bending about one or both axes and load eccentricity.",
        keywords=(
            "beam-column",
            "combined bending and axial",
            "biaxial bending",
            "eccentric load",
            "interaction",
            "stud wall wind",
            "压弯",
            "拉弯",
            "双向受弯",
            "偏心受压",
            "NDS",
            "NDS 2024",
            "AWC",
            "ASD",
            "LRFD",
            "wood",
            "timber",
            "美国木结构",
        ),
        inputs=(
            Param("action", "compression or tension.", kind="choice", choices=("compression", "tension")),
            Param("depth", "Wide face d_1.", unit="mm", symbol="d_1", hard_min=0.0, hard_min_exclusive=True),
            Param("width", "Narrow face d_2.", unit="mm", symbol="d_2", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "force",
                "Axial load.",
                unit="kN",
                symbol="P",
                required=False,
                default=0.0,
                default_reason="bending alone",
                hard_min=0.0,
            ),
            Param(
                "moment_edge",
                "Moment from loads on the narrow face, about the strong axis.",
                unit="kN*m",
                symbol="M_1",
                required=False,
                default=0.0,
                default_reason="no moment",
                hard_min=0.0,
            ),
            Param(
                "moment_flat",
                "Moment from loads on the wide face, about the weak axis. Compression only.",
                unit="kN*m",
                symbol="M_2",
                required=False,
                default=0.0,
                default_reason="no moment",
                hard_min=0.0,
            ),
            Param(
                "eccentricity_edge",
                "Eccentricity of the load along d_1.",
                unit="mm",
                symbol="e_1",
                required=False,
                default=0.0,
                default_reason="central load",
                hard_min=0.0,
            ),
            Param(
                "eccentricity_flat",
                "Eccentricity of the load along d_2.",
                unit="mm",
                symbol="e_2",
                required=False,
                default=0.0,
                default_reason="central load",
                hard_min=0.0,
            ),
            Param(
                "axial_strength",
                "Compression: F_c' with C_P from J-6703. Tension: F_t'.",
                unit="MPa",
                symbol="F_a'",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bending_strength_edge",
                "F_b1' with its factors. In tension without C_V.",
                unit="MPa",
                symbol="F_b1'",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bending_strength_tension",
                "Tension: F_b* with all factors but C_L.",
                unit="MPa",
                symbol="F_b*",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bending_strength_flat",
                "F_b2' for bending on the wide face.",
                unit="MPa",
                symbol="F_b2'",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "modulus_min",
                "E_min' for buckling along d_1. Needed in compression.",
                unit="MPa",
                symbol="E_min1'",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "modulus_min_weak",
                "E_min' for buckling about the other axis, if it differs, as in glulam.",
                unit="MPa",
                symbol="E_min2'",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "length_strong",
                "Effective length for buckling along d_1. Needed in compression.",
                unit="m",
                symbol="l_e1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "length_weak",
                "Effective length for buckling along d_2. Without it that way is held.",
                unit="m",
                symbol="l_e2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "beam_effective_length",
                "Effective length l_e of the beam from J-6701. Without it the edge is held.",
                unit="m",
                symbol="l_e",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "U"),
            Output("interaction", "Sum of Eq. 15.4-1 or 3.9-1.", "1", "U_1"),
            Output("second_check", "Sum of Eq. 15.4-2 or 3.9-2.", "1", "U_2"),
            Output("axial_stress", "Axial stress.", "MPa", "f_c"),
            Output("bending_stress_edge", "Bending stress about the strong axis, without eccentricity.", "MPa", "f_b1"),
            Output("bending_stress_flat", "Bending stress about the weak axis, without eccentricity.", "MPa", "f_b2"),
            Output("amplification_edge", "Growth of the strong-axis bending by the axial load.", "1", "A_1"),
            Output("amplification_flat", "Growth of the weak-axis bending.", "1", "A_2"),
        ),
        formulas=(
            "compression: (f_c/F_c')² + f_b1/(F_b1'·(1 - f_c/F_cE1)) + f_b2/(F_b2'·(1 - f_c/F_cE2 - (f_b1/F_bE)²)) ≤ 1",
            "f_c/F_cE2 + (f_b1/F_bE)² < 1",
            "eccentric load: f_b1 + f_c·(6·e_1/d_1)·(1 + 0.234·f_c/F_cE1) in place of f_b1",
            "F_cE = 0.822·E_min'/(l_e/d)², F_bE = 1.20·E_min'·d_2²/(l_e·d_1)",
            "tension: f_t/F_t' + f_b/F_b* ≤ 1, (f_b - f_t)/F_b** ≤ 1",
        ),
        assumptions=(
            "The largest moments act at the same section.",
            "An eccentric load acts at the end of the member.",
        ),
        limitations=(
            NDS_SCOPE,
            "For tension the section is taken without holes: give a larger force in proportion if there are any.",
            "For uniaxial flatwise bending give the moment as moment_flat.",
        ),
        sources=(nds2024("3.9, 15.4.1", "Interaction of bending with tension and compression, and eccentric loads."),),
        related=(
            "mechanical/J-6701",
            "mechanical/J-6703",
            "mechanical/J-5203",
        ),
        formula=_formula,
    )
)

"""mechanical/A-4103 — flexural buckling of aluminium beam-columns (EN 1999-1-1)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._en1999 import (
    EN_NOTE,
    FORCES,
    LOCAL_FACTOR,
    RESISTANCES,
    SHAPES,
    choice,
    en1999,
    moment_ratios,
    open_exponents,
    positive,
)

CALC_ID = "mechanical/A-4103"


def _formula(v, ctx):
    local, kind = v["local_weld_factor"], v["section"]
    strong, weak = moment_ratios(v)
    along_y, along_z = v["reduction_y"], v["reduction_z"]
    axial = v["force"] / v["axial_resistance"]
    by_y, by_z = axial / (along_y * v["member_factor_y"]), axial / (along_z * v["member_factor_z"])
    out = {}
    if kind == "hollow":
        least = min(along_y, along_z)
        exponent = max(0.8, 1.3 * least) if v["exponents"] == "refined" else 0.8
        lowest = min(v["member_factor_y"], v["member_factor_z"])
        out["interaction_y"] = (axial / (least * lowest)) ** exponent + (strong**1.7 + weak**1.7) ** 0.6 / local
    else:
        if v["exponents"] == "safe":
            first = second = third = fourth = 0.8
        elif kind == "solid":
            first, second = max(0.8, 2.0 * along_y), max(0.8, 1.56 * along_y)
            third, fourth = max(0.8, 2.0 * along_z), max(0.8, 1.56 * along_z)
        else:
            eta, _, xi = open_exponents(v, cap=1.25)
            first, second = max(0.8, xi * along_y), 1.0
            third, fourth = max(0.8, eta * along_z), max(0.8, xi * along_z)
        if kind == "open":
            second = 1.0
        out["interaction_y"] = by_y**first + (strong / local) ** second
        out["interaction_z"] = by_z**third + (weak / local) ** fourth
        if strong > 0.0 and weak > 0.0:
            ctx.warn(
                "both_axes", "Each value holds for bending about one axis. Check both moments together with A-4104."
            )
    value = max(out.values())
    if value > 1.0 + 1.0e-9:
        ctx.warn("limit_exceeded", f"The member does not pass: interaction {value:.2f}.")
    return {
        "largest_interaction": value,
        **out,
        "axial_ratio_y": by_y,
        "axial_ratio_z": by_z,
        "moment_ratio_y": strong / local,
        "moment_ratio_z": weak / local,
    }


def _factor(name, axis, symbol):
    return positive(
        name,
        f"Factor for a weld or for the checked section, buckling about the {axis} axis (A-2205).",
        "1",
        symbol,
        default=1.0,
        default_reason="Equal end moments and no weld across the member.",
    )


register(
    Calculation(
        id=CALC_ID,
        name="Buckling of aluminium beam-columns (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Check of an aluminium member in compression and bending against flexural buckling by Eurocode 9, for "
            "open, solid and hollow sections."
        ),
        keywords=(
            "beam-column aluminium Eurocode 9 flexural buckling",
            "aluminum compression and bending interaction",
            "eta c xi c psi c exponents aluminium",
            "欧标铝合金 压弯 弯曲屈曲",
            "EN 1999 铝 偏心受压 稳定",
        ),
        inputs=(
            choice(
                "section",
                "Doubly symmetrical open section, solid bar, or hollow section and tube.",
                "open",
                "solid",
                "hollow",
            ),
            *FORCES,
            *RESISTANCES,
            positive(
                "reduction_y", "Reduction factor for buckling about the y axis (A-2202).", "1", "χ_y", hard_max=1.0
            ),
            positive(
                "reduction_z", "Reduction factor for buckling about the z axis (A-2202).", "1", "χ_z", hard_max=1.0
            ),
            choice(
                "exponents",
                "safe takes 0.8 throughout, refined takes the larger values that depend on the slenderness.",
                "safe",
                "refined",
                default="safe",
                default_reason="On the safe side.",
            ),
            *SHAPES,
            LOCAL_FACTOR,
            _factor("member_factor_y", "y", "ω_xy"),
            _factor("member_factor_z", "z", "ω_xz"),
        ),
        outputs=(
            Output("largest_interaction", "Largest interaction value; at most 1.", "1", "K"),
            Output("interaction_y", "Buckling with bending about y; for hollow sections both moments.", "1", "K_y"),
            Output("interaction_z", "Buckling with bending about z; not for hollow sections.", "1", "K_z"),
            Output("axial_ratio_y", "Axial force over buckling resistance, y axis.", "1", "n_y", intermediate=True),
            Output("axial_ratio_z", "Axial force over buckling resistance, z axis.", "1", "n_z", intermediate=True),
            Output("moment_ratio_y", "Moment over resistance, y axis.", "1", "m_y", intermediate=True),
            Output("moment_ratio_z", "Moment over resistance, z axis.", "1", "m_z", intermediate=True),
        ),
        formulas=(
            "n_y = N_Ed/(χ_y·ω_xy·N_Rd), n_z = N_Ed/(χ_z·ω_xz·N_Rd), m = M/(ω_0·M_Rd)",
            "open: K_y = n_y^ξ_yc + m_y, K_z = n_z^η_c + m_z^ξ_zc",
            "open, refined: ξ_yc = ξ_0·χ_y, η_c = η_0·χ_z, ξ_zc = ξ_0·χ_z, each ≥ 0.8",
            "solid: K = n^η_c + m^ξ_c for each axis; refined η_c = 2·χ, ξ_c = 1.56·χ, each ≥ 0.8",
            "hollow: K_y = max(n)^ψ_c + (m_y^1.7 + m_z^1.7)^0.6, refined ψ_c = 1.3·χ_min ≥ 0.8",
            "safe: all these exponents are 0.8; η_0, ξ_0 as in A-4101 with α ≤ 1.25",
        ),
        assumptions=(
            "Moments from first-order analysis with the real moment at the checked section.",
            "Hollow sections: the smaller χ and the smaller ω_x are taken together, on the safe side.",
        ),
        limitations=(
            EN_NOTE,
            "Open sections that can twist also need A-4104. Sections with one axis of symmetry are not covered.",
            "Shape factors above 1.25 do not count in the bending resistances here: limit them before you enter them.",
        ),
        sources=(en1999("6.3.3.1", "Interaction for flexural buckling with bending."),),
        related=("mechanical/A-4101", "mechanical/A-4104", "mechanical/A-2205"),
        formula=_formula,
    )
)

"""mechanical/A-4104 — aluminium beam-columns that buckle sideways and twist (EN 1999-1-1)."""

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

CALC_ID = "mechanical/A-4104"


def _formula(v, ctx):
    chi = v["reduction_z"]
    strong, weak = moment_ratios(v)
    axial = v["force"] / (chi * v["member_factor"] * v["axial_resistance"])
    strong /= v["reduction_lateral"] * v["lateral_factor"]
    weak /= v["local_weld_factor"]
    eta, gamma, xi = open_exponents(v, cap=1.25)
    if v["exponents"] == "refined":
        first, third = max(0.8, eta * chi), max(0.8, xi * chi)
    else:
        first, gamma, third = 0.8, 1.0, 0.8
    value = axial**first + strong**gamma + weak**third
    if value > 1.0 + 1.0e-9:
        ctx.warn("limit_exceeded", f"The member does not pass: interaction {value:.2f}.")
    return {
        "interaction": value,
        "axial_ratio": axial,
        "moment_ratio_y": strong,
        "moment_ratio_z": weak,
        "axial_exponent": first,
        "strong_exponent": gamma,
        "weak_exponent": third,
    }


def _factor(name, description, symbol):
    return positive(
        name,
        description,
        "1",
        symbol,
        default=1.0,
        default_reason="Equal end moments and no weld across the member.",
    )


register(
    Calculation(
        id=CALC_ID,
        name="Aluminium beam-columns that buckle sideways and twist (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Check of an open aluminium member in compression and bending about both axes against sideways buckling "
            "with twisting, by Eurocode 9."
        ),
        keywords=(
            "sideways buckling beam-column aluminium",
            "aluminum axial force biaxial bending chi LT",
            "EN 1999 6.3.3.2 interaction",
            "欧标铝合金 压弯 侧扭屈曲",
            "EN 1999 铝 双向压弯 整体稳定",
        ),
        inputs=(
            *FORCES,
            *RESISTANCES,
            positive(
                "reduction_z",
                "Reduction factor for buckling about the z axis (A-2202), or for twisting (A-2204) if smaller.",
                "1",
                "χ_z",
                hard_max=1.0,
            ),
            positive("reduction_lateral", "Reduction factor of the beam (A-3102).", "1", "χ_LT", hard_max=1.0),
            choice(
                "exponents",
                "safe takes the lowest values of the code, refined takes the larger values that depend on the shape "
                "factors and the slenderness.",
                "safe",
                "refined",
                default="safe",
                default_reason="On the safe side.",
            ),
            *SHAPES,
            LOCAL_FACTOR,
            _factor("member_factor", "Factor for the axial force at a weld or at the checked section (A-2205).", "ω_x"),
            _factor("lateral_factor", "The same factor for the moment about the y axis (A-2205).", "ω_xLT"),
        ),
        outputs=(
            Output("interaction", "Interaction value; at most 1.", "1", "K"),
            Output("axial_ratio", "Axial force over buckling resistance.", "1", "n_z"),
            Output("moment_ratio_y", "Moment over buckling resistance, y axis.", "1", "m_y"),
            Output("moment_ratio_z", "Moment over resistance, z axis.", "1", "m_z"),
            Output("axial_exponent", "Exponent on the axial force.", "1", "η_c", intermediate=True),
            Output("strong_exponent", "Exponent on the moment about y.", "1", "γ_c", intermediate=True),
            Output("weak_exponent", "Exponent on the moment about z.", "1", "ξ_zc", intermediate=True),
        ),
        formulas=(
            "n_z = N_Ed/(χ_z·ω_x·N_Rd), m_y = M_y/(χ_LT·ω_xLT·M_y,Rd), m_z = M_z/(ω_0·M_z,Rd)",
            "K = n_z^η_c + m_y^γ_c + m_z^ξ_zc ≤ 1",
            "safe: η_c = ξ_zc = 0.8, γ_c = 1",
            "refined: η_c = η_0·χ_z ≥ 0.8, γ_c = γ_0, ξ_zc = ξ_0·χ_z ≥ 0.8",
            "η_0, γ_0, ξ_0 as in A-4101 with α ≤ 1.25",
        ),
        assumptions=(
            "M_y is a first-order moment for members with pinned ends and in frames that cannot sway, and a "
            "second-order moment in frames that can sway. M_z is a first-order moment.",
        ),
        limitations=(
            EN_NOTE,
            "For open sections symmetrical about the strong axis or about a point. Also check A-4103.",
            "Shape factors above 1.25 do not count in the bending resistances here: limit them before you enter them.",
        ),
        sources=(en1999("6.3.3.2", "Interaction for lateral-torsional buckling with axial force."),),
        related=("mechanical/A-4103", "mechanical/A-3102", "mechanical/A-2205"),
        formula=_formula,
    )
)

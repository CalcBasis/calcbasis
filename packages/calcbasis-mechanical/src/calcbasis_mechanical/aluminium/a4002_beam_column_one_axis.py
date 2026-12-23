"""mechanical/A-4002 — aluminium member in compression and bending in one plane (GB 50429-2007)."""

from __future__ import annotations

from math import pi

from calcbasis import Calculation, Output, register

from ._gb50429 import (
    EPS,
    GB_NOTE,
    HARDENING,
    STRENGTH,
    YOUNG,
    bad,
    choice,
    gb50429,
    load,
    need,
    outside,
    passes,
    positive,
)

CALC_ID = "mechanical/A-4002"
NEAR, FAR = {"weak": 0.75, "strong": 0.90}, {"weak": 1.15, "strong": 1.25}  # η_1, η_2 of 8.2.1
ONE_AXIS = ("channel", "tee")


def _formula(v, ctx):
    section, hardening = v["section"], v["hardening"]
    area, force, moment = v["area"], v["axial_force"] * 1.0e3, v["moment"] * 1.0e6
    effective = v["effective_area"] or area
    if effective > area * (1.0 + EPS):
        raise bad("effective_area is above the gross area.", "Check the areas.")
    slenderness = v["effective_length"] * 1.0e3 / v["radius_of_gyration"]
    elastic = pi**2 * YOUNG * area / (1.2 * slenderness**2)
    strength, equal = v["design_strength"], v["equivalent_moment"]
    # Table 6.1.1: only the free tips of a channel or tee of weak hardening have 1.05.
    tips = 1.05 if section in ONE_AXIS and hardening == "weak" else 1.0
    flange_pressed = section not in ONE_AXIS or v["compressed_side"] == "flange"

    def bending(factor, shape, modulus):
        growth = 1.0 - factor * force / elastic
        if growth <= 0.0:
            raise outside(CALC_ID, "the force is too close to the Euler load.", "Use a stiffer section.")
        return equal * moment / (shape * modulus * growth)

    near = bending(NEAR[hardening], 1.0 if flange_pressed else tips, v["modulus_compressed"])
    direct = force / (v["total_factor_in_plane"] * area)
    out = {
        "in_plane_stress": direct + near,
        "slenderness": slenderness,
        "elastic_force": elastic / 1.0e3,
        "in_plane_utilization": (direct + near) / strength,
    }
    uses = [out["in_plane_utilization"]]
    if section in ONE_AXIS:
        ctx.warn(
            "no_out_of_plane_check",
            "The code has no check for buckling out of the plane of bending of this section: hold the member sideways.",
        )
        if flange_pressed:
            modulus = need(v, "modulus_other", "A channel or tee with its flange pressed")
            stress = abs(force / effective - bending(FAR[hardening], tips, modulus))
            out |= {"tip_stress": stress, "tip_utilization": stress / strength}
            uses.append(stress / strength)
    else:
        factor = need(v, "total_factor_out_of_plane", "This section", "Take φ_ty from A-2102.")
        beam, side = 1.0, 0.7
        if section == "i_section":
            beam, side = need(v, "beam_factor", "An I-section", "Take it from A-3002."), 1.0
        use = (force / (factor * area) + side * moment / (beam * v["modulus_compressed"])) / strength
        out["out_of_plane_utilization"] = use
        uses.append(use)
    passes(ctx, max(uses), "The member")
    return {"utilization": max(uses), **out}


register(
    Calculation(
        id=CALC_ID,
        name="Aluminium member in compression and bending in one plane (GB 50429)",
        version="1.0.0",
        summary=(
            "Stability of an aluminium channel, tee, I-section or closed section under axial compression and a moment "
            "in its plane of symmetry by GB 50429-2007, in the plane of bending and, where the code covers it, out of "
            "the plane."
        ),
        keywords=(
            "aluminium channel compression and bending",
            "aluminum tee beam-column",
            "eccentrically loaded aluminium strut",
            "铝合金 单向压弯 平面内稳定",
            "单轴对称截面 压弯 铝合金",
            "槽铝 偏心受压",
        ),
        inputs=(
            choice("section", "Kind of section; closed for boxes and tubes.", "channel", "tee", "i_section", "closed"),
            choice(
                "compressed_side",
                "Which side of a channel or tee the moment presses: the flange (web of a channel) or the free tips.",
                "flange",
                "tips",
                default="flange",
                default_reason="Both edges are then checked. It has no effect on I-sections and closed sections.",
            ),
            HARDENING,
            load("axial_force", "Design compression.", "kN", "N"),
            load("moment", "Largest design moment in the plane of symmetry.", "kN*m", "M_x"),
            positive("area", "Gross area.", "mm**2", "A"),
            positive("modulus_compressed", "Effective section modulus at the more compressed edge.", "mm**3", "W_1ex"),
            positive("modulus_other", "Effective section modulus at the other edge.", "mm**3", "W_2ex", required=False),
            positive("radius_of_gyration", "Radius of gyration in the plane of bending.", "mm", "i_x"),
            positive("effective_length", "Buckling length in the plane of bending.", "m", "l_0x"),
            positive(
                "total_factor_in_plane",
                "Column factor in the plane with all reductions (A-2102 or A-2103).",
                "1",
                "φ_tx",
                hard_max=1.0,
            ),
            positive(
                "total_factor_out_of_plane",
                "Column factor out of the plane with all reductions (A-2102).",
                "1",
                "φ_ty",
                hard_max=1.0,
                required=False,
            ),
            positive("beam_factor", "Beam factor of an I-section (A-3002).", "1", "φ_b", hard_max=1.0, required=False),
            positive(
                "equivalent_moment",
                "Equivalent moment factor (A-4004).",
                "1",
                "β_m",
                hard_max=1.0,
                default=1.0,
                default_reason="Largest value of the code, on the safe side.",
            ),
            positive(
                "effective_area",
                "Effective area with local buckling and soft zones; the gross area if left out.",
                "mm**2",
                "A_e",
                required=False,
            ),
            STRENGTH,
        ),
        outputs=(
            Output("utilization", "Largest utilization.", "1", "U"),
            Output("in_plane_utilization", "Buckling in the plane of bending.", "1", "U_x"),
            Output("tip_utilization", "Tension at the free tips.", "1", "U_t"),
            Output("out_of_plane_utilization", "Buckling out of the plane of bending.", "1", "U_y"),
            Output("in_plane_stress", "Stress for buckling in the plane.", "MPa", "σ_x"),
            Output("tip_stress", "Stress at the free tips, absolute value.", "MPa", "σ_t"),
            Output("slenderness", "Slenderness in the plane.", "1", "λ_x", intermediate=True),
            Output("elastic_force", "Euler load over 1.2.", "kN", "N_E", intermediate=True),
        ),
        formulas=(
            "λ_x = l_0x/i_x, N_E = π²·E·A/(1.2·λ_x²)",
            "σ_x = N/(φ_tx·A) + β_m·M_x/(γ_1·W_1ex·(1 − η_1·N/N_E)), U_x = σ_x/f",
            "channel, tee, flange pressed: σ_t = |N/A_e − β_m·M_x/(γ_2·W_2ex·(1 − η_2·N/N_E))|",
            "U_t = σ_t/f; η_1 = 0.75, η_2 = 1.15 (weak); η_1 = 0.9, η_2 = 1.25 (strong)",
            "I and closed: U_y = (N/(φ_ty·A) + η·M_x/(φ_b·W_1ex))/f, η = 1 (I), 0.7 (closed)",
        ),
        assumptions=(
            "E = 70000 MPa.",
            "γ = 1.05 at the free tips of a channel or tee of weak hardening, otherwise 1.0 (table 6.1.1). "
            "φ_b = 1 for closed sections.",
        ),
        limitations=(
            GB_NOTE,
            "The strength of the net section (8.1.1) is a separate check.",
            "For moments about both axes use G-7407.",
        ),
        sources=(
            gb50429(
                "8.2.1, expressions (8.2.1-1) to (8.2.1-3), and table 6.1.1", "Stability with a moment in one plane."
            ),
        ),
        related=("mechanical/A-2103", "mechanical/A-4004", "mechanical/G-7407"),
        formula=_formula,
    )
)

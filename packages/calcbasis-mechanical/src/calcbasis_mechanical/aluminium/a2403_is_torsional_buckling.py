"""mechanical/A-2403 — torsional buckling of struts (IS 8147:1976)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, register

from ._en1999 import EPS, bad, choice, load, need, outside, positive
from ._is8147 import IS_NOTE, PROOF_C, STRESS, ULT, buckling, compare, is8147

CALC_ID = "mechanical/A-2403"
RATIOS = {
    "equal_angle": (1.0, 1.0),
    "unequal_angle": (1.0, 2.0),
    "double_angle": (0.5, 2.0),
    "tee": (0.5, 1.0),
    "channel": (1.0, 3.0),
}


def _formula(v, ctx):
    shape = v["shape"]
    out = {}
    if shape in ("two_axes", "one_axis"):
        polar = need(v, "polar_inertia", "This section")
        length = need(v, "effective_length", "This section")
        inner = 0.038 * need(v, "torsion_constant", "This section") + (v["warping_constant"] or 0.0) / length**2
        slenderness = pure = sqrt(polar / inner)
        if shape == "one_axis":
            share = need(v, "plane_inertia", "A section with one axis of symmetry") / polar
            if share >= 1.0:
                raise bad(
                    "The two second moments of area add up to more than the polar one.",
                    "Enter it about the shear centre.",
                )
            side = length / need(v, "radius_of_gyration", "A section with one axis of symmetry")
            low, high = sorted((pure, side))
            r2 = (low / high) ** 2
            root = 2.0 / (1.0 + r2 + sqrt((1.0 + r2) ** 2 - 4.0 * share * r2))
            out["interaction"] = 1.0 / sqrt(root)
            out["column_slenderness"] = side
            slenderness = high / sqrt(root)
        out["pure_slenderness"] = pure
    else:
        a, t = need(v, "leg", "This section"), need(v, "thickness", "This section")
        b = a if shape == "equal_angle" else need(v, "width", "This section")
        fillet, bulb = v["fillet_radius"] / t, (v["bulb_diameter"] or t) / t
        ratio = a / b
        low, high = RATIOS[shape]
        if not low * (1.0 - EPS) <= ratio <= high * (1.0 + EPS):
            raise outside(
                CALC_ID, f"a/b must lie between {low} and {high} for this section.", "Use the choice one_axis."
            )
        if bulb > 1.0 and shape in ("tee", "channel"):
            raise bad("Bulbs are covered for angles only.", "Leave out bulb_diameter.")
        if fillet > (2.0 if shape in ("tee", "channel") else 3.0) * (1.0 + EPS) or not 1.0 - EPS <= bulb <= 2.5 * (
            1.0 + EPS
        ):
            raise outside(
                CALC_ID, "the fillet or bulb is outside the range of table 8.", "Use the choice two_axes or one_axis."
            )
        extra = -2.0 * (bulb - 1.0) ** 3 + 1.5 * (bulb - 1.0) * fillet
        if shape == "equal_angle":
            slenderness = 5.2 * a / t - 1.3 * fillet**2 + extra
        else:
            side = need(v, "effective_length", "This section") / need(v, "radius_of_gyration", "This section")
            out["column_slenderness"] = side
            if shape == "channel":
                slenderness = 0.5 * (need(v, "channel_factor", "A channel") * b / t + side)
            else:
                if shape == "unequal_angle":
                    first, weight = 2.6 * (a + b) / t - 1.3 * fillet**2 + extra, sqrt(ratio - 1.0)
                elif shape == "double_angle":
                    first, weight = 1.9 * (a + 2.0 * b) / t - 1.3 * fillet**2 + extra, 0.5 * ratio
                else:
                    first, weight = (3.2 * a + b) / t - 2.0 * fillet**2, 0.8 * ratio
                out["pure_slenderness"] = first
                slenderness = sqrt(first**2 + side**2 * weight)
    stress, limit = buckling(slenderness, v["proof_compression"], v["ultimate_strength"])
    out |= {"slenderness": slenderness, "allowable_stress": stress, "buckling_limit": limit}
    compare(ctx, out, v["stress"], stress)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Torsional buckling of aluminium struts (IS 8147)",
        version="1.0.0",
        summary=(
            "Equivalent slenderness and permissible stress of thin open aluminium struts that twist: "
            "angles, pairs of angles, tees, channels and general sections, by IS 8147."
        ),
        keywords=(
            "IS 8147 torsional buckling strut table 8",
            "aluminium angle tee torsional buckling slenderness",
            "aluminium flexural torsional interaction coefficient k",
            "铝合金 印标 扭转屈曲 角铝",
            "铝合金 IS 8147 弯扭屈曲 开口截面",
        ),
        inputs=(
            choice(
                "shape",
                (
                    "Section: equal_angle, unequal_angle, double_angle (two angles back to back), tee, channel, "
                    "two_axes (two axes or a point of symmetry), one_axis (one axis of symmetry)."
                ),
                "equal_angle",
                "unequal_angle",
                "double_angle",
                "tee",
                "channel",
                "two_axes",
                "one_axis",
            ),
            PROOF_C,
            ULT,
            positive(
                "leg",
                (
                    "Longer leg of an angle, stem of a tee (outer depth), depth of a channel; the leg beside the "
                    "gusset for a pair of angles. Measured as in table 8."
                ),
                "mm",
                "a",
                required=False,
            ),
            positive("width", "Other leg, flange width of a tee, or flange of a channel.", "mm", "b", required=False),
            positive("thickness", "Thickness; for a channel that of the flange.", "mm", "t", required=False),
            load(
                "fillet_radius",
                "Radius of the inner fillet.",
                "mm",
                "R",
                default=0.0,
                default_reason="No fillet gives a slightly larger slenderness.",
            ),
            positive(
                "bulb_diameter", "Diameter of equal round bulbs at the toes of angles.", "mm", "d", required=False
            ),
            positive(
                "effective_length",
                ("Effective length; for twisting it lies between 0.5·L (no warping at the ends) and L (free warping)."),
                "mm",
                "l",
                required=False,
            ),
            positive(
                "radius_of_gyration",
                (
                    "Radius of gyration: least one of an unequal angle; about the axis of symmetry y of a pair, tee "
                    "or channel in table 8; for one_axis about the axis that buckles together with twisting."
                ),
                "mm",
                "r",
                required=False,
            ),
            positive(
                "channel_factor",
                "Factor from figure 3 (plain) or 4 (lipped) of the code.",
                "1",
                "k_t",
                hard_max=20.0,
                required=False,
            ),
            positive(
                "polar_inertia", "Polar second moment of area about the shear centre.", "mm**4", "I_p", required=False
            ),
            positive("torsion_constant", "Torsion factor.", "mm**4", "J", required=False),
            load("warping_constant", "Warping factor.", "mm**6", "H", required=False),
            positive(
                "plane_inertia",
                "Sum of the two second moments of area about the centroid axes, for one_axis.",
                "mm**4",
                "I_u + I_v",
                required=False,
            ),
            STRESS,
        ),
        outputs=(
            Output("allowable_stress", "Permissible stress.", "MPa", "p"),
            Output("slenderness", "Equivalent slenderness.", "1", "λ_t"),
            Output("utilization", "Stress over permissible stress; at most 1.", "1", "U"),
            Output("pure_slenderness", "Slenderness for twisting alone.", "1", "λ_o"),
            Output("column_slenderness", "Column slenderness l/r that interacts.", "1", "λ_y"),
            Output("interaction", "Factor on the larger slenderness.", "1", "k"),
            Output("buckling_limit", "Slenderness where the hyperbola starts.", "1", "λ_s"),
        ),
        formulas=(
            "equal angle: λ_t = 5.2·a/t − 1.3·(R/t)²",
            "unequal angle: λ_t² = λ_o² + λ_y²·√(a/b − 1), λ_o = 2.6·(a + b)/t − 1.3·(R/t)²",
            "pair: λ_t² = λ_o² + λ_y²·a/(2·b), λ_o = 1.9·(a + 2·b)/t − 1.3·(R/t)²",
            "tee: λ_t² = λ_o² + λ_y²·0.8·a/b, λ_o = (3.2·a + b)/t − 2·(R/t)²",
            "bulbs on angles add −2·(d/t − 1)³ + 1.5·(d/t − 1)·R/t",
            "channel: λ_t = 0.5·(k_t·b/t + λ_y)",
            "two axes: λ_t = λ_o = √(I_p/(0.038·J + H/l²))",
            "one axis: λ_t = k·max(λ_o, λ_y), ρ = min/max of the two, c = (I_u + I_v)/I_p",
            "1/k² = 2/(1 + ρ² + √((1 + ρ²)² − 4·c·ρ²))",
            "p from λ_t by the curve of A-2401, U = f/p",
        ),
        assumptions=("Stresses are elastic and come from working loads without load factors.",),
        limitations=(
            IS_NOTE,
            (
                "The code gives k only as curves (figure 30). They match the exact interaction formula used "
                "here within reading accuracy."
            ),
            "Sections without any symmetry need exact theory or tests.",
            "Column buckling must be checked too (A-2401).",
            "I-sections and hollow sections need no check for twisting.",
            ("The strengths are guaranteed or minimum values of the alloy and temper; enter them yourself."),
        ),
        sources=(is8147("8.2.5, table 8 and appendix J", "Torsional buckling."),),
        related=(
            "mechanical/A-2401",
            "mechanical/A-2404",
            "mechanical/A-2207",
            "mechanical/A-2205",
        ),
        formula=_formula,
    )
)

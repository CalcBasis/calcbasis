"""mechanical/G-7147 — C-section web member of a cold-formed truss in compression, AISI S240-20 E4.4.4."""

from __future__ import annotations

from math import pi

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aisi_s100 import E_STEEL, basis_param, s240

CALC_ID = "mechanical/G-7147"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    slenderness = v["length"] / v["radius_of_gyration"]
    force = v["axial_force"]
    r = max(-((slenderness / 173.0) ** 2) + slenderness / 88.0 - 0.22, 0.6)
    euler = pi**2 * E_STEEL * v["area"] / slenderness**2 / 1e3
    alpha = 1.0 - (1.8 if v["design_basis"] == "ASD" else 1.0) * force / euler
    if alpha <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the axial force is above the elastic buckling load of the member. No result is returned.",
            hint="Use a larger section or brace the member.",
        )
    moment = r * force * v["eccentricity"] / 1e3
    axial = r * force / v["axial_strength"]
    bending = v["moment_coefficient"] * moment / (v["bending_strength"] * alpha)
    alone = force / v["axial_strength"]
    out = {
        "utilisation": max(axial + bending, alone),
        "interaction": axial + bending,
        "axial_alone": alone,
        "axial_part": axial,
        "bending_part": bending,
        "reduction": r,
        "slenderness": slenderness,
        "euler_load": euler,
        "amplification": alpha,
        "moment": moment,
    }
    if out["utilisation"] > 1.0:
        ctx.warn("overstressed", "The member does not pass the interaction or the check for axial force alone.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Compression web member of a cold-formed steel truss, C-section back-to-back with the chord (AISI S240)",
        version="1.0.0",
        summary=(
            "Interaction of compression and out-of-plane bending in a C-shaped truss web member that is screwed through its web "
            "to the web of the chord, with the reduction for slenderness, and the check for the axial force alone."
        ),
        keywords=(
            "cold-formed truss web member eccentric compression",
            "C-section web back-to-back chord truss",
            "AISI S240 E4.4.4 interaction",
            "light gauge steel truss diagonal eccentricity",
            "冷弯薄壁型钢 桁架 腹杆 偏心受压",
            "轻钢屋架 C形 腹杆 背靠背 连接",
            "AISI S240 桁架 受压腹杆",
        ),
        inputs=(
            basis_param(),
            Param("axial_force", "Compression in the member.", unit="kN", symbol="P", **_POS),
            Param("length", "Length between the centres of the end connections.", unit="mm", symbol="L", **_POS),
            Param(
                "radius_of_gyration",
                "Radius of gyration about the minor axis, full section.",
                unit="mm",
                symbol="r_y",
                **_POS,
            ),
            Param("area", "Area of the full section.", unit="mm^2", symbol="A", **_POS),
            Param(
                "eccentricity",
                "Distance from the face of the web to the centroid.",
                unit="mm",
                symbol="e",
                hard_min=0.0,
            ),
            Param(
                "axial_strength",
                "Available axial strength with flexural and local buckling, on the same design basis.",
                unit="kN",
                symbol="P_a",
                **_POS,
            ),
            Param(
                "bending_strength",
                "Available bending strength about the minor axis with global and local buckling.",
                unit="kN*m",
                symbol="M_ay",
                **_POS,
            ),
            Param(
                "moment_coefficient",
                "End moment coefficient.",
                unit="1",
                symbol="C_my",
                default=1.0,
                default_reason="Equal end moments that bend the member to one side.",
                hard_max=1.0,
                **_POS,
            ),
        ),
        outputs=(
            Output("utilisation", "Greater of interaction and axial force alone.", "1", "η"),
            Output("interaction", "Compression with bending.", "1", "η_1"),
            Output("axial_alone", "Compression without bending, full force.", "1", "P/P_a"),
            Output("axial_part", "Axial part of the interaction.", "1", "η_P", intermediate=True),
            Output("bending_part", "Bending part of the interaction.", "1", "η_M", intermediate=True),
            Output("reduction", "Reduction for slenderness.", "1", "R", intermediate=True),
            Output("slenderness", "Slenderness.", "1", "L/r_y", intermediate=True),
            Output("euler_load", "Elastic buckling load.", "kN", "P_Ey", intermediate=True),
            Output("amplification", "Amplification term.", "1", "α_y", intermediate=True),
            Output("moment", "Moment from the eccentricity.", "kN*m", "R·P·e", intermediate=True),
        ),
        formulas=(
            "η_1 = R·P/P_a + C_my·R·P·e/(M_ay·α_y) ≤ 1",
            "R = −((L/r_y)/173)² + (L/r_y)/88 − 0.22 ≥ 0.6",
            "α_y = 1 − c·P/P_Ey, c = 1.80 (ASD), 1.0 (LRFD, LSD)",
            "P_Ey = π²·E·A/(L/r_y)², E = 203000 MPa",
            "η = max(η_1, P/P_a)",
        ),
        assumptions=(
            "The member carries no load between its ends and is joined at both ends through its web to the web of a C-chord.",
            "The effective length is the distance between the centres of the connections.",
        ),
        limitations=(
            "Only for C-sections joined back-to-back. Other webs need their own eccentricity.",
            "The strengths are inputs. Distortional buckling may be left out of them for this check.",
            "The screws of the joint are not checked, see mechanical/G-7120.",
        ),
        sources=(s240("E4.4.4 and its commentary"),),
        related=("mechanical/G-7118", "mechanical/G-7119", "mechanical/G-7150", "mechanical/G-7148"),
        formula=_formula,
    )
)

"""mechanical/G-2406 — GB 50017 lattice beam-columns with the moment about the open axis."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-2406"

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="8.2.2, expressions (8.2.2-1) and (8.2.2-2); 8.2.3",
    note="In-plane stability of a laced or battened beam-column bent about its open (virtual) axis: "
    "N/(φ_x·A·f) + β_mx·M_x/(W_1x·(1 − N/N'_Ex)·f) ≤ 1.0 with W_1x = I_x/y_0, and φ_x and N'_Ex from the "
    "equivalent slenderness. Out of plane the whole member is not checked; the limbs are, with limb forces "
    "found as for truss chords. The limb forces given here are that statics for a two-limb member. "
    "Method cited; text not reproduced. Checked against a public online copy of the text of GB 50017-2017 "
    "on 2026-12-19.",
)


def _formula(v, ctx):
    f, area = v["design_strength"], v["area"]
    force, moment = v["axial_force"] * 1e3, v["moment_x"] * 1e6
    n_ex = math.pi**2 * v["elastic_modulus"] * area / (1.1 * v["equivalent_slenderness_x"] ** 2)
    amp = 1.0 - force / n_ex
    if amp <= 0.0:
        raise CalcError(
            "out_of_scope",
            "The axial force reaches the Euler parameter N'_Ex; the member is too slender for this force.",
            hint="Reduce the equivalent slenderness or the axial force.",
        )
    modulus = v["inertia_x"] / v["edge_distance"]
    axial_term = force / (v["stability_factor_x"] * area * f)
    bending_term = v["beta_mx"] * moment / (modulus * amp * f)
    out = {
        "utilization": axial_term + bending_term,
        "axial_term": axial_term,
        "bending_term": bending_term,
        "section_modulus_1x": modulus,
        "euler_parameter_x": n_ex * 1e-3,
    }
    y_1, y_2 = v["limb_distance_1"], v["limb_distance_2"]
    if (y_1 is None) != (y_2 is None):
        raise CalcError(
            "invalid_value",
            "The limb forces need the distances from the centroid to both limb axes.",
            hint="Enter limb_distance_1 and limb_distance_2, or neither.",
        )
    if y_1 is not None:
        spacing = y_1 + y_2
        out["limb_force_1"] = (force * y_2 + moment) / spacing * 1e-3
        out["limb_force_2"] = (force * y_1 - moment) / spacing * 1e-3
        if out["limb_force_2"] < 0.0:
            ctx.warn("limb_in_tension", "The limb on the far side of the moment is in tension.")
    if out["utilization"] > 1.0:
        ctx.warn("stability_exceeded", f"The in-plane stability check fails: utilization {out['utilization']:.2f}.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Lattice beam-column, moment about the open axis (GB 50017)",
        version="1.0.0",
        summary=(
            "In-plane stability of a laced or battened column under compression with bending about its open "
            "axis, GB 50017 clause 8.2.2, on the edge-yield basis with W_1x = I_x/y_0, and the axial forces in "
            "the two limbs for their own stability checks."
        ),
        keywords=(
            "GB 50017 lattice beam-column",
            "laced column bending about open axis",
            "battened column compression and bending",
            "built-up column limb force",
            "格构式压弯构件",
            "弯矩绕虚轴",
            "格构柱分肢轴力",
            "格构柱平面内稳定",
        ),
        inputs=(
            Param("axial_force", "Design axial compression.", unit="kN", symbol="N", **_POS),
            Param(
                "moment_x",
                "Design moment about the open axis x, as a positive size.",
                unit="kN*m",
                symbol="M_x",
                hard_min=0.0,
            ),
            Param("area", "Gross area of all limbs.", unit="mm**2", symbol="A", **_POS),
            Param("inertia_x", "Gross moment of inertia about the open axis.", unit="mm**4", symbol="I_x", **_POS),
            Param(
                "edge_distance",
                "The larger of the distances from the open axis to the axis of the more compressed limb and to "
                "the outer edge of that limb's web.",
                unit="mm",
                symbol="y_0",
                **_POS,
            ),
            Param("design_strength", "Design strength f of the steel.", unit="MPa", symbol="f", **_POS),
            Param(
                "equivalent_slenderness_x",
                "Equivalent slenderness about the open axis (G-2404).",
                symbol="λ_0x",
                **_POS,
            ),
            Param(
                "stability_factor_x",
                "Column stability factor for the equivalent slenderness (G-2302).",
                symbol="φ_x",
                hard_max=1.0,
                **_POS,
            ),
            Param("beta_mx", "In-plane equivalent moment factor (G-4204).", symbol="β_mx", **_POS),
            Param(
                "limb_distance_1",
                "Two-limb member: distance from the centroid of the whole section to the axis of the limb the "
                "moment compresses.",
                unit="mm",
                symbol="y_1",
                required=False,
                **_POS,
            ),
            Param(
                "limb_distance_2",
                "Distance from the centroid to the axis of the other limb.",
                unit="mm",
                symbol="y_2",
                required=False,
                **_POS,
            ),
            Param(
                "elastic_modulus",
                "Elastic modulus.",
                unit="MPa",
                symbol="E",
                default=206000.0,
                default_reason="GB 50017 Table 4.4.8.",
                **_POS,
            ),
        ),
        outputs=(
            Output("utilization", "Left side of (8.2.2-1); not more than 1.0.", "1", "U"),
            Output("limb_force_1", "Axial force in the more compressed limb.", "kN", "N_1"),
            Output("limb_force_2", "Axial force in the other limb, compression positive.", "kN", "N_2"),
            Output("axial_term", "N/(φ_x·A·f).", "1", "U_N", intermediate=True),
            Output("bending_term", "Bending part of the check.", "1", "U_M", intermediate=True),
            Output("section_modulus_1x", "W_1x = I_x/y_0.", "mm**3", "W_1x", intermediate=True),
            Output("euler_parameter_x", "N'_Ex from the equivalent slenderness.", "kN", "N'_Ex", intermediate=True),
        ),
        formulas=(
            "N/(φ_x·A·f) + β_mx·M_x/(W_1x·(1 − N/N'_Ex)·f) ≤ 1.0",
            "W_1x = I_x/y_0",
            "N'_Ex = π²·E·A/(1.1·λ_0x²)",
            "N_1 = (N·y_2 + M_x)/(y_1 + y_2), N_2 = (N·y_1 − M_x)/(y_1 + y_2)",
        ),
        assumptions=(
            "The limb forces treat the two limbs as the chords of a truss: axial force shared in inverse "
            "proportion to the distances from the centroid, moment as a couple.",
        ),
        limitations=(
            "The limbs must then be checked as compression members in both directions; limbs of battened "
            "columns also carry local bending from the shear (G-2405).",
            "With the moment about the solid axis the member is checked like a solid-web one, using the "
            "equivalent slenderness out of plane and φ_b = 1.0 (G-4202, G-4203).",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-2404", "mechanical/G-2405", "mechanical/G-4202", "mechanical/G-2302"),
        formula=_formula,
    )
)
